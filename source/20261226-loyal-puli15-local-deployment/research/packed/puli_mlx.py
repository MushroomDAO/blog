"""Run Loyal Puli 1.5 on a Mac with Apple silicon. The ternary weights stay at 2 bits each in memory.

    pip install mlx-lm
    python puli_mlx.py "Why does ice float?"

How it stays small: at load, base-3 bytes become 2 bits a weight, with no change in value. Up to 8 tokens are multiplied
straight from those bits by a Metal kernel. For longer prompt chunks each matrix is expanded to 16 bits just before
use and dropped after."""
import argparse, json, sys, time
from pathlib import Path
import mlx.core as mx
from mlx_lm.models.cache import KVCache, RotatingKVCache

HERE = Path(__file__).resolve().parent

# A weight's two bits sit where a 16-bit float keeps its sign and top exponent bit, so masking a word gives two ready
# numbers (0, +2 or -2) with no conversion. After a left shift of 2k, weights k and k+8 are in place.
MULTIPLY = """
  constexpr half G[4] = {0.62h, 0.86h, 1.12h, 1.48h};
  uint first = threadgroup_position_in_grid.x * ROWS, l = thread_index_in_simdgroup; float acc[ROWS][W] = {{0}};
  const device half4* X = (const device half4*)x;
  for (uint c = l; c < K/16; c += 32) {
    half4 a[W], b[W], d[W], e[W];
    for (uint t = 0; t < W; t++) { const device half4* p = X + t*(K/4) + 4*c; a[t]=p[0]; b[t]=p[1]; d[t]=p[2]; e[t]=p[3]; }
    for (uint i = 0; i < ROWS; i++) {
      uint row = first + i; uint w = q[row*(K/16) + c]; constexpr uint2 M2 = uint2(0xC000C000u);
      half4 wa = as_type<half4>(uint2(w, w<<2) & M2), wb = as_type<half4>(uint2(w<<4, w<<6) & M2);
      half4 wd = as_type<half4>(uint2(w<<8, w<<10) & M2), we = as_type<half4>(uint2(w<<12, w<<14) & M2);
      half f = G[(g[row*(K/64) + c/4] >> (2*(c&3))) & 3] * s[row*(K/128) + c/8];
      for (uint t = 0; t < W; t++) acc[i][t] += float((dot(wa,a[t]) + dot(wb,b[t]) + dot(wd,d[t]) + dot(we,e[t])) * f);
    }
  }
  for (uint i = 0; i < ROWS; i++) for (uint t = 0; t < W; t++) { float v = simd_sum(acc[i][t]); if (l == 0) y[t*M + first+i] = v * float(r[first+i]) * 0.5f; }
"""
KN = mx.fast.metal_kernel(name='tern_fast',input_names=["x","q","g","s","r"],output_names=["y"],source=MULTIPLY,compile_options={"math_mode":"fast"})
# word bits (15,14) and (31,30) after a left shift of 2k hold weights k and k+8
def recode(q):  # {0,1,2} codes (0 means -1) -> sign/exponent bits, slots k and k+8
    out=mx.zeros_like(q)
    for j in range(16):
        c=(q>>(2*j))&3; bits=mx.where(c==0,mx.array(3,mx.uint32),mx.where(c==2,mx.array(1,mx.uint32),mx.array(0,mx.uint32)))
        k=j%8; out=out|(bits<<((30 if j>=8 else 14)-2*k))
    return out
def mul(m,q,z,W,rows,shape):
    return KN(inputs=[z,q,m.g,m.s,m.r],template=[("K",m.K),("M",m.M),("ROWS",rows),("W",W)],grid=(m.M//rows*32,1,1),threadgroup=(32,1,1),output_shapes=[shape],output_dtypes=[mx.float32])[0]

# Sign/scale flip, 512-point Hadamard, reorder and cast in one step (was five separate ones).
HK=mx.fast.metal_kernel(name='rot512',input_names=["x","d"],output_names=["y"],source="""
  uint i = thread_position_in_threadgroup.x, blk = threadgroup_position_in_grid.x; uint tok = blk / (K/512), b = blk % (K/512);
  threadgroup float z[512]; float v[8]; const device XT* px = x + tok*K + b*512; const device float* pd = d + b*512;
  #define R8 for (uint h = 4; h; h >>= 1) for (uint k = 0; k < 8; k++) if (!(k & h)) { float p = v[k], q = v[k+h]; v[k] = p+q; v[k+h] = p-q; }
  for (uint k = 0; k < 8; k++) v[k] = float(px[i+64*k]) * pd[i+64*k];
  R8 for (uint k = 0; k < 8; k++) z[i+64*k] = v[k];
  threadgroup_barrier(mem_flags::mem_threadgroup);
  uint o = (i/8)*64 + (i%8); for (uint k = 0; k < 8; k++) v[k] = z[o+8*k];
  R8 for (uint k = 0; k < 8; k++) z[o+8*k] = v[k];
  threadgroup_barrier(mem_flags::mem_threadgroup);
  for (uint k = 0; k < 8; k++) v[k] = z[i*8+k];
  R8 for (uint k = 0; k < 8; k++) { uint j = i*8+k, p = ORD ? (j & ~15u) + 2*(j&7) + ((j>>3)&1) : j; y[blk*512+p] = half(v[k] * 0.044194173824159216f); }
""",compile_options={"math_mode":"fast"})
def spin(x,d,ordered=False):
    n=x.size//512; return HK(inputs=[x,d],template=[("K",d.size),("ORD",ordered),("XT",x.dtype)],grid=(n*64,1,1),threadgroup=(64,1,1),output_shapes=[x.shape],output_dtypes=[mx.float16])[0]

EX = mx.fast.metal_kernel(name="tern_ex", input_names=["q", "g", "s", "r"], output_names=["y"], source="""
  constexpr float G[4] = {0.62f, 0.86f, 1.12f, 1.48f};
  uint c = thread_position_in_grid.x, row = thread_position_in_grid.y; uint w = q[row*(K/16)+c];
  uint gi = (g[row*(K/64) + c/4] >> (2*(c&3))) & 3;
  float f = G[gi] * float(s[row*(K/128) + c/8]) * float(r[row]);
  for (uint j = 0; j < 8; j++) { half2 v = as_type<half2>((w << (2*j)) & 0xC000C000u); y[row*K + c*16 + j] = half(float(v.x) * 0.5f * f); y[row*K + c*16 + j + 8] = half(float(v.y) * 0.5f * f); }
""")

def rot(x):  # 512-point Hadamard over the last axis
    return mx.hadamard_transform(x.reshape(*x.shape[:-1], -1, 512), scale=512 ** -0.5).reshape(x.shape)

class Tern:
    def __init__(self, q, s, g, r, d):
        self.M, self.K = s.shape[0], s.shape[1] * 128
        z = mx.stack([(q // m) % 3 for m in (1, 3, 9, 27, 81)], -1).flatten()[: self.M * self.K]
        z = z.reshape(-1, 16).astype(mx.uint32) << (2 * mx.arange(16, dtype=mx.uint32))
        self.q = recode(z.sum(-1).astype(mx.uint32).reshape(self.M, -1))
        self.s = mx.power(2.0, (s.astype(mx.float32) - 128) / 24)
        # row factor folded out of the block scale keeps both comfortably inside float16
        self.s = self.s.astype(mx.float16); self.g = g; self.r = r.flatten().astype(mx.float32); self.d = d.flatten().astype(mx.float32)
        mx.eval(self.q, self.s, self.g, self.r, self.d)
    def arrays(self): return [self.q, self.s, self.g, self.r, self.d]
    def dense(self):
        return EX(inputs=[self.q, self.g, self.s, self.r], template=[("K", self.K)], grid=(self.K // 16, self.M, 1),
                  threadgroup=(32, 8, 1), output_shapes=[(self.M, self.K)], output_dtypes=[mx.float16])[0]
    def __call__(self, x):
        W = x.size // self.K; z = spin(x, self.d, W <= 8)
        if W <= 8:  # a few tokens: straight from the 2-bit weights
            return mul(self, self.q, z, W, 8 if W == 1 else 2, (*x.shape[:-1], self.M))
        return (z @ self.dense().T).astype(mx.float32)

class Quant:  # 4-bit (codes minus 7.5) and signed 8-bit, both as MLX affine groups of 64
    def __init__(self, q, s, d):
        self.bits = 8 if q.dtype == mx.int8 else 4
        if self.bits == 8: q = (q.astype(mx.int16) + 128).astype(mx.uint8)
        self.q = mx.contiguous(q).view(mx.uint32); self.s = s.astype(mx.float16)
        self.b = (s.astype(mx.float32) * (-128 if self.bits == 8 else -7.5)).astype(mx.float16); self.d = d.flatten().astype(mx.float32)
        mx.eval(self.q, self.s, self.b, self.d)
    def arrays(self): return [self.q, self.s, self.b, self.d]
    def __call__(self, x):
        z = spin(x, self.d)
        return mx.quantized_matmul(z, self.q, self.s, self.b, transpose=True, group_size=64, bits=self.bits).astype(mx.float32)

swiglu = mx.compile(lambda g, u: g * mx.sigmoid(g) * u, shapeless=True); gated = mx.compile(lambda y, g: y.astype(mx.float32) * mx.sigmoid(g), shapeless=True)
def rms(x, eps, w=None): return mx.fast.rms_norm(x, w, eps)

class Puli:
    def __init__(self, path):
        p = Path(path); self.c = c = json.load(open(p / "config.json"))["text_config"]
        sc = mx.load(str(p / "scales.st"), format="safetensors"); self.layers = []
        for i in range(c["num_hidden_layers"]):
            d = mx.load(str(p / f"layer-{i:02}.st"), format="safetensors")
            d.update({k.split(".", 1)[1]: v for k, v in sc.items() if k.startswith(f"{i}.")})
            assert not any(k.endswith((".A", ".B")) for k in d)
            L = {}
            for k in sorted({k.split(".weight")[0] for k in d}):
                w = k + ".weight"; n = k.split(".")[-1]
                if w in d:  # norms; "centered" ones store weight minus one
                    v = d[w].astype(mx.float32); L[n] = v; mx.eval(v)
                elif w + ".g" in d: L[n if n != "gate_proj" else k.split(".")[0] + "_gate"] = Tern(d[w+".q"], d[w+".s"], d[w+".g"], d[w+".r"], d[w+".d"])
                else: L[n] = Quant(d[w+".q"], d[w+".s"], d[w+".d"])
            L["local"] = c["layer_types"][i] == "sliding_attention"; L["rope"] = c["layer_rope_theta"][i]; self.layers.append(L)
        for L in self.layers:
            for n, one in CENTERED.items(): L[n] = L[n] + one
        h = mx.load(str(p / "head.st"), format="safetensors")
        self.norm = h["model.language_model.norm.weight"].astype(mx.float32); self.head = Quant(h["lm_head.weight.q"], h["lm_head.weight.s"], h["lm_head.weight.d"])
        e = mx.load(str(p / "embedding.st"), format="safetensors"); self.e = {k[-1]: v for k, v in e.items()}
        mx.eval(self.norm, list(self.e.values()), [L[n] for L in self.layers for n in CENTERED]); mx.clear_cache()
    def cache(self):
        return [RotatingKVCache(self.c["sliding_window"]) if L["local"] else KVCache() for L in self.layers]
    def embed(self, ids):
        q = self.e["q"][ids.flatten()].reshape(ids.size, -1, 3).astype(mx.uint32)
        y = q[..., 0] | q[..., 1] << 8 | q[..., 2] << 16
        a = ((y[..., None] >> (3 * mx.arange(8, dtype=mx.uint32))) & 7).astype(mx.float32) - 3.5
        a = a.reshape(ids.size, -1, 64) * self.e["s"][ids.flatten()].astype(mx.float32)[..., None]
        a = rot(a.reshape(ids.size, -1)) * self.e["d"].flatten().astype(mx.float32)
        return rms(a, self.c["rms_norm_eps"])[None]
    def __call__(self, ids, cache):
        c = self.c; x = self.embed(ids); n = ids.shape[1]; eps = c["rms_norm_eps"]; pe = c["post_norm_eps"]
        for i, (L, kv) in enumerate(zip(self.layers, cache)):
            h = rms(x, eps, L["input_layernorm"]); at = kv.offset
            q = rms(L["q_proj"](h).reshape(1, n, 32, 128), eps).transpose(0, 2, 1, 3) * c["qk_scale_factor"]
            k = rms(L["k_proj"](h).reshape(1, n, 2, 128), eps).transpose(0, 2, 1, 3)
            v = L["v_proj"](h).reshape(1, n, 2, 128).transpose(0, 2, 1, 3)
            if L["rope"]: q, k = [mx.fast.rope(t, 128, traditional=False, base=L["rope"], scale=1.0, offset=at) for t in (q, k)]
            mask = None
            if n > 1: mask = kv.make_mask(n, window_size=c["sliding_window"], return_array=True) if L["local"] else kv.make_mask(n, return_array=False, window_size=None)
            k, v = kv.update_and_fetch(k.astype(mx.float16), v.astype(mx.float16))
            y = mx.fast.scaled_dot_product_attention(q.astype(mx.float16), k, v, scale=128 ** -0.5, mask=mask)
            y = gated(y.transpose(0, 2, 1, 3).reshape(1, n, -1), L["self_attn_gate"](h))
            x = x + rms(L["o_proj"](y), pe, L["post_attention_layernorm"])
            h = rms(x, eps, L["pre_feedforward_layernorm"]); g = L["mlp_gate"](h)
            y = L["down_proj"](swiglu(g, L["up_proj"](h)))
            x = x + rms(y, pe, L["post_feedforward_layernorm"])
            if n > 8: mx.eval(x, kv.state)  # keep only one layer's expanded matrices alive
        return self.head(rms(x[:, -1:], eps, self.norm))
CENTERED = {"input_layernorm": 1.0, "post_attention_layernorm": 1.0, "pre_feedforward_layernorm": 1.0, "post_feedforward_layernorm": 1.0}


def generate(puli, ids, limit, temperature=1.0, top_p=0.95, top_k=64, stop=(200001, 200008)):
    """Yields new tokens one at a time. Stops after a stop token or `limit` tokens."""
    from mlx_lm.sample_utils import make_sampler
    c = puli.c; mult, cap = c["output_multiplier"], c["final_logit_softcapping"]
    sampler = make_sampler(temp=temperature, top_p=top_p, top_k=top_k)
    def pick(y):
        y = mx.tanh(y[:, -1] * mult / cap) * cap
        return y.argmax(-1) if temperature <= 0 else sampler(y - mx.logsumexp(y, -1, keepdims=True))
    cache = puli.cache()
    for i in range(0, len(ids), 2048):
        y = puli(mx.array([ids[i:i + 2048]]), cache); mx.eval(y)
    nxt = pick(y); made = 0
    while True:
        after = pick(puli(nxt[None], cache)); mx.async_eval(after); last = nxt.item(); made += 1; yield last
        if last in stop or made >= limit: return
        nxt = after


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("prompt", nargs="?"); ap.add_argument("--file", type=Path, help="read the prompt from a file")
    ap.add_argument("--strength", choices=["low", "medium", "high", "xhigh"], default="low", help="how hard Puli 1.5 thinks first")
    ap.add_argument("--max-tokens", type=int, default=4096); ap.add_argument("--temperature", type=float, default=0.0, help="0 always takes the top token; 1.0 is the model's own sampling setting")
    ap.add_argument("--seed", type=int); ap.add_argument("--raw", action="store_true", help="print the thinking and special tokens too")
    a = ap.parse_args()
    if (a.prompt is None) == (a.file is None): ap.error("give a prompt or --file")
    from transformers import AutoTokenizer
    from transformers.utils import logging; logging.set_verbosity_error()
    if a.seed is not None: mx.random.seed(a.seed)
    tok = AutoTokenizer.from_pretrained(HERE, local_files_only=True)
    ids = list(tok.apply_chat_template([dict(role="user", content=a.prompt or a.file.read_text())], tokenize=True, return_dict=False,
                                       reasoning_effort=a.strength, add_generation_prompt=True))
    puli = Puli(HERE)
    room = min(puli.c["max_position_embeddings"], 131072) - len(ids)
    if room <= 0: ap.error("the prompt fills the context window")
    out, shown, t0, t1 = [], 0, time.perf_counter(), None; mark = " to=user<|message|>"
    for new in generate(puli, ids, min(a.max_tokens, room), a.temperature):
        t1 = t1 or time.perf_counter(); out.append(new); text = tok.decode(out)
        if not a.raw:
            if mark not in text: continue
            text = text.split(mark, 1)[1].split("<|eot|>")[0].split("<|eom|>")[0]
        if text.endswith("\ufffd"): continue  # half a character so far
        print(text[shown:], end="", flush=True); shown = len(text)
    print("" if shown else "[no answer within the token limit]", flush=True); s = time.perf_counter() - t1
    print(f"{len(ids)} tokens in, {len(out)} out. First token {t1 - t0:.1f} s, then {(len(out) - 1) / max(s, 1e-9):.0f} tokens a second. "
          f"Peak memory {mx.get_peak_memory() / 1e9:.1f} GB.", file=sys.stderr)


if __name__ == "__main__": main()

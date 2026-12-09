---
license: apache-2.0
language: [en, zh, ja, ko, de, fr, es, ru, it, pt, vi, th, ar, yue]
pipeline_tag: audio-to-audio
library_name: vllm
base_model:
- adventists-ai/DuplexJev-27B
tags: [full-duplex, speech-to-speech, realtime, voice-agent, reasoning, sophon-realtime]
---

<p align="center">
  <img src="https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/card/banner_v2_en.png" alt="Sophon-Realtime v2: the open voice model that thinks while it talks" width="880">
</p>

<h1 align="center">Thinks while it talks.</h1>

<p align="center">
  <b>Sophon-Realtime v2 is an open full-duplex voice model. It starts talking half a second after you stop, while a parallel thinking stream keeps reasoning and steers every sentence. 29B, one GPU, Apache-2.0.</b>
</p>

<p align="center">
  <a href="https://huggingface.co/spaces/adventists-ai/Sophon-Realtime-v2"><b>Try it in your browser</b></a> (watch its thinking live) ·
  <a href="#quick-start">Run it yourself</a> ·
  <a href="https://github.com/adventists-ai/sophon-realtime">GitHub</a>
</p>

<p align="center">
  <a href="https://huggingface.co/spaces/adventists-ai/Sophon-Realtime-v2"><img src="https://img.shields.io/badge/%F0%9F%A4%97%20Try%20it-Hugging%20Face%20Spaces-22D3A6" alt="Try it on Hugging Face Spaces"></a>
  <a href="https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B-4bit"><img src="https://img.shields.io/badge/%F0%9F%A4%97%204bit%2C%2032%20GB%20GPU-Hugging%20Face-yellow" alt="4-bit build on Hugging Face"></a>
  <a href="https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B-MLX"><img src="https://img.shields.io/badge/%F0%9F%A4%97%20Mac%20(MLX)-Hugging%20Face-yellow" alt="Mac build on Hugging Face"></a>
  <a href="https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B-GGUF"><img src="https://img.shields.io/badge/%F0%9F%A4%97%20GGUF%20(llama.cpp)-Hugging%20Face-yellow" alt="GGUF build for llama.cpp"></a>
  <a href="https://github.com/adventists-ai/sophon-realtime"><img src="https://img.shields.io/badge/GitHub-sophon--realtime-black?logo=github" alt="GitHub"></a>
  <a href="https://www.modelscope.cn/models/AdventistsAI/Sophon-Realtime-v2-29B"><img src="https://img.shields.io/badge/v2--29B-ModelScope-624aff" alt="v2-29B on ModelScope"></a>
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0">
</p>

## Demo

A live podcast-style interview: eight questions, answered as they come. The purple lane at the bottom is the thinking stream, shown at the moment it happened; the orange lane is the voice.

<p align="center">
  <a href="https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/Sophon-Realtime-v2_demo_en.mp4"><img src="https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/card/demo_poster_en.png" width="820" alt="Watch the Sophon-Realtime v2 demo (3 min)"></a>
</p>

## Highlights

- 🏆 **97.1 on Big Bench Audio: #1 among open full-duplex models, ahead of every OpenAI realtime voice model.** GPT-Realtime-2 (High) 96.6 · GPT-Realtime-2.1 (High) 95.8 · GPT-Live-1 90.1 · best open full-duplex model before v2 86.0 · Sophon-Realtime v1 81.8.
- 👂 **#1 in paralinguistic understanding: 51.5, ahead of GPT-audio-1.5 (40.9) and GPT-Realtime-2.1 (35.6).** It hears tone, stress and pauses; 11 public datasets, same prompts for every model.
- ⚡ **As fast as 0.25 s** from the end of your sentence to its first word. It **never** takes over when you just say "mm-hm" (v1: 34.5%). Stops for **100%** of interruptions.
- 🛠️ **49%** tool-calling Pass@1 on Full-Duplex-Bench v3 (v1: 43%). Full-Duplex-Bench v1.0 **98.2** (v1: 84.3).
- 💻 **29B on one GPU.** 80 GB full precision · [32 GB 4-bit](https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B-4bit) · [Apple-silicon Mac](https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B-MLX) (~23 GB) · [llama.cpp (GGUF)](https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B-GGUF). Apache-2.0.

<p align="center">
  <img src="https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/card/bba_en.png" width="100%" alt="Big Bench Audio: Sophon-Realtime v2 97.1, ahead of every OpenAI realtime voice model">
</p>
<p align="center">
  <img src="https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/card/v1v2_en.png" width="100%" alt="v1 to v2: Full-Duplex-Bench 84.3 to 98.2, mm-hm cut-ins 34.5% to 0%, tool calling 43% to 49%, VoiceBench BBH 77.5 to 88.5">
</p>

## Benchmarks

| | **Sophon-Realtime v2** | best OpenAI voice model | Sophon-Realtime v1 |
|---|---:|---:|---:|
| Big Bench Audio (spoken answers) | **97.1** | 96.6 (GPT-Realtime-2 High) | 81.8 |
| Paralinguistic understanding, 11 public datasets | **51.5** | 40.9 (GPT-audio-1.5) | 50.2 |
| Full-Duplex-Bench v1.0, mean of four tasks | **98.2** | | 84.3 |
| Takes over when you only say "mm-hm" (lower is better) | **0%** | | 34.5% |
| Takes over when you only pause, real / synthetic (lower is better) | **3.2% / 0%** | | 35.2% / 22.6% |
| Stops and responds when interrupted | **100%** | | 97.5% |
| Tool calling, Full-Duplex-Bench v3 Pass@1 | **49%** | | 43% |
| VoiceBench BBH / MMSU / OpenBookQA | **88.5 / 82.3 / 93.6** | | 77.5 / 74.4 / 92.1 |
| You stop → it starts talking (fastest, one H100) | **0.25 s** | | |

<sub>Self-run on one H100 with thinking and voice on the same GPU. Big Bench Audio: questions streamed in real time, the model decides when to talk, the spoken reply is transcribed and judged by GPT-4.1; release configuration, all 1,000 questions ([scripts](#evaluating-on-big-bench-audio)). Other models' Big Bench Audio scores from the Artificial Analysis speech-to-speech leaderboard. Paralinguistics: same prompts and option rotation for every model. Full-Duplex-Bench: official scripts and window rule.</sub>

<details><summary>Notes on v2</summary>

- Before a conclusion it sometimes says a short filler ("Hold on, let me check that") while the thought finishes.
- On long questions with pauses it can start early; keep talking and it folds both parts into one turn.
- English and Chinese are the main languages on v2. The Mac build speaks sentence by sentence.

</details>

## Everything it can do

One model, the whole voice stack. All of it runs in the [Space](https://huggingface.co/spaces/adventists-ai/Sophon-Realtime-v2) today.

| | | |
|---|---|---|
| 🧠 [**Thinks while it talks**](#thinks-while-it-talks) | 👂 [**Hears how you say it**](#hears-how-you-say-it) | 👀 [**Sees**](#sees) |
| 🎙️ [**Clones any voice**](#clones-any-voice) | 🛠️ [**Calls your tools · Live mode**](#calls-your-tools--live-mode) | 🎭 [**Any character**](#any-character) |
| 🌍 [**14 languages**](https://github.com/adventists-ai/sophon-realtime#languages) | 🔌 [**LiveKit · Pipecat · SillyTavern**](https://github.com/adventists-ai/sophon-realtime#integrations) | 📞 [**Call it: +1 650-547-4466**](https://github.com/adventists-ai/sophon-realtime#try-it-anywhere) |

### Thinks while it talks

It answers right away while a parallel thinking stream reasons and steers every sentence. The speaker reads the latest thought before each clause and holds a number or a conclusion until the thought has reached it. Both streams come from one 27B brain, trained to work together. Stream the thought to your app next to the voice:

<p align="center">
  <img src="https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/card/think_demo.gif" width="100%" alt="Live recording: Sophon answers a logic puzzle while its thinking stream (purple lane, right panel) runs in parallel">
</p>

```python
await ws.send(json.dumps({"type": "session.update", "session": {"extra_body": {"thought_events": True}}}))
# alongside the audio: {"type": "thought.delta", "delta": "..."} … {"type": "thought.done"}
```

### Hears how you say it

Audio goes straight into the model, no speech-to-text step: tone, emotion, which word you stress, pauses, laughs, sighs. The ears are [DuplexJev](https://huggingface.co/adventists-ai/DuplexJev-27B) v2.0: 51.5 across 11 public paralinguistic datasets (1,035 items, same prompts for every model).

<p align="center">
  <img src="https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/card/paraling_en.png" width="100%" alt="Paralinguistic understanding: DuplexJev v2.0 (Sophon v2) 51.5, GPT-audio-1.5 40.9, GPT-Realtime-2.1 35.6">
</p>

### Sees

Show it a picture or turn on the camera and talk about what it sees, with the same think-while-talking. Running in the [Space](https://huggingface.co/spaces/adventists-ai/Sophon-Realtime-v2) and our API now; the open package has it too (12-09 update).

<p align="center">
  <img src="https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/card/vision_demo_en.png" width="100%" alt="A real exchange: Sophon v2 reads a chart from a picture and answers by voice">
</p>

```python
await ws.send(json.dumps({"type": "input_image_buffer.append", "image": base64_jpeg}))
# camera: about one frame per second as "video_frames": [base64_jpeg] inside input_audio_buffer.append
```

### Clones any voice

Give it a 3–10 s clip and it answers in that voice, zero-shot. Barge-in, back-channels and the thinking stream all work in the cloned voice. Try it in the Space now; the open package has it too (12-09 update). Please clone only your own voice, or voices you have permission to use.

### Calls your tools · Live mode

v2 calls your tools itself (OpenAI Realtime function calling), keeps talking while your system works, then says the result. Live mode is a drop-in for OpenAI GPT-Live and plugs into LiveKit and Pipecat. In the open package since the 12-09 update: function calling in the gateway, Live mode with `bash serve.sh --live`. [Details](https://github.com/adventists-ai/sophon-realtime#live-mode-openai-gpt-live-compatible)

### Any character

Pick a ready-made character in the Space, or give it your own in one line with `session.instructions`. Thinking, hearing and seeing all keep working in character. For long-term memory and a back office that does the real work, use our [persona harness](https://github.com/adventists-ai/sophon-realtime#any-character); for character cards, [SillyTavern](https://github.com/adventists-ai/sophon-sillytavern).

## How it works: speak early, commit late

One 27B model listens, decides when the user has finished, thinks and speaks. The speaker is free to talk but not free to commit: it opens right away and holds any verdict or number until the reasoning has it.

<details>
<summary><b>Click to open: architecture, the five rules, pacing, a controlled comparison, what did not work, and fine-tuning notes</b></summary>

<br>

![One brain, three roles](https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/how/arch_en.png)

- **Turn judge.** The model itself classifies the user's audio as finished, still talking, back-channel or hesitating, and keeps listening while it talks, so it tells a barge-in from an "mm-hm".
- **Thinking stream.** Reasons straight from the audio, starting at the user's pause, before the turn is confirmed; discarded if the user goes on.
- **Speaking stream.** Reads the latest reasoning before every clause; text flows into the speech model character by character.

![One reply, step by step](https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/how/timeline_en.png)

Side by side, without any policy, the speaker commits before the reasoning has arrived: 87% on Big Bench Audio, against 97.5% for the same weights when they think first. Five rules close the gap: think from the pause, never wait to start speaking, speak from what has arrived, commit only after thinking, and judge only what is heard.

![Pacing](https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/how/pacing_en.png)

The next clause is written only when less than 1.2 s of audio is left to play (`LEAD` in the gateway), so writing is held to the speed of speech and the whole reply becomes thinking time.

![Controlled comparison](https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/how/controlled_en.png)

![How we got here](https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/how/road_en.png)

![Fine-tuning notes](https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B/resolve/main/assets/how/finetune_en.png)

If you adapt the model: keep each training sample's reasoning consistent with its answer, and mix in trajectories of the whole system on reasoning questions as replay.

Figures from the Sophon-Realtime v2 technical report, *Speak Early, Commit Late*. The controlled comparison is a separate run from the headline score.

</details>

## Quick start

Requirements: Linux, one GPU with 80 GB of memory (about 77 GB is used), Python 3.12, [uv](https://docs.astral.sh/uv/).

```bash
# 1. download (about 56 GB)
hf download adventists-ai/Sophon-Realtime-v2-29B --local-dir Sophon-Realtime-v2-29B
cd Sophon-Realtime-v2-29B

# 2. environment
uv venv --python 3.12 venv && source venv/bin/activate
uv pip install vllm==0.30.0 --torch-backend=auto
uv pip install vllm-omni==0.30.0
uv pip install duplexjev-vllm==0.6.0 aiohttp numpy

# 3. start (ready in about 5 minutes)
bash serve.sh --gpu 0 --port 8000
```

From ModelScope (mainland China):

```bash
modelscope download --model AdventistsAI/Sophon-Realtime-v2-29B --local_dir Sophon-Realtime-v2-29B
export UV_DEFAULT_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple     # then the same three `uv pip install` lines
```

`serve.sh` warms the models up with one spoken exchange and then prints `Sophon-Realtime v2 is ready: ws://0.0.0.0:8000/v1/realtime`. Logs go to `logs/`. Ctrl-C stops all three processes.

The speech server and the gateway exchange the text being spoken through `$SOPHON_TTS_MAILBOX` (default `/dev/shm/sophon_tts`), so they run on the same machine.

Options: `--gpu N`, `--port P` (the thinker and the speech model use P+1 and P+2 on localhost), `--tts-gpu M` to put the speech model on a second GPU (first audio is faster that way, see below), `--root DIR`, `--logs DIR`, `--no-warmup`, `--no-vision`, `--live`, `--no-identity`. For small cards there are `--thinker-kv GB` and `--tts-mem GB` (see the 4-bit repository).

## Talking to it

```bash
uv pip install websockets soundfile
python client_example.py question.wav            # 16 kHz mono wav in, reply.wav (24 kHz) out
```

The gateway serves `ws://HOST:PORT/v1/realtime` (a subset of the OpenAI Realtime events) and `POST /v1/chat/completions`.

- **Full duplex (default).** Send audio continuously, silence included: the model decides by itself when you have finished, and stops when you talk over it.
- **Half duplex.** Set `session.turn_detection` to `null` (or `{"type": "none"}`). The gateway then only collects audio: `input_audio_buffer.commit` ends your turn and `response.create` asks for the reply, as in the OpenAI Realtime API with turn detection off. `response.cancel` stops a reply.
- **Typed text.** In either mode, send `conversation.item.create` with a user message (`{"type": "input_text", "text": "..."}`), then `response.create`. The reply is spoken as usual.

| Direction | Event | Notes |
|---|---|---|
| client → server | `session.update` | `session.instructions` (system prompt, optional), `session.turn_detection` (`{"type": "server_vad"}` by default, `null` for half duplex), `session.extra_body.language`: `"en"` or `"zh"` |
| client → server | `input_audio_buffer.append` | `audio`: base64 PCM, 16 kHz mono; `format`: `"pcm16"` (default) or `"pcm_f32le"` |
| client → server | `input_audio_buffer.commit`, `input_audio_buffer.clear` | end the turn / drop the buffered audio (in full duplex, `commit` ends the turn at once) |
| client → server | `conversation.item.create` | a user message: `input_text`, or `input_audio` (base64 PCM16, 16 kHz) |
| client → server | `response.create`, `response.cancel` | reply to what was committed or typed / stop the current reply |
| server → client | `input_audio_buffer.speech_started` | full duplex: the user started speaking (stop playback: barge-in) |
| server → client | `input_audio_buffer.committed`, `input_audio_buffer.cleared`, `conversation.item.created`, `error` | |
| server → client | `response.created`, `response.output_text.delta`, `response.output_audio.delta`, `response.output_audio.done`, `response.done` | audio is base64 PCM16, 24 kHz mono |
| client → server | `conversation.item.create` (`function_call_output`) | a tool result: `call_id`, `output` |
| server → client | `response.output_item.added`, `response.function_call_arguments.done`, `response.output_item.done` | a tool call: `call_id`, `name`, `arguments` |

**Chat completions.** `POST /v1/chat/completions` takes OpenAI-style `messages`: user content as text, `input_audio` (`{"data": base64, "format": "wav"}`) or both; earlier user and assistant turns are kept as history. `modalities` is `["text", "audio"]` (default) or `["text"]`. With `stream: true` the reply comes as SSE chunks with `delta.content` and `delta.audio.data` (base64 WAV pieces, 24 kHz); otherwise as `message.content` and `message.audio.data`. With `["text"]` the thinker reasons first and the answer comes as text only, without waiting for the voice.

```bash
curl -s localhost:8000/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"messages": [{"role": "user", "content": "What is 17 times 23?"}], "modalities": ["text"]}'
```

**Pictures (vision).** `input_image_buffer.append {"image": "data:image/jpeg;base64,..."}` sends a picture or a camera frame; the newest one goes with what is said or typed next, for 10 s (`input_image_buffer.clear` drops it). A camera can instead attach about one frame per second as `"video_frames": [base64_jpeg]` inside `input_audio_buffer.append`. In chat completions, put an `image_url` part in the user message. The vision encoder (`vision/visual.safetensors`, the base model's, 0.9 GB; `serve.sh` lays `vision/` over `thinker/` with symlinks, so `thinker/` stays the plain speech model and `--no-vision` starts without pictures) and its vLLM code (`djv/`, loaded by `serve.sh`) add about 1 GB of GPU memory.

**Voice cloning.** Put a 3–12 s recording of one speaker in `voices/` as `clone_<name>.wav` (or start with `--voices DIR`) and ask for it with `session.update {"session": {"voice": "clone_<name>"}}` (`"voice"` in chat completions). Only clone your own voice or a voice you have permission to use.

**Tools (function calling).** Declare tools in `session.update` (`"tools": [{"type": "function", "name": ..., "description": ..., "parameters": {...}}]`, as in the OpenAI Realtime API). With tools declared, nothing is spoken until the thinker has decided, so the reply never guesses a result. If it calls a tool, the reply says one short line ("Let me check."), sends `response.function_call_arguments.done` (`call_id`, `name`, `arguments` as a JSON string) and ends. Send the result with `conversation.item.create {"item": {"type": "function_call_output", "call_id": ..., "output": ...}}`: the answer, written from the result, follows as a new response by itself (a `response.create` sent after the result is accepted and ignored). Several tools in a row work the same way. Chat completions take `tools` too: a call comes back as `message.tool_calls` with `finish_reason: "tool_calls"`; send the result as a `role: "tool"` message and ask again. Full-Duplex-Bench v3 (tool calling) Pass@1 with this gateway: the 49% on the card was measured with the official scoring and its LLM judge on an earlier build; on the rule-only scoring this gateway gets 42% against 38% for that build (100 scenarios).

**Live mode.** `bash serve.sh --live` also starts the Live gateway (`live/`) on port P+3. It serves the OpenAI GPT-Live session protocol at `ws://HOST:P+3/v1/live/sessions` and a fuller OpenAI Realtime endpoint at `ws://HOST:P+3/v1/realtime` (server-side Silero VAD, OpenAI function-call items, input transcripts) that LiveKit Agents and Pipecat connect to as they would to OpenAI, e.g. `openai.realtime.RealtimeModel(base_url="http://HOST:P+3/v1", api_key="none")`. A test page is served at `http://HOST:P+3/`. It transcribes what the user says with Qwen3-ASR-0.6B (about 2 GB on the same GPU, downloaded from Hugging Face on first start; `--live-asr DIR` uses a local copy, e.g. one downloaded from ModelScope). [Details](https://github.com/adventists-ai/sophon-realtime#live-mode-openai-gpt-live-compatible)

## Settings

All gateway settings are environment variables with the released defaults built in (see the top of `gateway.py`). The ones most people touch:

| Variable | Default | Meaning |
|---|---|---|
| `VOICE` | `chelsie` | voice of Sophon-TTS-Flash |
| `SYSF` | `prompts/system_en.txt` | default system prompt (a session can override it with `session.instructions`) |
| `TURN_THRS` | `0.7,0.6,0.5,0.35,0.25,0.15` | how sure the model must be that the user has finished, at 0.2 / 0.35 / 0.5 / 0.8 / 1.3 / 2.0 s of silence. Higher values: fewer early replies, slower turn-taking (`0.95,0.85,0.7,0.5,0.35,0.25` is the careful setting). |
| `SPEC_AT` | `0.05` | seconds of silence after which a reply is prepared (it is only played once the turn is taken) |
| `LONG_HOLD`, `LONG_S` | `0.5`, `6` | after a user turn longer than `LONG_S` seconds the first sound waits `LONG_HOLD` seconds: a long, multi-sentence turn often goes on after a pause, and a reply withdrawn inside this window is never heard. `LONG_HOLD=0` turns it off. |
| `MINW` | `6` | after the first clause of a reply, a clause is at least this many words (fewer joins in the voice) |
| `QUIET` | `0.8` | while audio is still playing the gateway waits for the thought in silence; a filler such as "Let me ..." is only spoken when the voice would otherwise stop within this many seconds |
| `SPEAK_MODEL` | `sophon-identity` (set by `serve.sh`) | LoRA used for the speaker's requests; empty = the base weights |
| `TH` | `2` | `2`: think in the background on every turn. `0.7`: let the model skip thinking on easy turns. |

## How it speaks

The speaker writes the reply clause by clause while the thinker is still reasoning, and its text goes to the speech model as it is written: the first sound comes about 0.1 s after the model takes the turn, and a reply is one continuous utterance. Until the thought is complete, a clause that opens with a bare verdict or states a number is checked as a whole before any of it is spoken, and is held if the thought does not support it yet.

Measured on this package (one H100, defaults): Big Bench Audio, 150-question sample, 94.7 % judged on the spoken reply and 97.3 % on the reply text; first sound 0.6 s after short everyday questions. Full-benchmark numbers for this build will be added here.

## One GPU or two

On one 80 GB card the speech model and the 27B share the GPU. That works out of the box; with a second GPU for the speech model (`--tts-gpu`) the first audio comes earlier, because the two no longer compete for compute.

## Other builds

- [Sophon-Realtime-v2-29B-4bit](https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B-4bit): the same system with 4-bit weights, about 27 GB of GPU memory instead of 77 GB, same command.
- [Sophon-Realtime-v2-29B-MLX](https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B-MLX): Apple-silicon Macs, with its own MLX engine, about 23 GB of memory.
- [Sophon-Realtime-v2-29B-GGUF](https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B-GGUF): GGUF files and a patch for llama.cpp (CUDA or Metal), Q4_K_M or Q8_0, about 33 GB on one GPU.

## Sound tags (optional)

Sophon-TTS-Flash can laugh, sigh and stress a word when the text carries a tag: `[laughter]`, `[sigh]`, `[breath]`, `<strong>word</strong>`. With the tag prompt the model writes such tags itself where they fit (a joke, good news, a tired user, a correction), and the gateway passes them to the speech model:

```bash
TAGS=1 SYSF=prompts/system_en_tags.txt SYS_ZH="$(cat prompts/system_zh_tags.txt)" bash serve.sh --gpu 0 --port 8000
```

Off by default. Measured on the full-precision release: Big Bench Audio (150 questions) 96 % with the tag prompt and 96 % without it, same first-audio latency; on 8 emotional turns per language the model tagged 1 (English) and 3 (Chinese) replies.

## Evaluating on Big Bench Audio

`eval/` holds the scripts behind our Big Bench Audio numbers, so you can check them on your own GPU. Each question is spoken into the realtime gateway at real-time speed; the spoken reply is transcribed with Whisper large-v3-turbo and graded by GPT-4.1 with a strict prompt (no clear final answer, or two conflicting answers, counts as wrong).

```bash
bash serve.sh --gpu 0 --port 8000          # in another terminal
pip install -r eval/requirements.txt
OPENAI_API_KEY=... bash eval/run_bba.sh ws://127.0.0.1:8000/v1/realtime runs/bba 1000 12
```

The run downloads the dataset from the Hub, resumes if interrupted, and also records the thinking stream of every reply. See `eval/README.md` for the individual steps.

## Files

This repository holds everything needed to run it:

| Path | What it is |
|---|---|
| `thinker/` | DuplexJev-27B (DuplexJev v2.0): the ears and the brain. Same files as [adventists-ai/DuplexJev-27B](https://huggingface.co/adventists-ai/DuplexJev-27B). |
| `vision/` | The picture reader: the base model's vision encoder (`visual.safetensors`, 0.9 GB) and its configs. `serve.sh` lays it over `thinker/` (symlinks in the logs directory); `--no-vision` leaves it out. |
| `talker/` | Sophon-TTS-Flash: the voice (served by stock vLLM-Omni). |
| `plugins/` | A small patch for the speech server: text is streamed into it while it is being written, so a reply is one continuous synthesis. Loaded by `serve.sh`. |
| `adapters/identity/` | A LoRA used for the speaker's requests only: the model knows its name, its maker, its licence and what it is built on. On by default; `bash serve.sh --no-identity` starts without it. |
| `gateway.py` | The real-time gateway: turn-taking, barge-in, the thinker / speaker co-working loop, character-level streaming into the speech model. |
| `prompts/` | System prompts; `about.txt` holds the facts the thinker is given about the model itself (edit it together with your own identity adapter, or delete it). |
| `serve.sh`, `warmup.py` | One command that starts the three processes and warms them up. |
| `client_example.py` | Minimal client. |
| `djv/` | The vLLM model code for DuplexJev with vision (the same as `duplexjev-vllm` 0.6.0 on PyPI), put on the thinker's path by `serve.sh`. |
| `live/` | The Live gateway (GPT-Live protocol and a full OpenAI Realtime endpoint for LiveKit / Pipecat), started by `serve.sh --live`. Includes the Silero VAD model (MIT). |

## License

Apache-2.0. Built on Qwen3.8-27B; see the model cards of [DuplexJev-27B](https://huggingface.co/adventists-ai/DuplexJev-27B) for details.

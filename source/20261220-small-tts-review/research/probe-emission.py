"""Noncommercial functional probe; needs the pinned repository installed and DIZIONE_DATA.

No latency or quality scoring. Run with --checkpoint FILE --out RESULT.json.
Source: https://github.com/andrijaster/small_tts
Required Notice: Copyright (c) 2026 Factory Group, Belgrade, Serbia.
"""
import argparse
import hashlib
import json
import platform
from pathlib import Path
import torch
from tiny_voca.infer import TextStream, load_model, match_frontend
from tiny_voca.text import language_of, voice_of

parser = argparse.ArgumentParser()
parser.add_argument('--checkpoint', type=Path, required=True)
parser.add_argument('--out', type=Path, required=True)
args = parser.parse_args()
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
match_frontend(args.checkpoint)
model = load_model(args.checkpoint, 'cpu')
rows = []
for lang, text in [
    ('en', 'A small model can turn these words into speech.'),
    ('zh', '我们正在检查本地语音合成。'),
    ('sr', 'Ovo je mala proba za glas na mom racunaru.'),
]:
    stream = TextStream(model, 'ljspeech_f1', lang)
    chunks = []
    first = None
    for i, char in enumerate(text, 1):
        emitted = list(stream.feed(char))
        if emitted and first is None:
            first = i
        chunks.extend(emitted)
    before = len(chunks)
    final = list(stream.close())
    chunks.extend(final)
    wave = torch.cat(chunks)
    assert wave.numel() and torch.isfinite(wave).all()
    rows.append(dict(language=lang, text=text, chunksBeforeClose=before,
                     chunksOnClose=len(final), totalChunks=len(chunks),
                     firstEmissionAfterCharacters=first, samples=wave.numel(), finite=True))
result = dict(
    sourceCommit='b9b1b9fcf1394e2ca4d188f902872e2170e25d44',
    checkpointSha256=hashlib.sha256(args.checkpoint.read_bytes()).hexdigest(),
    checkpointBytes=args.checkpoint.stat().st_size,
    parameters=sum(v.numel() for v in model.parameters()),
    sampleRate=model.config.sample_rate,
    voiceLanguageConditions=len(model.config.speakers),
    distinctVoices=len({voice_of(v) for v in model.config.speakers}),
    languages=sorted({language_of(v) for v in model.config.speakers}),
    torch=torch.__version__, python=platform.python_version(),
    torchThreads=torch.get_num_threads(), torchInteropThreads=torch.get_num_interop_threads(),
    device='cpu', cases=rows,
    scope='Functional emission/finite-wave check only; no latency benchmark, core affinity, ASR scoring, listening, naturalness, speaker-similarity or cloning evaluation.',
)
args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2))
print(json.dumps(result, ensure_ascii=False))

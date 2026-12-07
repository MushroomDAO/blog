# Coqui TTS source and verification archive

Original coqui-ai/TTS revision dbf1a08a0d4e47fdad6172e433eeb34bc6b13b4e, version0.22.0, MPL-2.0 code. Selected original files retained unchanged with hashes and license. Original repository not GitHub-archived at query time; community idiap/coqui-ai-TTS is a separate maintained distribution named coqui-tts.

Reproduce chunk test with clone at /tmp/coqui-tts-20261207 and existing Torch: /Users/jason/venvs/ml/bin/python source/20261207-coqui-tts/research/check-chunks.py . Five synthetic CPU cases invoke the unmodified AST-extracted Xtts.handle_chunks. No full Coqui package install, model weights, reference voice, audio inference, listening evaluation or latency test. Existing Python3.12.15 is outside original package range; this component check does not establish install compatibility. Original helpers test collection blocked by missing coqpit/scipy; no dependencies were installed in shared environments.

XTTS model card and CPML model license reviewed separately from MPL code. 17 languages/6-second reference are model-card claims; old docs say16/3; no equivalence or quality measured. <200ms streaming is author claim, not our benchmark. Source README logo/badges are unsuitable as photo cover; generate original microphone/headphone studio scene locally and verify.

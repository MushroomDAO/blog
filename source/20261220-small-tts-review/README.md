# small_tts CPU emission and license review

Paper arXiv2612.24460,15Dec2026; author repository andrijaster/small_tts pin b9b1b9fcf1394e2ca4d188f902872e2170e25d44. Brief attributed paper timing/quality overview only, not a translation or figure republication (arXiv nonexclusive distribution license). Main article is own inspection, functional reproduction and practical analysis. Full source and third-party weights/assets/audio remain private.

Own noncommercial research smoke: CPU/Python3.12.14/PyTorch2.16.0, intra/inter-opthreads1, no core affinity or performance benchmark. Fixed v1.0 weights18,528,199B/SHA bb7a3dc13337224da896924ea711a6f5be79adb51d0e9eb15a2832ef0553e6a4,4,611,331parameters,24kHz,704conditions=88voicesx8languages. Checkpointstep346000 versus inspectedpaperpreset60000,smoke30; no training replication. English initially failed missing dizione data; fetched upstream documented phonemizer assets and set DIZIONE_DATA. Chinese frontend dependencies installed. English/Chinese CLI WAVs; own char-feed probes en2+1/sr2+1/zh0+1 chunks before/on close, all finite. Chinese result limited to this unspaced sentence and current adapter, not universal. No listening/ASR scoring/naturalness/speaker-similarity, cloning, mobile or browser tests.

New code PolyForm Noncommercial1.0.0, inherited tiny-voca Apache2, weights separate noncommercial terms and consent rule. Commercial use requires prior written Factory Group agreement. Public code/recipes/weights do not mean unrestricted use. Cloning calls independent WavLM model; no clone run. Source claims13–80ms on Xeon8480C are first-audio computation, not input waiting/loading/playback. No own13ms replication claim.

Required Notice: Copyright (c) 2026 Factory Group, Belgrade, Serbia (https://github.com/andrijaster/small_tts)
Source terms: https://github.com/andrijaster/small_tts/blob/main/LICENSE ; https://github.com/andrijaster/small_tts/blob/main/MODEL_LICENSE.md . No redistribution of code/weights in this archive.

Dedup sourceURL/arXivID clear; generic small/enough tokenizer false positives reviewed and excluded. PublishedAPI48001 gap retained. Curated findings saved before writing. Qualified canonical TTS/laptop photo reused; three fresh Little M body illustrations.

Verified production deployment:9b4d988d, article commit e7f4f4da. Blog list rank6, homepage carousel rank1; five image variants and sixFAQ entities passed. All1112 prior article inputs and routes preserved. Two semantic vectors and public search verified. Full remote new WeChat draft body/settings/source/cover/illustrations and robot validator passed. Curated source plus final receipts read back from MemPalace.

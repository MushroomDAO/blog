# Rattle source review

Pin:3237c1496bb7566637d2bacf51c67d8c984d4e56
Apache-2.0 except separately-noticed material. Research preview, unmaintained, no contributions accepted.

- Rattle:Rust-like dependent contracts; AnTT encodes contracts/proofs; x86-model supplies processor/Linux process semantics. AI helps construct implementation/proof candidates; checker validates them under trusted assumptions.
- Formal executable correspondence begins at MIR. Source-to-MIR frontend is trusted for correctness. Verified backend source does not make the delivered compiler executable fully verified; AnTT/musl/bootstrap still trusted.
- Backend theorem relates fair executable runs to MIR runs, excludes foreign code and contains resource/signal/environment qualifications. It does not bound elapsed time.
- Expression compiler example contract says emitted ELF bytes print the interpreter result under stated launch/write-success environment; no independent rerun here.
- Ray tracer demo driver lacks a top-level contract; claim program carries one around same renderer. Official room image used as illustration, not our render or proof reproduction.
- Full foreign C contracts treated as axioms and executable theorem scope differs; unproved builds have no formal guarantees. No known-hole analysis or reproduction performed.
- Hardware/model correspondence is tested rather than proved. No production/untrusted-code assurance.
- HostDarwinarm64; no Rattle/AnTT build, checker/proof, benchmark orx86 simulation executed.

Fetch: agent-reach unavailable; JinaHTTP403; official GitHub clone fallback used. Source screenshot downloaded to media.

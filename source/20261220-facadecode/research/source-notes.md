# Facade Code source notes

Pinned source 961eb534761c09d259f5114c4e3ecfb1e046019d, MIT. Rust Framework0.1.1, IDE Extension0.1.7 with requiredFramework0.1.1. Rusttoolchain1.98.1, IDEminimum1.105.

Framework owns PTYs, agent messages, screen state and lifecycle. Extension is panel/terminal integration; MCP allows agent coordination. Agent Mesh peer nodes over SSH supports multi-hop without one central controller; not distributed model-weight inference.

Shell supports optional --worktree and --workdir; MCPstart_agent has folder/worktree. Independent worktrees are available but not automatic semantic merge/review. Sending receipt/inbox delivery is not task success.

Historical author performance page0.1.0,8Dec:10agents onM5Air10cores32GB -> framework44MBpeak/0.03meanCPUcores, CLIcategory1286MBpeak/0.29cores; delivery13/60msp50/p95 excludesmodelthinking. Two category peaks need not coincide. Fibonacci relay with injected5–25s delay, not codequality. One retained run per tier, within-machine only; not confidence intervals/cross-machine latency.

82upstream facade-screen libtests passed under upstream isolated harness and Rust1.98.1. No temp-home writes or leftover processes. No model/realagent/IDEextension/daemon/SSH/stress/performance run. Sourcecore terminal data path only.

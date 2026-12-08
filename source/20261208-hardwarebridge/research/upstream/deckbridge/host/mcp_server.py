"""Local stdio MCP. No arbitrary files, shell, raw reports or power control."""
import os
from mcp.server.fastmcp import FastMCP, Image
from . import ble
from .client import BridgeClient

mcp=FastMCP("HardwareBridge")

@mcp.tool()
def deckbridge_ble_scan() -> list[dict]:
    """Discover nearby DeckBridge service advertisements; not authenticated."""
    return ble.discover()

@mcp.tool()
def deckbridge_ble_status() -> dict:
    """Read the locally preselected BLE device (read-only; identity unverified)."""
    return ble.status(os.environ.get("DECKBRIDGE_BLE_DEVICE",""))

@mcp.tool()
def deckbridge_status() -> dict:
    """Read authenticated bridge capabilities. Target identity is not inferred."""
    return BridgeClient.configured().status()

@mcp.tool()
def deckbridge_snapshot() -> Image:
    """Get a fresh authorized camera frame; no file writes."""
    return Image(data=BridgeClient.configured().snapshot(),format="jpeg")

@mcp.tool()
def deckbridge_tap(key: str) -> dict:
    """One allowed navigation key, only when device reports physically armed."""
    return BridgeClient.configured().tap(key)

@mcp.tool()
def deckbridge_disarm() -> dict:
    """Request the configured bridge to stop accepting HID commands."""
    return BridgeClient.configured().disarm()

@mcp.tool()
def deckbridge_stage() -> dict:
    """Stage only a locally preapproved image; never activate or reboot."""
    return BridgeClient.configured().stage(os.environ.get("DECKBRIDGE_APPROVED_DIR",""),
                                           os.environ.get("DECKBRIDGE_APPROVED_SHA256",""))

@mcp.tool()
def hardwarebridge_capabilities() -> dict:
    """Describe supported operations on the locally configured authenticated bridge."""
    s=BridgeClient.configured().status()
    return {"protocol":s["protocol"],"capabilities":s["capabilities"],
            "armed":s.get("armed") is True,"target_identity_verified":False}

@mcp.tool()
def hardwarebridge_uart_read(cursor: int = 0, limit: int = 512) -> dict:
    """Read bounded untrusted target UART bytes; no target writes or reset."""
    return BridgeClient.configured().uart_read(cursor,limit)

@mcp.tool()
def hardwarebridge_deck_boot_status() -> dict:
    """Read virtual USB boot capsule state; this is not target boot evidence."""
    return BridgeClient.configured().boot_status()

@mcp.tool()
def hardwarebridge_deck_stage() -> dict:
    """Upload only the locally preapproved 4 MiB capsule after physical ARM; no activation."""
    return BridgeClient.configured().boot_stage(os.environ.get("DECKBRIDGE_BOOT_DIR",""),
                                                 os.environ.get("DECKBRIDGE_BOOT_SHA256",""))

@mcp.tool()
def hardwarebridge_deck_release_status() -> dict:
    """Read local release history, verified versions and pending intent; no device writes."""
    from .release_loop import configured_journal
    return configured_journal().status()

@mcp.tool()
def hardwarebridge_deck_release_reconcile() -> dict:
    """Only observe a pending deployment's version/link proof; never replay activation."""
    from .release_loop import configured_journal
    return configured_journal().reconcile(BridgeClient.configured())

@mcp.tool()
def hardwarebridge_deck_release_deploy() -> dict:
    """Deploy exactly the locally approved candidate, only when local opt-in is enabled."""
    if os.environ.get("DECKBRIDGE_ENABLE_RELEASE_DEPLOY")!="1":
        raise ValueError("operator has not enabled release deployment")
    from .release_loop import configured_journal
    return configured_journal().deploy(BridgeClient.configured(),
        os.environ.get("DECKBRIDGE_BOOT_DIR",""),os.environ.get("DECKBRIDGE_BOOT_SHA256",""))

@mcp.tool()
def hardwarebridge_deck_chat_status() -> dict:
    """Read the experimental live Deck model mailbox."""
    return BridgeClient.configured().chat_status()

@mcp.tool()
def hardwarebridge_deck_chat(prompt: str) -> dict:
    """Ask the running supported Deck model a short ASCII prompt; no commands or disk writes."""
    return BridgeClient.configured().chat(prompt)

@mcp.tool()
def hardwarebridge_deck_metrics(request_id: str = "") -> dict:
    """Read actual native CPU inference counters; optionally require one exact request ID."""
    return BridgeClient.configured().metrics(request_id or None)

@mcp.tool()
def hardwarebridge_deck_gpu_info() -> dict:
    """Read actual native PCI identity and assigned BARs; no MMIO access or GPU dispatch."""
    return BridgeClient.configured().gpu_info()

@mcp.tool()
def hardwarebridge_deck_debug_snapshot() -> dict:
    """Observe current bridge and native session evidence; no reboot or disk writes."""
    from .debug_snapshot import snapshot
    return snapshot(BridgeClient.configured())

@mcp.tool()
def hardwarebridge_deck_symbolize(address: str, build_id: str) -> dict:
    """Resolve a hex RIP against the locally configured exact ELF/EFI build pair."""
    from .symbolize import configured
    return configured(address, build_id)

if __name__=="__main__":
    mcp.run(transport="stdio")

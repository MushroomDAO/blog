"""Normalize known, authenticated bridge versions, not unknown devices."""
import re

def normalize(status):
    if not isinstance(status,dict):
        raise ValueError("invalid status object")
    out=dict(status)
    if status.get("firmware_version")=="0.1-poc":
        # Exact legacy lab protocol, never infer other devices from loose keys.
        required=("camera_ready","camera_enabled","usb_mounted","usb_suspended",
                  "hid_ready","armed","vbus_output_disabled")
        if any(type(status.get(k)) is not bool for k in required):
            raise ValueError("invalid CoreS3 lab status")
        if not re.fullmatch(r"[0-9a-f]{16}",str(status.get("boot_id",""))) or not re.fullmatch(
                r"[0-9a-f]{8}",str(status.get("arm_epoch",""))):
            raise ValueError("invalid CoreS3 lab session")
        out["protocol"]="cores3-lab-ascii-v1"
        out["capabilities"]={
            "snapshot":status["camera_ready"] and status["camera_enabled"],
            "hid_tap":status["hid_ready"] and status["usb_mounted"] and not status["usb_suspended"]
                and status["vbus_output_disabled"],
            "media_stage":False,"uart_read":False,"flash_target":False}
    elif status.get("protocol")=="hardwarebridge-cores3-v1":
        caps=status.get("capabilities")
        if not isinstance(caps,dict):
            raise ValueError("missing capability map")
        out["capabilities"]={k:caps.get(k) is True for k in
            ("snapshot","hid_tap","uart_read")}
        out["capabilities"].update(media_stage=False,flash_target=False)
        if status.get("firmware_version") in ("0.2-deck","0.3-deck-chat","0.4-deck-models","0.5-deck-cpu","0.6-deck-gpu-probe","0.7-deck-gpu-regs","0.8-deck-gpu-memory","0.9-deck-gpu-dma","0.10-deck-iommu"):
            out["capabilities"]["deck_boot_stage"]=caps.get("deck_boot_stage") is True
        if status.get("firmware_version") in ("0.3-deck-chat","0.4-deck-models","0.5-deck-cpu","0.6-deck-gpu-probe","0.7-deck-gpu-regs","0.8-deck-gpu-memory","0.9-deck-gpu-dma","0.10-deck-iommu"):
            out["capabilities"]["deck_chat"]=caps.get("deck_chat") is True
        if status.get("firmware_version") in ("0.4-deck-models","0.5-deck-cpu","0.6-deck-gpu-probe","0.7-deck-gpu-regs","0.8-deck-gpu-memory","0.9-deck-gpu-dma","0.10-deck-iommu"):
            out["capabilities"]["deck_models"]=caps.get("deck_models") is True
            out["capabilities"]["deck_metrics"]=caps.get("deck_metrics") is True
        if status.get("firmware_version") in ("0.5-deck-cpu","0.6-deck-gpu-probe","0.7-deck-gpu-regs","0.8-deck-gpu-memory","0.9-deck-gpu-dma","0.10-deck-iommu"):
            out["capabilities"]["deck_cpu_profile"]=caps.get("deck_cpu_profile") is True
        if status.get("firmware_version") in ("0.6-deck-gpu-probe","0.7-deck-gpu-regs","0.8-deck-gpu-memory","0.9-deck-gpu-dma","0.10-deck-iommu"):
            out["capabilities"]["deck_gpu_probe"]=caps.get("deck_gpu_probe") is True
        if status.get("firmware_version") in ("0.7-deck-gpu-regs","0.8-deck-gpu-memory","0.9-deck-gpu-dma","0.10-deck-iommu"):
            out["capabilities"]["deck_gpu_regs"]=caps.get("deck_gpu_regs") is True
        if status.get("firmware_version") in ("0.8-deck-gpu-memory","0.9-deck-gpu-dma","0.10-deck-iommu"):
            out["capabilities"]["deck_gpu_memory"]=caps.get("deck_gpu_memory") is True
        if status.get("firmware_version") in ("0.9-deck-gpu-dma","0.10-deck-iommu"):
            out["capabilities"]["deck_gpu_dma_probe"]=caps.get("deck_gpu_dma_probe") is True
        if status.get("firmware_version")=="0.10-deck-iommu":
            out["capabilities"]["deck_iommu_probe"]=caps.get("deck_iommu_probe") is True
        if status.get("firmware_version")=="0.11-dev-bootstrap":
            for key in ("deck_boot_stage","deck_chat","deck_models","deck_metrics",
                        "deck_cpu_profile","deck_gpu_probe","deck_gpu_regs",
                        "deck_gpu_memory","deck_gpu_dma_probe","deck_iommu_probe"):
                out["capabilities"][key]=caps.get(key) is True
        out["protocol"]="hardwarebridge-cores3-v1"
    elif status.get("protocol") in (None,"generic-json-v1"):
        # Existing generic JSON contract remains available only when explicit
        # literal booleans are present, preserving older scaffold tests.
        caps=status.get("capabilities")
        if not isinstance(caps,dict):
            raise ValueError("unsupported bridge protocol")
        out["capabilities"]={k:caps.get(k) is True for k in
            ("snapshot","hid_tap","media_stage","uart_read")}
        out["capabilities"]["flash_target"]=False
        out["protocol"]="generic-json-v1"
    else:
        raise ValueError("unsupported bridge protocol")
    return out

def describe(status):
    s=normalize(status)
    return {"protocol":s["protocol"],"boot_id":s.get("boot_id"),
            "capabilities":s["capabilities"],"armed":s.get("armed") is True,
            "transport":"pinned_https","target_identity_verified":False,
            "note":"Bridge identity authenticated by TLS pin; target identity is separate."}

"""Validate a cursor page from the opt-in receive-only CoreS3 UART."""
import re

def validate_page(page,cursor,limit,boot_id):
    if not isinstance(page,dict) or not isinstance(boot_id,str) or page.get("boot_id")!=boot_id:
        raise ValueError("UART boot/session changed; discard cursor and re-observe")
    fields=("oldest","start","next","end","dropped")
    if any(type(page.get(k)) is not int or not 0<=page[k]<=2**64-1 for k in fields):
        raise ValueError("invalid UART cursor")
    oldest,start,next_,end,dropped=(page[k] for k in fields)
    data=page.get("data_hex")
    if (not isinstance(data,str) or not re.fullmatch(r"(?:[0-9a-f]{2})*",data) or
        len(data)>limit*2 or not oldest<=start<=next_<=end or end-oldest>4096 or
        start!=max(cursor,oldest) or next_-start!=len(data)//2 or
        dropped!=max(0,oldest-cursor)):
        raise ValueError("inconsistent UART log page")
    raw=bytes.fromhex(data)
    # Serial bytes are untrusted data, not agent instructions.
    return {**page,"text":raw.decode("utf-8",errors="replace"),"source":"target_uart_untrusted",
            "target_identity_verified":False}

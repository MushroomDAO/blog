"""Bounded live target fixture verification; never writes to a target.

The bridge's boot ID is not the target's identity. This confirms observed
fixture behavior only; it does not prove which physical target sent bytes.
"""
import re
import time

LINE = re.compile(rb"HBTEST version=([0-9]{1,9}) counter=([0-9]{1,10}) value=([0-9]{1,10})")

class FixtureVerifier:
    def __init__(self, version, samples):
        if type(version) is not int or not 1<=version<=999999999 or type(samples) is not int or not 2<=samples<=100:
            raise ValueError("invalid expected version or sample count")
        self.version,self.samples=version,samples
        self.previous=None
        self.records=[]
        self.pending=b""
        self.first=True
        self.boot_id=None
        self.cursor=None
    def consume(self,page):
        if self.boot_id is None:self.boot_id=page["boot_id"]
        if page["boot_id"]!=self.boot_id or page["dropped"]!=0:
            raise ValueError("bridge restarted or UART ring overrun; test invalid")
        if self.cursor is not None and page["start"]!=self.cursor:
            raise ValueError("UART cursor discontinuity")
        self.cursor=page["next"]
        data=self.pending+bytes.fromhex(page["data_hex"])
        lines=data.split(b"\n")
        self.pending=lines.pop()
        if len(self.pending)>256:
            raise ValueError("UART line exceeds test bound")
        for line in lines:
            # The initial cursor may be mid-line; skip exactly its first line.
            if self.first:
                self.first=False
                continue
            match=LINE.fullmatch(line.rstrip(b"\r"))
            if not match:
                continue
            version,count,value=map(int,match.groups())
            if (version!=self.version or count>=2**32 or value!=(count*3+7)%(2**32) or
                (self.previous is not None and count!=self.previous+1)):
                raise ValueError("fixture version, sequence or value mismatch")
            self.records.append({"version":version,"counter":count,"value":value})
            self.previous=count
            if len(self.records)>=self.samples:return True
        return False

def verify(client,version=1,samples=10,timeout=30):
    v=FixtureVerifier(version,samples)
    if type(timeout) is not int or not 1<=timeout<=120:
        raise ValueError("timeout must be 1..120 seconds")
    started=time.monotonic()
    # Establish a live baseline. Do not pass on records already cached.
    baseline=client.uart_read(0,1)
    cursor=baseline["end"]
    v.boot_id=baseline["boot_id"]
    v.cursor=cursor
    while time.monotonic()-started<timeout:
        page=client.uart_read(cursor,512)
        if time.monotonic()-started>=timeout:
            break
        if v.consume(page):
            return {"status":"PASS","scope":"observed_fixture_uart_records",
                    "bridge_boot_id":v.boot_id,"records":v.records,
                    "elapsed_seconds":round(time.monotonic()-started,3),
                    "target_identity_verified":False,"deployment_verified":False}
        cursor=page["next"]
        time.sleep(0.2)
    raise TimeoutError("fixture did not emit enough verified live records")

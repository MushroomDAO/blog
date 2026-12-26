from pathlib import Path
import argparse,hashlib,json
EXPECTED_MANIFEST_SHA256 = '1ef41c97c49dff981e2f828f0613efd0f9374fecd324878cbc6bcc74d3e97898'
ap=argparse.ArgumentParser();ap.add_argument('model_dir',type=Path);a=ap.parse_args();root=a.model_dir.expanduser().resolve();manifest=root/'SHA256SUMS'
if not manifest.is_file():raise SystemExit('Missing SHA256SUMS: complete the pinned download first.')
if hashlib.sha256(manifest.read_bytes()).hexdigest()!=EXPECTED_MANIFEST_SHA256:raise SystemExit('Manifest differs from pinned release; stop and review the revision.')
verified=0
for line in manifest.read_text().splitlines():
 if not line.strip():continue
 digest,name=line.split(maxsplit=1);file=(root/name.lstrip('*')).resolve()
 if not file.is_relative_to(root):raise SystemExit('Invalid path in checksum manifest.')
 if not file.is_file():raise SystemExit('Missing checkpoint file: '+name)
 h=hashlib.sha256()
 with file.open('rb')as f:
  for block in iter(lambda:f.read(8*1024*1024),b''):h.update(block)
 if h.hexdigest()!=digest:raise SystemExit('Checksum mismatch: '+name)
 verified+=1
print(json.dumps({'verifiedManifestEntries':verified,'manifestSha256':EXPECTED_MANIFEST_SHA256}))

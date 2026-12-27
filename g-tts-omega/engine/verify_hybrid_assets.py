import hashlib,json,sys
from pathlib import Path
from gtts import digest
a=Path(sys.argv[1]);m=json.loads(Path(__file__).with_name('hybrid-assets.json').read_text())
for r in m:
 p=a/r['path']
 if 'sha256' in r:
  assert p.stat().st_size==r['bytes'] and digest(p)==r['sha256'],r['path']
 else:
  rows=[str(f.relative_to(p))+' '+digest(f) for f in sorted(p.rglob('*')) if f.is_file()]
  assert len(rows)==r['files'] and hashlib.sha256('\n'.join(rows).encode()).hexdigest()==r['tree_sha256'],r['path']
print(f'{len(m)}/{len(m)} assets/hash trees verified')

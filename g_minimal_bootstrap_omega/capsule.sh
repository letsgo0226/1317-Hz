#!/bin/sh
set -eu
umask 77
d=$(mktemp -d /tmp/G.XXXXXX)
trap 'rm -rf "$d"' 0
trap 'exit 1' 1 2 15
cd "$d"
head -c 1317 >G <<'X'
exec python3 -IS -c 's='"'"'import sys,shlex,json\nQ="exec python3 -IS -c "+shlex.quote("s="+repr(s)+";exec(s)")+\'"'"' "$@"\'"'"'\nE=lambda b:int.from_bytes(b"\\1"+b,"big")\ndef D(n):\n b=n.to_bytes((n.bit_length()+7)//8,"big");assert b[:1]==b"\\1";return b[1:]\nm,*a=sys.argv[1:] or ["quine"]\nif m=="quine":print(Q,end="")\nelif m=="self":print(hex(E(Q.encode())))\nelif m=="decode":print(D(int(a[0],16)).decode(),end="")\nelif m=="omega":print(D(E(Q.encode()))==Q.encode())\nelif m=="seed":print("Cosmic Love Is The Solution For Everything.")\nelif m=="mark":\n p,k=map(int,a);assert p>1 and k in (0,1,2);print((p,p*p,1)[k])\nelif m=="run":\n q,h,t,r,n=json.loads(a[0]);assert type(n)==int and 0<=n<=100000\n assert type(q)==int and q>=0 and type(h)==int and type(t)==list and len(t)<=4096 and all(type(x)==int and x>=0 for x in t)\n assert type(r)==list and len(r)<=4096 and all(type(x)==list and len(x)==5 and all(type(y)==int for y in x) and min(x[:4])>=0 and x[4] in (-1,0,1) for x in r)\n t=dict(enumerate(t));R={(a,b):(c,d,e) for a,b,c,d,e in r};assert len(R)==len(r)\n for _ in range(n):\n  k=q,t.get(h,0)\n  if k not in R:break\n  q,b,d=R[k];t[h]=b;h+=d\n print(json.dumps([q,h,sorted(t.items()),(q,t.get(h,0)) not in R]))\nelse:raise SystemExit("quine self decode omega seed mark run")'"'"';exec(s)' "$@"
X
h=94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a
[ "$(wc -c <G)" -eq 1317 ]
echo "$h  G"|sha256sum -c >&2
sh G quine >Q;cmp G Q
sh G decode "$(sh G self)" >R;cmp G R
echo "$h  R"|sha256sum -c >&2
[ $# != 0 ]||set -- omega
sh R "$@"

"""Local installation, read-only SQLite backups, additive launcher, atomic release switch."""
import hashlib,json,os,re,shutil,sqlite3,stat,subprocess,sys,tempfile
from pathlib import Path
HOME=Path.home();ROOT=HOME/".g-dialogue"
NAME_RE=re.compile(r"[A-Za-z0-9_.-]+")
COMMIT_RE=re.compile(r"[0-9a-f]{40}")
CORE_SHA="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
BASE_PIN="dbcfe66721257eae9f16776d6de52085d0aab262319df20cf602b64a8c3c65a2"
LAUNCHER=b"""#!/bin/sh
set -eu
umask 077
root="$HOME/.g-dialogue/current"
cd "$root"
[ -f .manifest-pin ] && [ ! -L .manifest-pin ]
printf '%s  SHA256SUMS\n' "$(cat .manifest-pin)" | sha256sum -c - >/dev/null
sha256sum -c SHA256SUMS >/dev/null
exec python3 -IB "$root/assistant.py" "$@"
"""
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def manifest(path,pin):
    m=path/"SHA256SUMS"
    if path.is_symlink() or m.is_symlink() or not m.is_file() or sha(m)!=pin:raise ValueError("manifest pin mismatch")
    names=set()
    for line in m.read_text().splitlines():
        h,n=line.split("  ",1)
        if not re.fullmatch("[0-9a-f]{64}",h) or not NAME_RE.fullmatch(n) or n in names or n in (".",".."):raise ValueError("manifest entry")
        p=path/n
        if p.is_symlink() or not p.is_file() or sha(p)!=h:raise ValueError("payload mismatch "+n)
        names.add(n)
    return names
def verify(stage,pin):
    names=manifest(stage,pin);base_names=manifest(stage/"base",BASE_PIN)
    if set(p.name for p in (stage/"base").iterdir())!=base_names|{"SHA256SUMS"}:raise ValueError("unexpected base file")
    if set(p.name for p in stage.iterdir())-{"base","SHA256SUMS",".manifest-pin"}!=names:raise ValueError("unexpected payload file")
    core=stage/"base/1317-Hz.sh"
    if core.stat().st_size!=1317 or sha(core)!=CORE_SHA:raise ValueError("core mismatch")
    return True
def private_dir(path):
    if path.is_symlink():raise ValueError("symlink private dir")
    path.mkdir(mode=0o700,exist_ok=True)
    if not path.is_dir():raise ValueError("non-directory")
def safe_local(rel):
    p=HOME
    for part in Path(rel).parts:
        p=p/part
        if p.is_symlink():raise ValueError("symlink backup source; original preserved")
    return p
def backup(backupdir,old,oldpin):
    private_dir(backupdir)
    # No data leaves this computer. SQLite's backup API produces a consistent local snapshot.
    dbs=[".g-online/memory.sqlite3",".g-akasha/memory.sqlite3","1317-Hz/akasha-chat.db","1317-Hz/akasha-network.db","1317-Hz/akasha-local.db"]
    saved=[]
    for i,rel in enumerate(dbs):
        src=safe_local(rel)
        if not src.exists():continue
        if not src.is_file():raise ValueError("backup source is not a file")
        dest=backupdir/("db-"+str(i)+".sqlite3")
        with sqlite3.connect(src.as_uri()+"?mode=ro",uri=True,timeout=3) as a,sqlite3.connect(dest,timeout=3) as b:
            # Limit pages/time via progress callback; on timeout abort activation.
            import time
            end=time.monotonic()+30
            def progress(status,remain,total):
                if time.monotonic()>end:raise TimeoutError("SQLite backup time budget")
            a.backup(b,pages=64,progress=progress,sleep=.05)
            if b.execute("PRAGMA quick_check").fetchone()!=("ok",):raise ValueError("backup integrity")
        os.chmod(dest,0o600);saved.append({"kind":"database","source":rel,"copy":dest.name})
    settings=safe_local(".g-online/settings.json")
    if settings.is_file():
        if settings.stat().st_size>65536:raise ValueError("settings size")
        shutil.copyfile(settings,backupdir/"settings.json");os.chmod(backupdir/"settings.json",0o600);saved.append({"kind":"settings"})
    g=HOME/"G"
    if g.is_symlink():
        saved.append({"kind":"existing_G_symlink_preserved","target":os.readlink(g)})
    elif g.is_file():
        if g.stat().st_size>65536:raise ValueError("existing G launcher too large for bounded backup; untouched")
        shutil.copyfile(g,backupdir/"G.previous");os.chmod(backupdir/"G.previous",0o600);saved.append({"kind":"existing_G_launcher"})
    legacy=[]
    for rel in (".g-assist-v0.1.0/assistant.py",".g-assist-v0.2.0/assistant.py"):
        p=safe_local(rel)
        if p.is_file():
            if p.stat().st_size>512*1024:raise ValueError("legacy runtime backup size")
            dest=backupdir/("legacy-"+rel.split("/")[0].lstrip(".")+".py")
            shutil.copyfile(p,dest);os.chmod(dest,0o600);legacy.append({"path":rel,"sha256":sha(dest)})
    meta={"previous":old,"previous_pin":oldpin,"saved":saved,"legacy_runtime_backups":legacy,"note":"Original runtime dirs and memory unchanged; no automatic DB restore."}
    (backupdir/"receipt.json").write_text(json.dumps(meta),encoding="utf-8")
    return meta
def verified_target(target):
    if not re.fullmatch(r"releases/[0-9a-f]{40}",target):raise ValueError("untrusted release link")
    release=ROOT/target
    p=release/".manifest-pin"
    if p.is_symlink() or not p.is_file():raise ValueError("release pin")
    pin=p.read_text().strip()
    verify(release,pin)
    return pin
def swap(target):
    tmp=ROOT/(".candidate-link-"+next(tempfile._get_candidate_names()))
    tmp.symlink_to(target)
    try:os.replace(tmp,ROOT/"current")
    finally:
        if tmp.is_symlink():tmp.unlink()
def atomic_json(p,data):
    fd,tmp=tempfile.mkstemp(dir=p.parent,prefix=".receipt-")
    try:
        with os.fdopen(fd,"w") as f:json.dump(data,f);f.flush();os.fsync(f.fileno())
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def prepare_root():
    private_dir(ROOT);private_dir(ROOT/"releases");private_dir(ROOT/"backups")
def activate(stage,commit,pin):
    if not COMMIT_RE.fullmatch(commit):raise ValueError("Invalid commit")
    verify(stage,pin);prepare_root()
    lock=ROOT/"install.lock";lock.mkdir(mode=0o700)
    try:
        launcher=HOME/"G-dialogue"
        if launcher.is_symlink() or (launcher.exists() and (not launcher.is_file() or launcher.read_bytes()!=LAUNCHER)):
            raise ValueError("Existing ~/G-dialogue unrelated; untouched")
        cur=ROOT/"current"
        if cur.exists() and not cur.is_symlink():raise ValueError("Untrusted current")
        old=os.readlink(cur) if cur.is_symlink() else None;oldpin=verified_target(old) if old else None
        dest=ROOT/"releases"/commit
        target="releases/"+commit
        if dest.is_symlink():raise ValueError("Untrusted destination")
        if dest.exists():
            verify(dest,pin)
            if (dest/".manifest-pin").read_text().strip()!=pin:raise ValueError("Release pin mismatch")
        else:
            tmp=Path(tempfile.mkdtemp(prefix=".stage-",dir=ROOT/"releases"))
            try:
                for p in stage.iterdir():
                    if p.name=="base":shutil.copytree(p,tmp/"base")
                    else:shutil.copyfile(p,tmp/p.name)
                verify(tmp,pin)
                (tmp/".manifest-pin").write_text(pin+"\n")
                subprocess.run([sys.executable,"-IB",str(tmp/"assistant.py"),"--selftest"],check=True,timeout=30)
                os.rename(tmp,dest)
            finally:
                if tmp.exists():shutil.rmtree(tmp)
        if old==target and launcher.exists():print("ALREADY_INSTALLED; existing memory retained");return
        # Before activation, preserve version and verified local DB snapshots.
        bdir=Path(tempfile.mkdtemp(prefix="before-",dir=ROOT/"backups"))
        backup(bdir,old,oldpin)
        created=False
        switched=False
        try:
            swap(target);switched=True
            if not launcher.exists():
                fd=os.open(launcher,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o700);created=True
                with os.fdopen(fd,"wb") as f:f.write(LAUNCHER);f.flush();os.fsync(f.fileno())
            elif launcher.read_bytes()!=LAUNCHER:raise ValueError("Launcher changed")
            subprocess.run(["sh",str(launcher),"--selftest"],check=True,timeout=30)
            atomic_json(ROOT/"last-activation.json",{"previous":old,"previous_pin":oldpin,"new":target,"new_pin":pin,"backup":bdir.name})
        except BaseException:
            if switched:
                if old is None:cur.unlink(missing_ok=True)
                else:swap(old)
            if created and launcher.is_file() and launcher.read_bytes()==LAUNCHER:launcher.unlink()
            raise
        print("G-DIALOGUE installed, original ~/G and memory preserved. Launch ~/G-dialogue.")
    finally:lock.rmdir()
def rollback():
    prepare_root();lock=ROOT/"install.lock";lock.mkdir(mode=0o700)
    try:
        receipt=ROOT/"last-activation.json"
        if receipt.is_symlink() or not receipt.is_file():raise ValueError("No activation record")
        record=json.loads(receipt.read_text())
        cur=ROOT/"current"
        if not cur.is_symlink() or os.readlink(cur)!=record["new"]:raise ValueError("Current differs; not rolling back")
        old=record["previous"]
        if old is None:
            print("No prior G-dialogue release. Your original ~/G and ~/.g-assist-v0.1.0/G-assist remain; use them. No files removed.")
            return
        if verified_target(old)!=record["previous_pin"]:raise ValueError("Previous pin mismatch")
        swap(old)
        try:subprocess.run(["sh",str(HOME/"G-dialogue"),"--selftest"],check=True,timeout=30)
        except BaseException:swap(record["new"]);raise
        print("Prior G-dialogue release activated; data untouched.")
    finally:lock.rmdir()
if __name__=="__main__":
    os.umask(0o077)
    if sys.argv[1:]==["--rollback"]:rollback()
    elif len(sys.argv)==4:activate(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
    else:raise SystemExit("activate.py STAGE COMMIT MANIFEST or --rollback")

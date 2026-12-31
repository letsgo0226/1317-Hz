"""Atomic installer activation; inspect known path metadata, never DB contents."""
import os,sys,pathlib,hashlib,subprocess,tempfile,shutil,re
HOME=pathlib.Path.home();ROOT=HOME/".g-online"
LEGACY=[
 b'#!/bin/sh\ncd "$HOME/1317-Hz" || exit 1\numask 077\nexec python3 G-chat.py\n',
 b'#!/bin/sh\ncd "$HOME/1317-Hz" || exit 1\numask 077\nexec python3 G-network.py\n',
 b'#!/bin/sh\nset -eu\numask 077\nexec python3 -I "$HOME/.g-akasha/current/G-chat.py" "$@"\n',
 b'#!/bin/sh\nset -eu\numask 077\nexec python3 -I "$HOME/.g-akasha-multi/current/multilingual.py" "$@"\n',
 b'#!/bin/sh\nexec sh "$HOME/1317-Hz/G-CHAT.sh"\n',
]
def known(p,candidate):
    if not p.exists() and not p.is_symlink():return "ABSENT"
    if p.is_symlink() or not p.is_file() or p.stat().st_size>4096:return "UNKNOWN"
    b=p.read_bytes()
    if b==candidate:return "CURRENT"
    if b in LEGACY:return "RECOGNIZED_LEGACY"
    # A prior canonical launcher is recognized only after its recorded release
    # manifest is checked, never by arbitrary path or generic text matching.
    try:
        cur=ROOT/"current"
        if not ROOT.is_symlink() and cur.is_symlink() and re.fullmatch(r"releases/[0-9a-f]{40}",os.readlink(cur)):
            release=ROOT/os.readlink(cur)
            pin=release/".manifest-pin"
            if not release.is_symlink() and pin.is_file() and not pin.is_symlink():
                verified(release,pin.read_text().strip())
                if b==(release/"G").read_bytes():return "RECOGNIZED_CURRENT_RELEASE"
    except (ValueError,OSError):pass
    return "UNKNOWN"
def diagnose(candidate):
    out={"~/G":known(HOME/"G",candidate)}
    for n in (".g-akasha",".g-bootstrap","1317-Hz",".g-akasha-multi",".g-online"):
        p=HOME/n; out["~/"+n]="SYMLINK" if p.is_symlink() else "DIRECTORY" if p.is_dir() else "OTHER" if p.exists() else "ABSENT"
    print("INSTALL_PATHS",out)
    return out["~/G"]
def verified(stage,manifest):
    sf=stage/"SHA256SUMS"
    if sf.is_symlink() or hashlib.sha256(sf.read_bytes()).hexdigest()!=manifest:raise ValueError("Pinned manifest mismatch")
    for ln in sf.read_text().splitlines():
        digest,name=ln.split("  ",1)
        if not re.fullmatch(r"[0-9a-f]{64}",digest) or not re.fullmatch(r"[A-Za-z0-9_.-]+",name):raise ValueError("Invalid manifest")
        p=stage/name
        if p.is_symlink() or not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:raise ValueError("Candidate integrity")
    if (stage/"1317-Hz.sh").stat().st_size!=1317 or hashlib.sha256((stage/"1317-Hz.sh").read_bytes()).hexdigest()!="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a":raise ValueError("Core integrity")
def activate(stage,commit,manifest):
    if not re.fullmatch(r"[0-9a-f]{40}",commit):raise ValueError("Invalid release")
    verified(stage,manifest)
    candidate=(stage/"G").read_bytes()
    status=diagnose(candidate)
    if status=="UNKNOWN":raise ValueError("Existing ~/G unrelated or unrecognized; preserved. No changes.")
    if ROOT.is_symlink():raise ValueError("Untrusted canonical directory")
    ROOT.mkdir(mode=0o700,exist_ok=True)
    rel=ROOT/"releases";backups=ROOT/"backups"
    for p in (rel,backups):
        if p.is_symlink():raise ValueError("Untrusted release path")
        p.mkdir(mode=0o700,exist_ok=True)
    lock=ROOT/"install.lock"
    lock.mkdir(mode=0o700)
    try:
        # self-test candidate before any activation or launcher replacement.
        subprocess.run([sys.executable,"-I",str(stage/"online.py"),"--selftest"],check=True,timeout=20)
        cur=ROOT/"current";dest=rel/commit
        if cur.exists() and not cur.is_symlink():raise ValueError("Untrusted current")
        oldcur=os.readlink(cur) if cur.is_symlink() else None
        if oldcur is not None and not re.fullmatch(r"releases/[0-9a-f]{40}",oldcur):raise ValueError("Untrusted current target")
        if dest.is_symlink():raise ValueError("Untrusted release destination")
        if dest.exists():
            verified(dest,manifest)
            if (dest/".manifest-pin").is_symlink() or (dest/".manifest-pin").read_text().strip()!=manifest:raise ValueError("Release pin mismatch")
        else:
            d=pathlib.Path(tempfile.mkdtemp(prefix=".candidate-",dir=rel))
            try:
                for f in stage.iterdir():
                    if f.is_file() and not f.is_symlink():shutil.copyfile(f,d/f.name)
                verified(d,manifest); (d/".manifest-pin").write_text(manifest+"\n"); os.rename(d,dest)
            finally:
                if d.exists():shutil.rmtree(d)
        launcher=HOME/"G";backup=None
        # Recheck immediately before modification, refuse unexpected drift.
        if known(launcher,candidate)!=status:raise ValueError("Launcher changed; preserved")
        if status!="ABSENT":
            fd,tmp=tempfile.mkstemp(prefix="G.previous-",dir=backups)
            with os.fdopen(fd,"wb") as f:f.write(launcher.read_bytes());f.flush();os.fsync(f.fileno())
            backup=pathlib.Path(tmp);os.chmod(backup,0o700)
        def swap_link(target):
            tmp=ROOT/(".current-"+next(tempfile._get_candidate_names()))
            tmp.symlink_to(target);os.replace(tmp,cur)
        def swap_launcher(data):
            fd,tmp=tempfile.mkstemp(prefix=".G-",dir=HOME)
            try:
                with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
                os.chmod(tmp,0o700);os.replace(tmp,launcher)
            finally:
                if os.path.exists(tmp):os.unlink(tmp)
        switched=False
        try:
            swap_link("releases/"+commit);switched=True
            swap_launcher(candidate)
            # Post-activation verify through the exact launcher, no network/DB.
            subprocess.run([str(launcher),"--selftest"],check=True,timeout=20)
        except BaseException:
            if switched:
                if oldcur is None:cur.unlink(missing_ok=True)
                else:swap_link(oldcur)
            if backup is None:launcher.unlink(missing_ok=True)
            else:swap_launcher(backup.read_bytes())
            raise
        print("G-ONLINE-OMEGA 2.0.0 INSTALLED; legacy data preserved; launch ~/G")
    finally:lock.rmdir()
def main():
    if len(sys.argv)!=4:raise SystemExit("Usage migrate.py stage commit manifest")
    activate(pathlib.Path(sys.argv[1]),sys.argv[2],sys.argv[3])
if __name__=="__main__":main()

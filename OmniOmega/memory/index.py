"""Offline evidence index; no network, execution, or authorization interface."""
import sqlite3
from contextlib import closing

class MemoryIndex:
    def __init__(self, path=":memory:"):
        self.db=sqlite3.connect(path)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA secure_delete=ON")
        self.db.execute("PRAGMA journal_mode=DELETE")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS sources(
          name TEXT PRIMARY KEY, enabled INTEGER NOT NULL CHECK(enabled IN (0,1)));
        CREATE TABLE IF NOT EXISTS records(
          source TEXT NOT NULL REFERENCES sources(name), key TEXT NOT NULL,
          rev INTEGER NOT NULL CHECK(rev>=0), payload TEXT NOT NULL,
          observed_at TEXT NOT NULL, status TEXT NOT NULL
          CHECK(status IN ('OBSERVED','CONDITIONAL','VERIFIED','UNKNOWN','CONTRADICTED')),
          PRIMARY KEY(source,key));
        CREATE TABLE IF NOT EXISTS edges(
          ds TEXT NOT NULL, dk TEXT NOT NULL, ps TEXT NOT NULL, pk TEXT NOT NULL,
          PRIMARY KEY(ds,dk,ps,pk),
          FOREIGN KEY(ds,dk) REFERENCES records(source,key) ON DELETE CASCADE,
          FOREIGN KEY(ps,pk) REFERENCES records(source,key) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS blocked(
          source TEXT NOT NULL, key TEXT NOT NULL, rev INTEGER NOT NULL,
          reason TEXT NOT NULL CHECK(reason IN('DELETED','FORGOTTEN','INVALIDATED')),
          PRIMARY KEY(source,key));
        """)
    def close(self): self.db.close()
    def enroll(self, source):
        """Register a previously independently authorized read-only scope.
        Not an authorization check itself; cannot reinstate a revoked source."""
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO sources VALUES(?,1)",(source,))
    def _descendants(self, source,key):
        return self.db.execute("""
        WITH RECURSIVE d(s,k) AS (
          SELECT ds,dk FROM edges WHERE ps=? AND pk=?
          UNION SELECT e.ds,e.dk FROM edges e JOIN d ON e.ps=d.s AND e.pk=d.k
        ) SELECT d.s,d.k,r.rev FROM d JOIN records r ON r.source=d.s AND r.key=d.k
        """,(source,key)).fetchall()
    def _invalidate_dependents(self, source,key):
        for s,k,rev in self._descendants(source,key):
            self.db.execute("INSERT OR REPLACE INTO blocked VALUES(?,?,?,'INVALIDATED')",(s,k,rev))
            self.db.execute("DELETE FROM records WHERE source=? AND key=?",(s,k))
    def put(self, source,key,rev,payload,observed_at,status="OBSERVED",parents=()):
        """Only current data; monotonically increasing source-local revision."""
        if not isinstance(rev,int) or isinstance(rev,bool) or rev<0: raise ValueError("revision")
        parents=set(tuple(p) for p in parents)
        with self.db:
            if self.db.execute("SELECT enabled FROM sources WHERE name=?",(source,)).fetchone()!=(1,):
                return "UNAUTHORIZED_SCOPE"
            tomb=self.db.execute("SELECT rev,reason FROM blocked WHERE source=? AND key=?",(source,key)).fetchone()
            if tomb and (tomb[1] in ("DELETED","FORGOTTEN") or rev<=tomb[0]):
                return "BLOCKED"
            old=self.db.execute("SELECT rev,payload,observed_at,status FROM records WHERE source=? AND key=?",(source,key)).fetchone()
            if old and old[0]>=rev:
                existing=set(self.db.execute("SELECT ps,pk FROM edges WHERE ds=? AND dk=?",(source,key)))
                return "UNCHANGED" if old==(rev,payload,observed_at,status) and existing==parents else "STALE_OR_CONFLICT"
            if (source,key) in parents or parents.intersection((s,k) for s,k,_ in self._descendants(source,key)):
                return "CYCLE"
            if any(not self.db.execute("SELECT 1 FROM records WHERE source=? AND key=?",p).fetchone() for p in parents):
                return "MISSING_PARENT"
            if old:
                self._invalidate_dependents(source,key)
                self.db.execute("DELETE FROM records WHERE source=? AND key=?",(source,key))
            self.db.execute("INSERT INTO records VALUES(?,?,?,?,?,?)",(source,key,rev,payload,observed_at,status))
            self.db.execute("DELETE FROM blocked WHERE source=? AND key=?",(source,key))
            self.db.executemany("INSERT INTO edges VALUES(?,?,?,?)",[(source,key,*p) for p in sorted(parents)])
            return "UPDATED" if old else "INSERTED"
    def erase(self,source,key,rev,forget=False):
        """Drop record and descendants; retain opaque anti-replay marker only.
        Use synthetic or pseudonymous keys, never titles/text/credentials."""
        if not isinstance(rev,int) or isinstance(rev,bool) or rev<0: raise ValueError("revision")
        with self.db:
            old=self.db.execute("SELECT rev FROM records WHERE source=? AND key=?",(source,key)).fetchone()
            tomb=self.db.execute("SELECT rev FROM blocked WHERE source=? AND key=?",(source,key)).fetchone()
            rev=max(rev,old[0] if old else 0,tomb[0] if tomb else 0)
            self._invalidate_dependents(source,key)
            self.db.execute("DELETE FROM records WHERE source=? AND key=?",(source,key))
            self.db.execute("INSERT OR REPLACE INTO blocked VALUES(?,?,?,?)",(source,key,rev,"FORGOTTEN" if forget else "DELETED"))
    def revoke(self,source):
        """Purge entire read scope and affected dependent records, then deny replay."""
        with self.db:
            self.db.execute("INSERT INTO sources VALUES(?,0) ON CONFLICT(name) DO UPDATE SET enabled=0",(source,))
            keys=self.db.execute("SELECT key FROM records WHERE source=?",(source,)).fetchall()
            for (key,) in keys: self._invalidate_dependents(source,key)
            self.db.execute("DELETE FROM records WHERE source=?",(source,))
            self.db.execute("DELETE FROM blocked WHERE source=?",(source,))
    def snapshot(self):
        return [{"source":s,"key":k,"revision":r,"payload":p,"observed_at":t,"status":st}
                for s,k,r,p,t,st in self.db.execute("SELECT * FROM records ORDER BY source,key")]
    def provenance(self):
        return list(self.db.execute("SELECT ds,dk,ps,pk FROM edges ORDER BY ds,dk,ps,pk"))
    def coverage(self, *, authorized_count=None,historic_count=None):
        """Cardinalities externally independently verified or None. Never infer
        global denominator from page sizes; 'scope enrolled' is not authorization."""
        m=self.db.execute("SELECT COUNT(*) FROM records").fetchone()[0]
        for n in (authorized_count,historic_count):
            if n is not None and (type(n) is not int or n<m): raise ValueError("M⊆A⊆H count constraint")
        if authorized_count is not None and historic_count is not None and authorized_count>historic_count:
            raise ValueError("A⊆H count constraint")
        return {"M_records":m,"A_verified":authorized_count,"H_verified":historic_count,
                "M_over_H":m/historic_count if historic_count else None,
                "meaning":"Scoped record counts, not proof of set inclusion or comprehension",
                "authorization":"NOT_GRANTED_BY_MEMORY"}

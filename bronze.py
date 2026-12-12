"""Local ingestion from an immutable, trusted manifest and JSONL files."""
import hashlib
import json
from contracts import FIELDS, errors


def read_batch(root):
    meta = json.loads((root / "manifest.json").read_bytes())["feeds"]
    if set(meta) != set(FIELDS):
        raise ValueError("feed list")
    result = []
    for name in sorted(meta):
        payload = (root / (name + ".jsonl")).read_bytes()
        lines = payload.splitlines()
        if (hashlib.sha256(payload).hexdigest() != meta[name]["sha256"]
                or len(lines) != meta[name]["rows"]):
            raise ValueError(name)
        for number, raw in enumerate(lines, 1):
            try:
                row = json.loads(raw)
                issues = errors(name, row) if isinstance(row, dict) else ["object"]
            except ValueError:
                issues = ["json"]
            result.append((name, number, raw, issues))
    return result


def initialize(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS raw(
      batch TEXT, feed TEXT, line INTEGER, payload BLOB, issues TEXT,
      loaded TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(batch,feed,line));
    CREATE TABLE IF NOT EXISTS batches(batch TEXT PRIMARY KEY, digest TEXT);
    CREATE VIEW IF NOT EXISTS quarantine AS SELECT * FROM raw WHERE issues!='[]';
    CREATE VIEW IF NOT EXISTS accepted AS SELECT * FROM raw WHERE issues='[]';
    CREATE TRIGGER IF NOT EXISTS immutable BEFORE UPDATE ON raw
      BEGIN SELECT RAISE(ABORT,'immutable'); END;
    CREATE TRIGGER IF NOT EXISTS keep_raw BEFORE DELETE ON raw
      BEGIN SELECT RAISE(ABORT,'immutable'); END;
    """)


def land(db, root, batch):
    with db:
        return _land(db, root, batch)


def _land(db, root, batch):
    rows = read_batch(root)
    digest = hashlib.sha256((root / "manifest.json").read_bytes()).hexdigest()
    db.execute("INSERT OR IGNORE INTO batches VALUES (?,?)", (batch, digest))
    if db.execute("SELECT digest FROM batches WHERE batch=?", (batch,)).fetchone()[0] != digest:
        raise ValueError("batch collision")
    db.executemany("INSERT OR IGNORE INTO raw(batch,feed,line,payload,issues) VALUES (?,?,?,?,?)",
                   ((batch, f, i, raw, json.dumps(e)) for f, i, raw, e in rows))
    counts = tuple(db.execute(f"SELECT count(*) FROM {v} WHERE batch=?", (batch,)).fetchone()[0]
                   for v in ("accepted", "quarantine"))
    if sum(counts) != len(rows):
        raise ValueError("reconciliation")
    return counts


def ingest(db, root, batch, sequence, backfill=False, retries=2, checkpoint=lambda: None):
    """Single writer. Sequence numbers refer to complete arrival manifests."""
    initialize(db)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS cursor_log(seq INTEGER PRIMARY KEY, batch TEXT UNIQUE);
    CREATE TABLE IF NOT EXISTS audit(batch TEXT, attempt INTEGER, result TEXT,
                                     logged TEXT DEFAULT CURRENT_TIMESTAMP);
    """)
    for attempt in range(retries + 1):
        try:
            with db:
                db.execute("BEGIN IMMEDIATE")
                high = db.execute("SELECT coalesce(max(seq),0) FROM cursor_log").fetchone()[0]
                if not backfill:
                    if sequence > high + 1 or sequence < 1:
                        raise ValueError("sequence gap")
                    db.execute("INSERT OR IGNORE INTO cursor_log VALUES (?,?)", (sequence, batch))
                    if not db.execute("SELECT 1 FROM cursor_log WHERE seq=? AND batch=?",
                                      (sequence, batch)).fetchone():
                        raise ValueError("sequence collision")
                counts = _land(db, root, batch)
                checkpoint()
                db.execute("INSERT INTO audit(batch,attempt,result) VALUES (?,?,?)",
                           (batch, attempt, "backfill" if backfill else "ok"))
            return counts
        except Exception as exc:
            with db:
                db.execute("INSERT INTO audit(batch,attempt,result) VALUES (?,?,?)",
                           (batch, attempt, type(exc).__name__))
            if not isinstance(exc, OSError) or attempt == retries:
                raise

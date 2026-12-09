#!/usr/bin/env python3
"""Freeze ACSC-EXP-COLLISION-001 from the read-only LMFDB PostgreSQL mirror."""
from __future__ import annotations
import argparse, hashlib, json, os, re, shutil, socket, sys, tempfile
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

LOWER, UPPER = 1, 1000
HOST, PORT, DATABASE, USER = "devmirror.lmfdb.xyz", 5432, "lmfdb", "lmfdb"
SOURCE_URL = "postgresql://devmirror.lmfdb.xyz:5432/lmfdb"
COMPLETENESS_URL = "https://www.lmfdb.org/knowledge/show/rcs.cande.ec.q"
RELIABILITY_URL = "https://www.lmfdb.org/knowledge/show/rcs.rigor.ec.q"
EC_REPO = "JohnCremona/ecdata"
EC_COMMIT = "6fedd3ab463a70e52061ebc0b04832ad19fd2e01"
EC_FILES = {
 "allcurves/allcurves.00000-09999": ("baab5801d7f81e1d5c44f5eb5acf4f1e100bc90b","models, rank claims and torsion"),
 "alllabels/alllabels.00000-09999": ("5691023c72a6c7bcee91576a8618f91342a66063","Cremona-to-LMFDB label map"),
 "allbsd/bsd.1-1000": ("f13a9eaff525312d6406daa59d48d430f2d77b46","supplementary BSD reference, not a rank certificate"),
 "docs/file-format.txt": ("e2e7b4f02915638837ccda0f32c6f4836672dc36","upstream data-format documentation"),
 "LICENSE": ("93f9674b4bb7af55336407ad2e9a1c430c07b2ac","upstream Artistic License 2.0"),
}
FIELDS = ("lmfdb_label","lmfdb_iso","conductor","absD","jinv","ainvs","rank","analytic_rank")
SQL = """SELECT lmfdb_label, lmfdb_iso, conductor, \"absD\", jinv, ainvs, rank, analytic_rank
FROM ec_curvedata
WHERE conductor BETWEEN %s AND %s
ORDER BY conductor, lmfdb_label;"""
COUNT_SQL = "SELECT COUNT(*) FROM ec_curvedata WHERE conductor BETWEEN %s AND %s;"

class FreezeError(RuntimeError):
    pass

def exact_int(v, name):
    if isinstance(v, bool):
        raise FreezeError(f"{name}: boolean is not an integer")
    if isinstance(v, int):
        return v
    if isinstance(v, (Decimal, str)):
        try:
            d = Decimal(v)
            if d.is_finite() and d == d.to_integral_value():
                return int(d)
        except InvalidOperation:
            pass
    raise FreezeError(f"{name}: expected exact integer; floats are rejected")

def json_exact(v, name="value"):
    if v is None or isinstance(v, (str, int, bool)):
        return v
    if isinstance(v, Decimal):
        if not v.is_finite():
            raise FreezeError(f"{name}: non-finite numeric")
        return format(v, "f")
    if isinstance(v, (list, tuple)):
        return [json_exact(x, f"{name}[{i}]") for i, x in enumerate(v)]
    raise FreezeError(f"{name}: unsupported SQL value type {type(v).__name__}")

def normalize(row):
    label, iso = row.get("lmfdb_label"), row.get("lmfdb_iso")
    if not isinstance(label, str) or not label or not isinstance(iso, str) or not iso:
        raise FreezeError("missing LMFDB curve or isogeny-class label")
    n = exact_int(row.get("conductor"), f"{label}.conductor")
    disc = exact_int(row.get("absD"), f"{label}.absD")
    if not LOWER <= n <= UPPER or disc <= 0:
        raise FreezeError(f"{label}: conductor or absolute discriminant out of range")
    jpair = row.get("jinv")
    if not isinstance(jpair, (list, tuple)) or len(jpair) != 2:
        raise FreezeError(f"{label}: jinv must be an exact numerator/denominator pair")
    jn, jd = exact_int(jpair[0], f"{label}.j numerator"), exact_int(jpair[1], f"{label}.j denominator")
    if jd == 0:
        raise FreezeError(f"{label}: zero j-invariant denominator")
    av = row.get("ainvs")
    if not isinstance(av, (list, tuple)) or len(av) != 5:
        raise FreezeError(f"{label}: ainvs must have five elements")
    ainvs = [exact_int(x, f"{label}.ainvs") for x in av]
    ar, rank_claim = row.get("analytic_rank"), row.get("rank")
    ar = None if ar is None else exact_int(ar, f"{label}.analytic_rank")
    rank_claim = None if rank_claim is None else exact_int(rank_claim, f"{label}.rank")
    certified = ar in (0, 1) and rank_claim == ar
    return {
        "label": label, "isogeny_class": iso, "conductor": n,
        "abs_minimal_discriminant": disc, "j_invariant": str(Fraction(jn, jd)),
        "ainvs": ainvs, "lmfdb_rank_claim": rank_claim, "analytic_rank": ar,
        "rank": ar if certified else None,
        "rank_status": "certified" if certified else "unresolved",
        "rank_method": "LMFDB reliability statement for analytic rank 0/1 with displayed-rank agreement" if certified else "Unresolved pending individual descent evidence: analytic rank is not 0/1 or fields disagree",
        "rank_evidence": f"{RELIABILITY_URL}; https://www.lmfdb.org/EllipticCurve/Q/{label}" if certified else None,
    }

def sha256(b):
    return hashlib.sha256(b).hexdigest()

def git_blob_sha1(b):
    return hashlib.sha1(f"blob {len(b)}\0".encode() + b).hexdigest()

def write_json(path, obj):
    b = (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode()
    path.write_bytes(b)
    return b

def check_connectivity():
    host, port = os.getenv("PGHOST", HOST), int(os.getenv("PGPORT", PORT))
    try:
        with socket.create_connection((host, port), timeout=10):
            return {"status": "TCP_REACHABLE", "host": host, "port": port}
    except OSError as e:
        raise FreezeError(f"cannot reach PostgreSQL mirror at {host}:{port}: {e}") from e

def extract_sql():
    password = os.getenv("PGPASSWORD") or os.getenv("LMFDB_PGPASSWORD")
    if not password:
        raise FreezeError("configure GitHub Actions secret LMFDB_PGPASSWORD; no password is committed")
    try:
        import psycopg2
    except ImportError as e:
        raise FreezeError("psycopg2 missing; install requirements-acsc-lmfdb.txt") from e
    host, port = os.getenv("PGHOST", HOST), int(os.getenv("PGPORT", PORT))
    db, user, ssl = os.getenv("PGDATABASE", DATABASE), os.getenv("PGUSER", USER), os.getenv("PGSSLMODE", "require")
    conn = psycopg2.connect(host=host, port=port, dbname=db, user=user, password=password,
        connect_timeout=15, sslmode=ssl, application_name="STAR-Labs-ACSC-COLLISION-001")
    try:
        conn.set_session(isolation_level="REPEATABLE READ", readonly=True, autocommit=False)
        with conn.cursor() as cur:
            cur.execute("SHOW transaction_isolation")
            isolation = cur.fetchone()[0]
            cur.execute("SHOW transaction_read_only")
            read_only = cur.fetchone()[0]
            if isolation.lower() != "repeatable read" or read_only.lower() not in ("on", "true"):
                raise FreezeError("connection is not a read-only REPEATABLE READ transaction")
            cur.execute("SELECT version()")
            db_version = cur.fetchone()[0]
            cur.execute("SELECT current_schema()")
            schema = cur.fetchone()[0]
            cur.execute("SELECT column_name FROM information_schema.columns WHERE table_schema=%s AND table_name='ec_curvedata'", (schema,))
            available = {r[0] for r in cur.fetchall()}
            missing = sorted(set(FIELDS) - available)
            if missing:
                raise FreezeError(f"ec_curvedata missing required columns: {missing}")
            cur.execute(COUNT_SQL, (LOWER, UPPER))
            expected = exact_int(cur.fetchone()[0], "COUNT(*)")
            cur.execute(SQL, (LOWER, UPPER))
            result_fields = tuple(d.name for d in cur.description)
            if result_fields != FIELDS:
                raise FreezeError(f"SQL result columns differ from contract: {result_fields}")
            rows = [
                {k: json_exact(v, k) for k, v in zip(FIELDS, result)}
                for result in cur.fetchall()
            ]
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    if expected != len(rows) or not rows:
        raise FreezeError(f"COUNT(*)/export mismatch or empty result: count={expected}, rows={len(rows)}")
    return rows, {
        "host": host, "port": port, "database": db, "user": user, "schema": schema,
        "table": "ec_curvedata", "sslmode": ssl, "database_version": db_version,
        "transaction_isolation": isolation, "transaction_read_only": read_only,
        "count_query_result": expected, "returned_row_count": len(rows),
        "retrieved_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }

def download_ecdata(dest):
    files = {}
    for rel, (expected, role) in EC_FILES.items():
        url = f"https://raw.githubusercontent.com/{EC_REPO}/{EC_COMMIT}/{rel}"
        req = Request(url, headers={"User-Agent": "STAR-Labs-ACSC-COLLISION-001/0.1"})
        with urlopen(req, timeout=60) as response:
            raw = response.read()
        actual = git_blob_sha1(raw)
        if actual != expected:
            raise FreezeError(f"pinned ecdata Git blob SHA mismatch for {rel}: {actual}")
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        files[rel] = {"url": url, "bytes": len(raw), "git_blob_sha1": actual, "sha256": sha256(raw), "role": role}
    (dest / "README.md").write_text(
        f"Selected John Cremona ecdata files pinned to commit {EC_COMMIT}. Upstream README identifies this as source data for LMFDB elliptic-curve pages. Artistic License 2.0 retained. Secondary label/model comparison only; not an independent rank-certification source.\n",
        encoding="utf-8")
    return {"repository": EC_REPO, "commit": EC_COMMIT, "commit_url": f"https://github.com/{EC_REPO}/commit/{EC_COMMIT}",
        "license": "Artistic License 2.0; upstream LICENSE retained verbatim", "files": files}

def source_url_from_connection(database):
    """Return a credential-free PostgreSQL URL for the effective connection."""

    host = str(database.get("host", "")).strip()
    port = str(database.get("port", "")).strip()
    dbname = str(database.get("database", "")).strip()
    if not host or not port.isdigit() or not dbname:
        raise FreezeError("connection metadata is missing a valid host, port, or database")
    if ":" in host and not (host.startswith("[") and host.endswith("]")):
        host = f"[{host}]"
    return f"postgresql://{host}:{port}/{quote(dbname, safe='')}"


def comparison_supports_completeness(comparison):
    """Require a full label and model match before declaring the cohort complete."""

    return (
        comparison.get("status") == "PASS_FULL_LABEL_AND_MODEL_MATCH"
        and comparison.get("missing_from_ecdata") == []
        and comparison.get("extra_in_ecdata") == []
        and comparison.get("model_or_conductor_mismatches") == []
    )


def completeness_basis(comparison):
    """Describe the actual secondary-comparison outcome without overstating it."""

    count_export = (
        "COUNT(*) and ordered row export ran in one read-only REPEATABLE READ "
        "transaction and returned equal counts"
    )
    if comparison_supports_completeness(comparison):
        comparison_result = (
            "the pinned ecdata comparison reported PASS_FULL_LABEL_AND_MODEL_MATCH "
            "with no missing/extra labels or model/conductor mismatches"
        )
    else:
        def count_or_unknown(field):
            value = comparison.get(field)
            return len(value) if isinstance(value, list) else "unknown"

        comparison_result = (
            "the pinned ecdata comparison did not establish a full match "
            f"(status={comparison.get('status', 'unknown')}; "
            f"missing labels={count_or_unknown('missing_from_ecdata')}; "
            f"extra labels={count_or_unknown('extra_in_ecdata')}; "
            "model/conductor mismatches="
            f"{count_or_unknown('model_or_conductor_mismatches')}); "
            "cohort completeness is not established"
        )
    return (
        f"{count_export}, and {comparison_result}. The ecdata comparison is a "
        "shared-source ingestion cross-check, not an independent completeness "
        "proof. Completeness remains conditional on mirror fidelity and the cited "
        "LMFDB completeness statement; mirror replication lag is not measured."
    )


def compare_ecdata(rows, directory):
    label_map = {}
    for line_no, line in enumerate((directory / "alllabels/alllabels.00000-09999").read_text().splitlines(), 1):
        if not line.strip():
            continue
        f = line.split()
        if len(f) != 6 or f[0] != f[3]:
            raise FreezeError(f"invalid alllabels line {line_no}")
        key = f"{f[0]} {f[1]} {f[2]}"
        label_map[key] = f"{f[3]}.{f[4]}{f[5]}"
    pattern = re.compile(r"^(\d+)\s+(\S+)\s+(\d+)\s+(\[[^\]]+\])\s+(\d+)\s+(\d+)$")
    external = {}
    for line_no, line in enumerate((directory / "allcurves/allcurves.00000-09999").read_text().splitlines(), 1):
        if not line.strip():
            continue
        m = pattern.fullmatch(line.strip())
        if not m:
            raise FreezeError(f"invalid allcurves line {line_no}")
        n, cls, number, vec, rank, torsion = m.groups()
        n = int(n)
        if LOWER <= n <= UPPER:
            cremona = f"{n} {cls} {number}"
            label = label_map.get(cremona)
            if not label:
                raise FreezeError(f"missing alllabels mapping for {cremona}")
            external[label] = {"conductor": n, "ainvs": [int(x) for x in vec[1:-1].split(",")],
                               "rank": int(rank), "cremona_label": cremona.replace(" ", "")}
    primary = {r["label"]: r for r in rows}
    missing, extra = sorted(set(primary)-set(external)), sorted(set(external)-set(primary))
    mismatches, rank_compared, rank_matches = [], 0, 0
    for label in sorted(set(primary) & set(external)):
        a, b = primary[label], external[label]
        if a["conductor"] != b["conductor"] or a["ainvs"] != b["ainvs"]:
            mismatches.append({"label": label, "sql_conductor": a["conductor"], "ecdata_conductor": b["conductor"],
                "sql_ainvs": a["ainvs"], "ecdata_ainvs": b["ainvs"]})
        if a["lmfdb_rank_claim"] is not None:
            rank_compared += 1
            rank_matches += int(a["lmfdb_rank_claim"] == b["rank"])
    return {"status": "PASS_FULL_LABEL_AND_MODEL_MATCH" if not missing and not extra and not mismatches else "DISCREPANCY",
        "sql_record_count": len(rows), "ecdata_record_count_in_scope": len(external),
        "labels_compared": len(set(primary)&set(external)), "missing_from_ecdata": missing, "extra_in_ecdata": extra,
        "model_or_conductor_mismatches": mismatches, "lmfdb_rank_claims_compared": rank_compared,
        "rank_claim_matches": rank_matches, "rank_claim_mismatches": rank_compared-rank_matches,
        "rank_comparison_is_not_rank_certification": True}

def freeze(outdir):
    check_connectivity()
    rows, db = extract_sql()
    labels = [r["lmfdb_label"] for r in rows]
    if len(labels) != len(set(labels)):
        raise FreezeError("duplicate LMFDB labels")
    prev = None
    for r in rows:
        key = (exact_int(r["conductor"], "conductor"), r["lmfdb_label"])
        if prev is not None and key <= prev:
            raise FreezeError("SQL results are not strictly ordered by conductor,label")
        prev = key
    normalized = [normalize(r) for r in rows]
    with tempfile.TemporaryDirectory(prefix="acsc-lmfdb-sql-") as tmp:
        stage = Path(tmp)
        source_b = b"".join((json.dumps(r,sort_keys=True,separators=(",",":"))+"\n").encode() for r in rows)
        curves_b = b"".join((json.dumps(r,sort_keys=True,separators=(",",":"))+"\n").encode() for r in normalized)
        (stage/"source_rows.jsonl").write_bytes(source_b)
        (stage/"curves.jsonl").write_bytes(curves_b)
        query_b = (SQL.strip()+"\n").encode()
        (stage/"query.sql").write_bytes(query_b)
        ecmeta = download_ecdata(stage/"ecdata")
        comparison = compare_ecdata(normalized, stage/"ecdata")
        comp_b = write_json(stage/"ecdata_comparison.json", comparison)
        write_json(stage/"ecdata/ecdata_manifest.json", ecmeta)
        manifest = {
            "dataset_name": "LMFDB ec_curvedata SQL mirror pilot, conductor 1 through 1000",
            "protocol_id": "ACSC-EXP-COLLISION-001", "source_url": source_url_from_connection(db),
            "retrieved_utc": db["retrieved_utc"], "conductor_min": LOWER, "conductor_max": UPPER,
            "cohort_complete": comparison_supports_completeness(comparison),
            "completeness_basis": completeness_basis(comparison),
            "completeness_source_url": COMPLETENESS_URL, "reliability_source_url": RELIABILITY_URL,
            "query_file": "query.sql", "query": SQL.strip(), "query_sha256": sha256(query_b),
            "query_parameters": {"conductor_min": LOWER, "conductor_max": UPPER},
            "source_export_file": "source_rows.jsonl", "source_export_record_count": len(rows), "source_export_sha256": sha256(source_b),
            "snapshot_file": "curves.jsonl", "record_count": len(normalized), "sha256": sha256(curves_b),
            "database": db, "transaction": {"isolation_level": db["transaction_isolation"], "read_only": True, "count_and_export_same_transaction": True},
            "ecdata": {"repository": EC_REPO, "commit": EC_COMMIT, "files": ecmeta["files"],
                "manifest_file": "ecdata/ecdata_manifest.json", "manifest_sha256": sha256((stage/"ecdata/ecdata_manifest.json").read_bytes()),
                "comparison_file": "ecdata_comparison.json", "comparison_sha256": sha256(comp_b), "comparison_status": comparison["status"]},
            "rank_policy": "Only analytic_rank 0 or 1 with displayed rank equal to analytic_rank is promoted under the cited LMFDB reliability statement. Other ranks remain unresolved. ecdata rank values are comparison-only.",
            "non_claims": ["The SQL mirror may lag production; its synchronization state is not measured.",
                "ecdata shares source-data provenance with LMFDB and is not an independent rank-certification source.",
                "Snapshot acquisition does not assert a collision outcome.", "All conclusions are restricted to conductor 1 through 1000."]}
        write_json(stage/"manifest.json", manifest)
        outdir.mkdir(parents=True, exist_ok=True)
        for name in ("source_rows.jsonl","curves.jsonl","query.sql","ecdata","ecdata_comparison.json","manifest.json"):
            target = outdir/name
            if target.is_dir(): shutil.rmtree(target)
            elif target.exists(): target.unlink()
            source = stage/name
            shutil.copytree(source,target) if source.is_dir() else shutil.copy2(source,target)
    return manifest

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output-dir",type=Path,default=Path("data/ACSC-COLLISION-001"))
    p.add_argument("--check-connectivity",action="store_true")
    a=p.parse_args(argv)
    try:
        if a.check_connectivity:
            result=check_connectivity()
        else:
            m=freeze(a.output_dir)
            result={"records":m["record_count"],"sha256":m["sha256"],"transaction":m["transaction"],
                    "ecdata_comparison":m["ecdata"]["comparison_status"]}
    except (FreezeError,OSError,ValueError) as e:
        print(f"LMFDB SQL freezer failed closed: {e}",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Freeze the LMFDB ec_curvedata pilot cohort 1 <= conductor <= 1000."""
from __future__ import annotations
import argparse, hashlib, json, sys, time
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urljoin, urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError

BASE = "https://www.lmfdb.org"
API = BASE + "/api/ec_curvedata/"
COMPLETENESS = "https://www.lmfdb.org/knowledge/show/rcs.cande.ec.q"
RELIABILITY = "https://www.lmfdb.org/knowledge/show/rcs.rigor.ec.q"
API_DOCS = "https://www.lmfdb.org/api/"
FIELDS = "lmfdb_label,lmfdb_iso,conductor,absD,jinv,ainvs,rank,analytic_rank"
LOWER, UPPER, PAGE_SIZE, MAX_PAGES = 1, 1000, 100, 100


class FreezeError(RuntimeError):
    pass


def exact_int(v, name, minimum=None):
    if isinstance(v, bool) or not isinstance(v, int):
        raise FreezeError(f"{name} must be an exact JSON integer")
    if minimum is not None and v < minimum:
        raise FreezeError(f"{name} must be >= {minimum}")
    return v


def normalize_curve(row):
    label, iso = row.get("lmfdb_label"), row.get("lmfdb_iso")
    if not isinstance(label, str) or not label or not isinstance(iso, str) or not iso:
        raise FreezeError("record has missing lmfdb_label/lmfdb_iso")
    conductor = exact_int(row.get("conductor"), f"{label} conductor", 1)
    abs_disc = exact_int(row.get("absD"), f"{label} absD", 1)
    jpair = row.get("jinv")
    if not isinstance(jpair, list) or len(jpair) != 2:
        raise FreezeError(f"{label}: jinv must be [numerator, denominator]")
    jnum = exact_int(jpair[0], f"{label} jinv numerator")
    jden = exact_int(jpair[1], f"{label} jinv denominator")
    if jden == 0:
        raise FreezeError(f"{label}: jinv denominator is zero")
    ainvs = row.get("ainvs")
    if not isinstance(ainvs, list) or len(ainvs) != 5:
        raise FreezeError(f"{label}: ainvs must have five integer coefficients")
    ainvs = [exact_int(v, f"{label} ainvs[{i}]") for i, v in enumerate(ainvs)]
    arank = row.get("analytic_rank")
    if arank is not None:
        arank = exact_int(arank, f"{label} analytic_rank")
    rank_claim = row.get("rank")
    if rank_claim is not None:
        rank_claim = exact_int(rank_claim, f"{label} rank")
    # LMFDB's reviewed reliability note supports analytic rank 0/1 as equal
    # to algebraic Mordell-Weil rank in this conductor range. Higher values
    # are left unresolved pending an individual descent certificate.
    if arank in (0, 1) and rank_claim == arank:
        rank, status = arank, "certified"
        method = ("LMFDB reviewed reliability statement: analytic rank 0 or 1 "
                  "equals Mordell-Weil rank under its stated hypotheses; the "
                  "displayed rank field agrees.")
        evidence = f"https://www.lmfdb.org/EllipticCurve/Q/{label} ; {RELIABILITY}"
    else:
        rank, status, evidence = None, "unresolved", None
        method = ("Displayed LMFDB rank is not promoted to an algebraic-rank "
                  "certificate: analytic rank is not 0 or 1, or the fields "
                  "disagree. Individual descent evidence is required.")
    return {
        "label": label, "isogeny_class": iso, "conductor": conductor,
        "abs_minimal_discriminant": abs_disc,
        "j_invariant": str(Fraction(jnum, jden)), "ainvs": ainvs,
        "lmfdb_rank_claim": rank_claim, "analytic_rank": arank,
        "rank": rank, "rank_status": status, "rank_method": method,
        "rank_evidence": evidence,
    }


def first_url():
    query = urlencode({
        "_format": "json", "_fields": FIELDS,
        "_sort": "conductor,lmfdb_label", "_offset": "0",
    })
    return API + "?" + query


def get_page(url):
    req = Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; STAR-Labs-ACSC-audit/0.1; reproducible research)",
        "Accept": "application/json",
    })
    last_error = None
    for attempt in range(6):
        if attempt:
            time.sleep(min(2 ** attempt, 30))
        else:
            time.sleep(1.0)
        try:
            with urlopen(req, timeout=90) as response:
                status = response.status
                raw = response.read()
                if status != 200:
                    raise RuntimeError(f"HTTP {status}")
            if not raw:
                raise RuntimeError("empty response body")
            try:
                parsed = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                preview = raw[:180].decode("utf-8", errors="replace").replace("\\n", " ")
                raise RuntimeError(f"non-JSON response ({preview!r})") from exc
            if not isinstance(parsed, dict) or parsed.get("table") != "ec_curvedata":
                raise RuntimeError("response is JSON but not an ec_curvedata page")
            return raw
        except HTTPError as exc:
            last_error = f"HTTP {exc.code}"
            if exc.code not in (408, 425, 429, 500, 502, 503, 504):
                break
        except Exception as exc:
            last_error = str(exc)
    raise FreezeError(f"LMFDB page failed after bounded retries: {last_error}; URL={url}")


def get_offset(url):
    try:
        return int(parse_qs(urlparse(url).query).get("_offset", ["0"])[0])
    except (ValueError, TypeError) as exc:
        raise FreezeError("invalid _offset in LMFDB pagination URL") from exc


def freeze(outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    rawdir = outdir / "raw_pages"
    rawdir.mkdir(parents=True, exist_ok=True)
    url, pages, cohort = first_url(), [], []
    source_timestamps, previous_conductor, witness = [], 0, None

    for page_no in range(MAX_PAGES):
        if url is None:
            break
        offset = get_offset(url)
        if offset != sum(p["record_count"] for p in pages):
            raise FreezeError("pagination offsets are not contiguous")
        raw = get_page(url)
        try:
            page = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise FreezeError(f"invalid LMFDB JSON page {page_no}: {exc}") from exc
        if not isinstance(page, dict) or page.get("table") != "ec_curvedata":
            raise FreezeError(f"page {page_no} has incorrect table metadata")
        rows = page.get("data")
        if not isinstance(rows, list) or not rows or len(rows) > PAGE_SIZE:
            raise FreezeError(f"page {page_no} has invalid data length")
        if page.get("start") is not None and page["start"] != offset:
            raise FreezeError("pagination source start does not match requested offset")
        timestamp = page.get("timestamp")
        if not isinstance(timestamp, str) or not timestamp:
            raise FreezeError("LMFDB page lacks a source timestamp")
        source_timestamps.append(timestamp)

        first_c, last_c, page_witness = None, None, None
        for row in rows:
            if not isinstance(row, dict):
                raise FreezeError("LMFDB returned a non-object record")
            label = row.get("lmfdb_label")
            conductor = exact_int(row.get("conductor"), f"{label} conductor", 1)
            if conductor < previous_conductor:
                raise FreezeError("LMFDB rows are not sorted by ascending conductor")
            previous_conductor = conductor
            first_c = conductor if first_c is None else first_c
            last_c = conductor
            if conductor <= UPPER:
                if witness is not None:
                    raise FreezeError("conductor <=1000 appeared after cutoff witness")
                cohort.append(normalize_curve(row))
            elif witness is None:
                witness = {
                    "label": label, "conductor": conductor,
                    "page": f"raw_pages/page_{page_no:04d}.json",
                    "source_timestamp": timestamp,
                }
                page_witness = witness

        page_path = f"raw_pages/page_{page_no:04d}.json"
        (outdir / page_path).write_bytes(raw)
        pages.append({
            "path": page_path, "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw), "start": offset, "record_count": len(rows),
            "source_timestamp": timestamp, "first_conductor": first_c,
            "last_conductor": last_c, "cutoff_witness": page_witness,
        })
        nxt = page.get("next")
        url = urljoin(BASE, nxt) if isinstance(nxt, str) and nxt else None
        if witness is not None:
            break
        if url is None:
            raise FreezeError("pagination ended before a conductor >1000 was observed")
    else:
        raise FreezeError("API page cap reached without a conductor >1000 witness")

    if witness is None or not cohort:
        raise FreezeError("cohort completeness or nonempty pilot cannot be established")
    labels = [r["label"] for r in cohort]
    if len(labels) != len(set(labels)):
        raise FreezeError("duplicate rational-isomorphism label")
    if any(not LOWER <= r["conductor"] <= UPPER for r in cohort):
        raise FreezeError("record outside fixed conductor interval")

    snapshot = b"".join(
        (json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        for r in cohort
    )
    (outdir / "curves.jsonl").write_bytes(snapshot)
    manifest = {
        "dataset_name": "LMFDB ec_curvedata pilot: conductor 1 through 1000",
        "protocol_id": "ACSC-EXP-COLLISION-001",
        "api_collection": "ec_curvedata", "api_fields": FIELDS.split(","),
        "api_sort": ["conductor", "lmfdb_label"], "api_page_size_limit": PAGE_SIZE,
        "source_url": first_url(), "source_timestamps": list(dict.fromkeys(source_timestamps)),
        "retrieved_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "conductor_min": LOWER, "conductor_max": UPPER, "cohort_complete": True,
        "completeness_basis": (
            "LMFDB reviewed completeness statement covers rational elliptic curves "
            "with conductor <500000. The API query was sorted by ascending conductor; "
            "page offsets were contiguous; each page's own source timestamp is recorded "
            "because the API does not provide a transaction-wide multi-page snapshot token; "
            "and the first conductor >1000 was observed. The full boundary page is preserved. "
            "The resulting archive is a reproducible sequential harvest, not an assertion "
            "that the live API offered an atomic snapshot. This finite-cohort completeness "
            "claim is conditional on the cited LMFDB completeness statement and API semantics."
        ),
        "completeness_source_url": COMPLETENESS,
        "reliability_source_url": RELIABILITY, "api_documentation_url": API_DOCS,
        "snapshot_file": "curves.jsonl", "record_count": len(cohort),
        "sha256": hashlib.sha256(snapshot).hexdigest(), "raw_pages": pages,
        "raw_page_record_count": sum(p["record_count"] for p in pages),
        "cutoff_witness": witness,
        "rank_policy": (
            "Only analytic_rank 0 or 1 with displayed rank equal to analytic_rank "
            "is certified by the cited LMFDB reliability statement. Other ranks "
            "remain null/unresolved pending individual descent evidence."
        ),
        "non_claims": [
            "Unresolved algebraic ranks are not certified.",
            "Snapshot freeze does not assert an experiment result.",
            "All conclusions are restricted to conductor 1 through 1000.",
        ],
    }
    (outdir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("data/ACSC-COLLISION-001"))
    args = parser.parse_args(argv)
    try:
        m = freeze(args.output_dir)
    except FreezeError as exc:
        print(f"LMFDB snapshot freeze failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "records": m["record_count"], "sha256": m["sha256"],
        "raw_pages": len(m["raw_pages"]), "cutoff_witness": m["cutoff_witness"],
        "cohort_complete": m["cohort_complete"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

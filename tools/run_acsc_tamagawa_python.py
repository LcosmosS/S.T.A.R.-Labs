#!/usr/bin/env python3
"""Run the independent Python Tate engine over the frozen PR #14 input matrix."""
from __future__ import annotations
import argparse
import csv
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from tools.acsc_tamagawa_python import ENGINE_VERSION, TateAlgorithmError, tate_local


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0]) if rows else ["model_index", "label", "representative_id", "p", "status"]
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("independent-inputs.csv"))
    parser.add_argument("--output-csv", type=Path, default=Path("python-local-results.csv"))
    parser.add_argument("--summary", type=Path, default=Path("python-local-summary.json"))
    args = parser.parse_args()

    with args.input.open(newline="", encoding="utf-8") as stream:
        inputs = list(csv.DictReader(stream))
    if len(inputs) != 1560:
        raise SystemExit(f"expected 1560 frozen rows; found {len(inputs)}")

    outputs: list[dict] = []
    failures = []
    by_model: dict[str, list[dict]] = defaultdict(list)
    by_class_prime: dict[tuple[str, str], list[dict]] = defaultdict(list)

    for source in inputs:
        key = (source["model_index"], source["p"])
        try:
            ainvs = [Fraction(source[f"a{i}"]) for i in (1, 2, 3, 4, 6)]
            local = tate_local(ainvs, int(source["p"]))
            result = local.invariant_payload()
            checks = {
                "conductor_exponent": int(source["expected_conductor_exponent"]),
                "minimal_discriminant_valuation": int(source["expected_minimal_discriminant_valuation"]),
            }
            mismatches = {field: {"actual": result[field], "expected": expected}
                          for field, expected in checks.items() if result[field] != expected}
            status = "OK" if not mismatches else "MISMATCH"
            output = {
                "model_index": source["model_index"],
                "label": source["label"],
                "representative_id": source["representative_id"],
                "p": str(result["prime"]),
                "status": status,
                "kodaira_symbol": result["kodaira_symbol"],
                "reduction_class": result["reduction_class"],
                "conductor_exponent": str(result["conductor_exponent"]),
                "minimal_discriminant_valuation": str(result["minimal_discriminant_valuation"]),
                "tamagawa_number": str(result["tamagawa_number"]),
                "expected_conductor_exponent": str(checks["conductor_exponent"]),
                "expected_minimal_discriminant_valuation": str(checks["minimal_discriminant_valuation"]),
                "minimal_model_ainvs": "|".join(local.minimal_model_ainvs),
                "ogg_identity_holds": str(local.ogg_identity_holds).lower(),
                "error": json.dumps(mismatches, sort_keys=True) if mismatches else "",
            }
            outputs.append(output)
            by_model[source["model_index"]].append(output)
            by_class_prime[(source["label"], source["p"])].append(output)
            if status != "OK":
                failures.append({"key": key, "error": mismatches})
        except Exception as exc:  # Every row remains explicit; no backend substitution.
            output = {
                "model_index": source["model_index"],
                "label": source["label"],
                "representative_id": source["representative_id"],
                "p": source["p"],
                "status": "ERROR",
                "kodaira_symbol": "",
                "reduction_class": "",
                "conductor_exponent": "",
                "minimal_discriminant_valuation": "",
                "tamagawa_number": "",
                "expected_conductor_exponent": source["expected_conductor_exponent"],
                "expected_minimal_discriminant_valuation": source["expected_minimal_discriminant_valuation"],
                "minimal_model_ainvs": "",
                "ogg_identity_holds": "false",
                "error": f"{type(exc).__name__}: {exc}",
            }
            outputs.append(output)
            by_model[source["model_index"]].append(output)
            failures.append({"key": key, "error": output["error"]})

    # The frozen reference exponents and discriminant valuations are checked rowwise above.
    # The class/prime grouping separately enforces three-representative invariance.
    invariance_failures = []
    for key, group in by_class_prime.items():
        if len(group) != 3:
            invariance_failures.append({"class_prime": key, "representatives": len(group)})
            continue
        signatures = {
            (r["kodaira_symbol"], r["reduction_class"], r["conductor_exponent"],
             r["minimal_discriminant_valuation"], r["tamagawa_number"])
            for r in group if r["status"] == "OK"
        }
        if len(signatures) != 1 or any(r["status"] != "OK" for r in group):
            invariance_failures.append({"class_prime": key, "signatures": sorted(map(str, signatures))})

    write_csv(args.output_csv, outputs)
    summary = {
        "protocol_id": "ACSC-TAMAGAWA-001",
        "engine": "standalone_python_tate",
        "engine_version": ENGINE_VERSION,
        "input_rows": len(inputs),
        "output_rows": len(outputs),
        "ok_rows": sum(r["status"] == "OK" for r in outputs),
        "error_or_mismatch_rows": len(failures),
        "class_prime_groups": len(by_class_prime),
        "invariance_failures": invariance_failures,
        "failures": failures,
        "non_claims": [
            "This is a separate implementation, not a proof of the Tate algorithm.",
            "Ogg's identity is a structural consistency check, not an independent derivation of the conductor exponent.",
            "No ACSC signature update is authorized.",
        ],
    }
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    args.summary.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("input_rows", "ok_rows", "error_or_mismatch_rows",
                                               "class_prime_groups", "invariance_failures")}, sort_keys=True))
    return 0 if summary["error_or_mismatch_rows"] == 0 and not invariance_failures else 1


if __name__ == "__main__":
    raise SystemExit(main())

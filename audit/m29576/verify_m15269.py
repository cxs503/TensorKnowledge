#!/usr/bin/env python3
"""Board-audit independent re-verification of TensorKnowledge m15269 (KBM-CLEAN-W1).

Independence rules applied here:
  * The ledger->summary closure is recomputed with THIS file's own aggregation code
    (no import of ke.clean.summarize), so a bug in the subject's summariser cannot
    hide behind itself.
  * Every ledger row is anchored to the source corpus (DB rows / files on disk):
    sha256 and byte counts are re-derived from the source, not from the ledger.
  * The subject's engine (ke.clean) is re-executed on the *pinned* corpus to test
    reproducibility of the shipped ledger digest.
  * verify() is attacked with fault injection (negative controls), and each injected
    fault is classified as caught / not-caught by the subject's own verifier.

Outputs (machine-readable):  runs/m29576-audit/audit_result.json
Run:  python3 audit/m29576/verify_m15269.py
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "audit" / "m29576"
REFS = HERE / "refs" / "runs" / "cleaning-w1"
OUT = ROOT / "runs" / "m29576-audit"
TMP = Path("/tmp/m29576-audit")
REPO = "TensorKnowledge"
SCOPE = "m15269 KBM-CLEAN-W1"
MISSION = 29576
BY = "board-audit"

PG_USER = os.environ.get("TP_PG_USER", "foundation")
PG_DB = os.environ.get("TP_PG_DB", "tensorplatform")
PG_HOST = os.environ.get("TP_PG_HOST", "127.0.0.1")

R: dict = {"repo": REPO, "scope": SCOPE, "mission_id": MISSION, "verdict_by": BY,
           "checks": {}, "findings": []}
RESULTS: list[str] = []


def say(msg: str) -> None:
    RESULTS.append(msg)
    print(msg, flush=True)


def pg(sql: str) -> str:
    env = dict(os.environ)
    p = subprocess.run(["psql", "-h", PG_HOST, "-U", PG_USER, "-d", PG_DB, "-tA", "-c", sql],
                       capture_output=True, text=True, env=env)
    if p.returncode != 0:
        raise RuntimeError(p.stderr[:400])
    return p.stdout


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


# ---------------------------------------------------------------------------
# 1. Independent re-aggregation of the shipped ledgers (no subject code used)
# ---------------------------------------------------------------------------
def independent_aggregate(rows: list[dict]) -> dict:
    dec = Counter(r["decision"] for r in rows)
    reasons = Counter(r["reason"] for r in rows if r.get("reason"))
    repairs = Counter(rc for r in rows for rc in r.get("repairs", []))
    bytes_in = sum(r["bytes"] for r in rows)
    bytes_out = sum(r["bytes_out"] for r in rows if r["decision"] != "excluded")
    bytes_excluded = sum(r["bytes"] for r in rows if r["decision"] == "excluded")
    delta = sum(r["bytes"] - r["bytes_out"] for r in rows if r["decision"] == "repaired")
    digest = sha256_bytes(("\n".join(json.dumps(r, sort_keys=True, ensure_ascii=False)
                                     for r in rows)).encode("utf-8"))
    # 快照账：文档化公式 sha256( 逐行 "key:sha256"，按 key 排序，每行以 \n 结尾 )
    h = hashlib.sha256()
    for r in sorted(rows, key=lambda x: x["key"]):
        h.update(f'{r["key"]}:{r["sha256"]}\n'.encode("utf-8"))
    snap = h.hexdigest()
    return {
        "items_scanned": len(rows),
        "decision_counts": {d: dec.get(d, 0) for d in ("kept", "repaired", "excluded")},
        "excluded_total": dec.get("excluded", 0),
        "exclusion_reasons": dict(sorted(reasons.items())),
        "repair_actions": dict(sorted(repairs.items())),
        "bytes_in": bytes_in,
        "bytes_out": bytes_out,
        "bytes_excluded": bytes_excluded,
        "bytes_repair_delta": delta,
        "ledger_sha256": digest,
        "snapshot_digest": snap,
        "_byte_identity_ok": bytes_in == bytes_out + bytes_excluded + delta,
        "_reason_sum_ok": sum(reasons.values()) == dec.get("excluded", 0),
        "_dec_sum_ok": sum(dec.values()) == len(rows),
    }


def check_ledger(scope: str, led: Path, sumf: Path) -> dict:
    rows = load_jsonl(led)
    claimed = json.loads(sumf.read_text(encoding="utf-8"))
    mine = independent_aggregate(rows)
    diffs = {}
    for k, v in mine.items():
        if k.startswith("_"):
            continue
        if claimed.get(k) != v:
            diffs[k] = {"claimed": claimed.get(k), "recomputed": v}
    out = {
        "n_rows": len(rows),
        "unique_keys": len({r["key"] for r in rows}),
        "summary_fields_compared": len([k for k in mine if not k.startswith("_")]),
        "summary_mismatches": diffs,
        "closure_ok": not diffs,
        "byte_identity_ok": mine["_byte_identity_ok"],
        "reason_sum_ok": mine["_reason_sum_ok"],
        "decision_sum_ok": mine["_dec_sum_ok"],
        "ledger_sha256_recomputed": mine["ledger_sha256"],
        "ledger_sha256_claimed": claimed.get("ledger_sha256"),
        "decision_counts": mine["decision_counts"],
        "exclusion_reasons": mine["exclusion_reasons"],
    }
    say(f"[{scope}] rows={len(rows)} unique={out['unique_keys']} summary_closure_ok={out['closure_ok']} "
        f"byte_identity={out['byte_identity_ok']} reason_sum={out['reason_sum_ok']} "
        f"decisions={out['decision_counts']} reasons={out['exclusion_reasons']}")
    return out


# ---------------------------------------------------------------------------
# 2. Source anchoring: DB rows and on-disk files must reproduce the ledger
# ---------------------------------------------------------------------------
def fetch_reports(ids: list[int] | None = None, max_id: int | None = None) -> dict[int, dict]:
    if ids is not None:
        cond = f"id IN ({','.join(str(i) for i in ids)})"
    else:
        cond = f"id <= {max_id}"
    sql = ("COPY (SELECT id, coalesce(title,''), coalesce(scenario_key,''), coalesce(markdown,'') "
           f"FROM tensor_reports WHERE status='published' AND {cond} ORDER BY id) "
           "TO STDOUT WITH (FORMAT csv)")
    env = dict(os.environ)
    p = subprocess.run(["psql", "-h", PG_HOST, "-U", PG_USER, "-d", PG_DB, "-tA", "-c", sql],
                       capture_output=True, text=True, env=env)
    if p.returncode != 0:
        raise RuntimeError(p.stderr[:400])
    csv.field_size_limit(sys.maxsize)
    out: dict[int, dict] = {}
    for row in csv.reader(io.StringIO(p.stdout)):
        if len(row) < 4:
            continue
        out[int(row[0])] = {"title": row[1], "scenario_key": row[2], "markdown": row[3]}
    return out


def anchor_reports(led: Path) -> dict:
    rows = load_jsonl(led)
    ids = [int(r["key"].split(":")[1]) for r in rows]
    max_id = max(ids)
    src = fetch_reports(max_id=max_id)
    src_ids = set(src)
    led_ids = set(ids)
    missing_in_db = sorted(led_ids - src_ids)
    extra_in_db = sorted(src_ids - led_ids)
    content_mismatch = []
    bytes_mismatch = []
    for r in rows:
        rid = int(r["key"].split(":")[1])
        s = src.get(rid)
        if s is None:
            continue
        raw = s["markdown"].encode("utf-8")
        if sha256_bytes(raw) != r["sha256"]:
            content_mismatch.append(rid)
        if len(raw) != r["bytes"]:
            bytes_mismatch.append(rid)
    # exact corpus identity: the smallest id-prefix whose published set equals the ledger set
    cutoff_ok = False
    cutoff_id = None
    if not extra_in_db and not missing_in_db:
        cutoff_ok, cutoff_id = True, max_id
    res = {
        "ledger_ids": len(led_ids),
        "published_ids_le_max": len(src_ids),
        "ids_in_ledger_missing_in_db": missing_in_db[:10],
        "n_missing_in_db": len(missing_in_db),
        "published_not_in_ledger": extra_in_db[:10],
        "n_published_not_in_ledger": len(extra_in_db),
        "corpus_identity_exact": cutoff_ok,
        "corpus_cutoff_id": cutoff_id,
        "content_sha256_mismatch": content_mismatch[:10],
        "n_content_sha256_mismatch": len(content_mismatch),
        "n_bytes_mismatch": len(bytes_mismatch),
        "n_rows_anchored_to_db": len(led_ids) - len(missing_in_db) - len(content_mismatch),
    }
    say(f"[reports-anchor] ledger_ids={res['ledger_ids']} published(id<=max)={res['published_ids_le_max']} "
        f"missing_in_db={res['n_missing_in_db']} not_in_ledger={res['n_published_not_in_ledger']} "
        f"sha_mismatch={res['n_content_sha256_mismatch']} anchored={res['n_rows_anchored_to_db']}")
    return res


def anchor_files(led: Path) -> dict:
    rows = load_jsonl(led)
    ok = miss = changed = 0
    bad = []
    for r in rows:
        p = ROOT / r["key"]
        if not p.exists():
            miss += 1
            continue
        raw = p.read_bytes()
        if sha256_bytes(raw) == r["sha256"] and len(raw) == r["bytes"]:
            ok += 1
        else:
            changed += 1
            bad.append(r["key"])
    res = {"rows": len(rows), "still_identical": ok, "missing_now": miss, "changed_now": changed,
           "examples_changed": bad[:5]}
    say(f"[files-anchor] rows={len(rows)} still_identical={ok} missing_now={miss} changed_now={changed}")
    return res


# ---------------------------------------------------------------------------
# 3. Reproducibility: re-run the subject engine on the pinned corpus
# ---------------------------------------------------------------------------
def rerun_reports(led: Path) -> dict:
    sys.path.insert(0, str(ROOT))
    from ke import clean  # subject code, used on purpose (reproducibility test)

    rows = load_jsonl(led)
    ids = sorted(int(r["key"].split(":")[1]) for r in rows)
    src = fetch_reports(ids=ids)
    items = []
    for rid in ids:
        s = src[rid]
        items.append({"key": f"report:{rid}", "kind": "report",
                      "bytes": s["markdown"].encode("utf-8"), "text": s["markdown"],
                      "title": s["title"], "scenario_key": s["scenario_key"]})
    canon = clean._canonical_map(items)
    texts = [it["text"] for it in items]
    boiler = clean._boilerplate_lines(texts, len(texts))
    new_rows = [clean.classify_item(it, canon, boiler) for it in sorted(items, key=lambda x: x["key"])]
    orig = {r["key"]: r for r in rows}
    diff = 0
    diffs = []
    for nr in new_rows:
        o = orig.get(nr["key"])
        if o is None:
            diffs.append({"key": nr["key"], "why": "missing_in_original"})
            diff += 1
            continue
        for f in ("decision", "reason", "sha256", "bytes", "bytes_out", "sha256_out"):
            if o.get(f) != nr.get(f):
                diff += 1
                if len(diffs) < 8:
                    diffs.append({"key": nr["key"], "field": f, "orig": o.get(f), "new": nr.get(f)})
                break
    mine = independent_aggregate(new_rows)
    orig_sha = json.loads((REFS / "reports" / "summary.json").read_text(encoding="utf-8"))["ledger_sha256"]
    res = {"rows_rerun": len(new_rows), "rows_differing": diff, "examples": diffs,
           "ledger_sha256_rerun": mine["ledger_sha256"], "ledger_sha256_shipped": orig_sha,
           "digest_reproduced": mine["ledger_sha256"] == orig_sha,
           "boilerplate_lines_rerun": len(boiler),
           "boilerplate_lines_shipped": json.loads(
               (REFS / "reports" / "summary.json").read_text(encoding="utf-8")).get("boilerplate_lines")}
    say(f"[reports-rerun] rows={len(new_rows)} differing={diff} digest_reproduced={res['digest_reproduced']} "
        f"({mine['ledger_sha256'][:16]} vs {orig_sha[:16]})")
    return res


def rerun_files() -> dict:
    sys.path.insert(0, str(ROOT))
    from ke import clean

    TMP.mkdir(parents=True, exist_ok=True)
    digests = []
    for i in (1, 2):
        out = TMP / f"files-run{i}"
        if out.exists():
            shutil.rmtree(out)
        clean.run_files(ROOT / "knowledge", out)
        summ = json.loads((out / "summary.json").read_text(encoding="utf-8"))
        digests.append(summ["ledger_sha256"])
    det = digests[0] == digests[1]
    rc = clean.verify(TMP / "files-run1", "files", ROOT / "knowledge")
    # overlap with the shipped (m15269) knowledge ledger
    shipped = {r["key"]: r for r in load_jsonl(REFS / "knowledge" / "ledger.jsonl")}
    cur = {r["key"]: r for r in load_jsonl(TMP / "files-run1" / "ledger.jsonl")}
    common = sorted(set(shipped) & set(cur))
    same_dec = sum(1 for k in common if shipped[k]["decision"] == cur[k]["decision"])
    same_sha = sum(1 for k in common if shipped[k]["sha256"] == cur[k]["sha256"])
    res = {"digest_run1": digests[0], "digest_run2": digests[1], "deterministic": det,
           "verify_rc": rc, "items_now": len(cur), "items_shipped": len(shipped),
           "overlap": len(common), "same_decision": same_dec, "same_content_sha256": same_sha,
           "new_items_since_snapshot": len(set(cur) - set(shipped)),
           "dropped_since_snapshot": len(set(shipped) - set(cur))}
    say(f"[files-rerun] items_now={res['items_now']} shipped={res['items_shipped']} deterministic={det} "
        f"verify_rc={rc} overlap={len(common)} same_decision={same_dec} same_sha={same_sha}")
    return res


# ---------------------------------------------------------------------------
# 4. Fault injection against the subject's own verifier (negative controls)
# ---------------------------------------------------------------------------
def run_verify(out: Path, scope: str, root: Path | None = None, pg_expected: int | None = None) -> int:
    cmd = [sys.executable, "-m", "ke.clean", "verify", "--scope", scope, "--out", str(out)]
    if root:
        cmd += ["--root", str(root)]
    if pg_expected is not None:
        cmd += ["--pg-expected", str(pg_expected)]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT)
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=str(ROOT), env=env)
    return p.returncode


def fault_injection() -> dict:
    sys.path.insert(0, str(ROOT))
    from ke import clean

    base = TMP / "fault"
    if base.exists():
        shutil.rmtree(base)
    out = base / "files"
    clean.run_files(ROOT / "knowledge", out)
    res: dict = {}

    # T0 baseline
    res["T0_baseline_verify_rc"] = run_verify(out, "files", ROOT / "knowledge")

    # T1 tamper summary only
    t1 = base / "t1"
    shutil.copytree(out, t1)
    s = json.loads((t1 / "summary.json").read_text(encoding="utf-8"))
    s["bytes_out"] = s["bytes_out"] + 1
    (t1 / "summary.json").write_text(json.dumps(s, indent=2), encoding="utf-8")
    res["T1_tampered_summary_rc"] = run_verify(t1, "files", ROOT / "knowledge")

    # T2 tamper one ledger row (decision flip), summary untouched
    t2 = base / "t2"
    shutil.copytree(out, t2)
    rows = load_jsonl(t2 / "ledger.jsonl")
    victim = next(r for r in rows if r["decision"] == "kept")
    victim["decision"] = "excluded"
    (t2 / "ledger.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    res["T2_tampered_ledger_row_rc"] = run_verify(t2, "files", ROOT / "knowledge")
    res["T2_victim_key"] = victim["key"]

    # T3 consistent forgery: change a row's bytes/sha256 AND resummarize -> self-consistent
    t3 = base / "t3"
    shutil.copytree(out, t3)
    rows = load_jsonl(t3 / "ledger.jsonl")
    victim3 = next(r for r in rows if r["decision"] == "kept")
    orig_sha = victim3["sha256"]
    victim3["bytes"] = victim3["bytes"] - 7
    victim3["sha256"] = sha256_bytes(b"forged")
    (t3 / "ledger.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    clean.main(["resummarize", "--scope", "files", "--out", str(t3)])
    res["T3_selfconsistent_forgery_verify_rc"] = run_verify(t3, "files", ROOT / "knowledge")
    res["T3_victim_key"] = victim3["key"]
    # external detection: does the source file still match the ledger row?
    src = ROOT / victim3["key"]
    res["T3_external_anchor_detects"] = (not src.exists()) or sha256_bytes(src.read_bytes()) != orig_sha

    # T3b fully self-consistent forgery: bytes AND bytes_out AND digests all adjusted,
    #      summary regenerated -> the subject verifier has no source anchor and stays green.
    t3b = base / "t3b"
    shutil.copytree(out, t3b)
    rows = load_jsonl(t3b / "ledger.jsonl")
    victim3b = next(r for r in rows if r["decision"] == "kept")
    orig_sha3b = victim3b["sha256"]
    victim3b["bytes"] = victim3b["bytes"] - 7
    victim3b["bytes_out"] = victim3b["bytes_out"] - 7
    victim3b["sha256"] = sha256_bytes(b"forged")
    victim3b["sha256_out"] = sha256_bytes(b"forged-out")
    (t3b / "ledger.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    clean.main(["resummarize", "--scope", "files", "--out", str(t3b)])
    res["T3b_selfconsistent_forgery_verify_rc"] = run_verify(t3b, "files", ROOT / "knowledge")
    res["T3b_victim_key"] = victim3b["key"]
    src3b = ROOT / victim3b["key"]
    res["T3b_external_anchor_detects"] = (not src3b.exists()) or sha256_bytes(src3b.read_bytes()) != orig_sha3b

    # T4 drop one row (coverage hole) -- files scope with --root, and reports scope w/o --pg-expected
    t4 = base / "t4"
    shutil.copytree(out, t4)
    rows = load_jsonl(t4 / "ledger.jsonl")
    dropped = rows.pop()
    (t4 / "ledger.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    clean.main(["resummarize", "--scope", "files", "--out", str(t4)])
    res["T4_dropped_row_verify_rc_files_with_root"] = run_verify(t4, "files", ROOT / "knowledge")
    res["T4_dropped_row_verify_rc_files_without_root"] = run_verify(t4, "files", None)
    # reports scope: coverage only checked when --pg-expected is supplied
    t4r = base / "t4r"
    shutil.copytree(out, t4r)
    rows = load_jsonl(t4r / "ledger.jsonl")
    rows.pop()
    (t4r / "ledger.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    clean.main(["resummarize", "--scope", "files", "--out", str(t4r)])
    res["T4_dropped_row_verify_rc_reports_no_pgexpected"] = run_verify(t4r, "reports")
    res["T4_dropped_row_verify_rc_reports_with_pgexpected"] = run_verify(
        t4r, "reports", None, pg_expected=len(rows) + 1)
    res["T4_dropped_key"] = dropped["key"]

    say(f"[faults] T0={res['T0_baseline_verify_rc']} T1(tamper summary)={res['T1_tampered_summary_rc']} "
        f"T2(tamper row)={res['T2_tampered_ledger_row_rc']} "
        f"T3(self-consistent forgery)={res['T3_selfconsistent_forgery_verify_rc']} "
        f"T3b(fully self-consistent forgery)={res['T3b_selfconsistent_forgery_verify_rc']} "
        f"T4(files+root)={res['T4_dropped_row_verify_rc_files_with_root']} "
        f"T4(reports no pg)={res['T4_dropped_row_verify_rc_reports_no_pgexpected']} "
        f"T4(reports+pg)={res['T4_dropped_row_verify_rc_reports_with_pgexpected']}")
    return res


# ---------------------------------------------------------------------------
# 5. Independent precision re-measurement of the exclusion rule
# ---------------------------------------------------------------------------
# Deliberately a DIFFERENT detector family from ke/clean.py's regexes:
# numeric density, section structure, code fences, dimensioned quantities written
# as "<number> <unit>" (engine uses unit->number order only).
ALT_UNIT = re.compile(r"\d+(?:\.\d+)?\s*(?:mm|cm|m|km|kg|g|s|ms|min|h|N|kN|MN|Pa|kPa|MPa|GPa|"
                      r"m/s|km/s|m/s²|rad|rpm|Hz|kW|W|°C|K|V|A|mAh)\b")
ALT_MATH = re.compile(r"[∑∫∏≈≠≤≥∇∂√∞±×÷]|\b(?:sin|cos|log|exp)\s*\(|\^\s*[-+]?\d")
ALT_TABLE = re.compile(r"^\s*\|.*\|\s*$", re.M)
ALT_CODE = re.compile(r"```")
ALT_NUM = re.compile(r"\d")


def precision_probe(led: Path, n_per_stratum: int = 40) -> dict:
    rows = load_jsonl(led)
    strata: dict[str, list[dict]] = {}
    for r in rows:
        strata.setdefault(r.get("reason") or r["decision"], []).append(r)
    sample: list[dict] = []
    for tag, items in sorted(strata.items()):
        items = sorted(items, key=lambda x: x["key"])
        step = max(1, len(items) // n_per_stratum)
        sample += items[::step][:n_per_stratum]
    ids = [int(r["key"].split(":")[1]) for r in sample]
    src = fetch_reports(ids=ids)
    out = []
    for r in sample:
        rid = int(r["key"].split(":")[1])
        md = src[rid]["markdown"] if rid in src else ""
        n = max(1, len(md))
        alt = {
            "alt_unit_hits": len(ALT_UNIT.findall(md)),
            "alt_math_hits": len(ALT_MATH.findall(md)),
            "alt_table_rows": len(ALT_TABLE.findall(md)),
            "alt_code_fences": len(ALT_CODE.findall(md)),
            "digit_frac": round(sum(1 for c in md if c.isdigit()) / n, 4),
        }
        out.append({"key": r["key"], "decision": r["decision"], "reason": r.get("reason"),
                    "title": src[rid]["title"][:90] if rid in src else "",
                    "alt": alt,
                    "intro": re.sub(r"\s+", " ", md)[:200]})
    res: dict = {"n_sampled": len(out), "per_stratum_target": n_per_stratum, "by_stratum": {}}
    for tag in sorted(strata):
        sub = [o for o in out if (o["reason"] or o["decision"]) == tag]
        if not sub:
            continue
        flagged = [o for o in sub
                   if o["alt"]["alt_unit_hits"] or o["alt"]["alt_math_hits"]
                   or o["alt"]["alt_table_rows"] >= 2 or o["alt"]["digit_frac"] > 0.05]
        res["by_stratum"][tag] = {
            "sampled": len(sub),
            "alt_flagged": len(flagged),
            "alt_flag_rate": round(len(flagged) / len(sub), 4),
            "examples": [{"key": o["key"], "alt": o["alt"], "intro": o["intro"][:120]} for o in flagged[:3]],
        }
    # headline: excluded-content items that an INDEPENDENT detector still calls substantive
    excl = [o for o in out if o["decision"] == "excluded"
            and o["reason"] in ("X02_empty_or_stub", "X05_boilerplate_only", "X06_process_log")]
    excl_flag = [o for o in excl if o["alt"]["alt_unit_hits"] or o["alt"]["alt_math_hits"]
                 or o["alt"]["alt_table_rows"] >= 2]
    res["excluded_content_sampled"] = len(excl)
    res["excluded_content_alt_flagged"] = len(excl_flag)
    res["excluded_content_alt_flag_rate"] = (round(len(excl_flag) / len(excl), 4) if excl else None)
    res["samples"] = out
    say(f"[precision] excluded-content sampled={len(excl)} alt-detector flagged={len(excl_flag)} "
        f"rate={res['excluded_content_alt_flag_rate']}")
    for tag, v in res["by_stratum"].items():
        say(f"[precision] stratum {tag}: sampled={v['sampled']} alt_flagged={v['alt_flagged']} "
            f"rate={v['alt_flag_rate']}")
    return res


# ---------------------------------------------------------------------------
# 6. Entry points / integration surface
# ---------------------------------------------------------------------------
def integration_scan() -> dict:
    hits = subprocess.run(
        ["grep", "-rn", "-E", r"ke\.clean|from ke import clean|import clean", "--include=*.py", "."],
        capture_output=True, text=True, cwd=str(ROOT)).stdout.splitlines()
    prod = [h for h in hits if "/tests/" not in h and "/audit/" not in h and "/docs/" not in h
            and "/scripts/" not in h]
    cli = subprocess.run(["grep", "-rn", "clean", "ke/cli.py", "ke/api.py", "ke/api.service"],
                         capture_output=True, text=True, cwd=str(ROOT)).stdout.splitlines()
    res = {"all_hits": len(hits), "product_path_hits": prod, "cli_api_hits": cli}
    say(f"[integration] ke.clean importers outside tests/scripts/audit: {len(prod)} "
        f"(cli/api hits: {len(cli)})")
    return res


# ---------------------------------------------------------------------------
# 7. Tests
# ---------------------------------------------------------------------------
def run_tests() -> dict:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT)
    p = subprocess.run([sys.executable, "-m", "pytest", "tests/test_kbm_clean.py", "-q"],
                       capture_output=True, text=True, cwd=str(ROOT), env=env)
    tail = p.stdout.strip().splitlines()[-6:]
    res = {"rc": p.returncode, "tail": tail}
    say(f"[tests] rc={p.returncode} :: {' | '.join(tail)}")
    return res


REF_FILES = [
    "runs/cleaning-w1/knowledge/ledger.jsonl",
    "runs/cleaning-w1/knowledge/summary.json",
    "runs/cleaning-w1/knowledge/report.md",
    "runs/cleaning-w1/reports/ledger.jsonl",
    "runs/cleaning-w1/reports/summary.json",
    "runs/cleaning-w1/reports/report.md",
    "runs/cleaning-w1/reports-v1-baseline/summary.json",
    "runs/cleaning-w1/ab_rules_v1_v2.json",
    "runs/cleaning-w1/sensitivity.json",
]


def ensure_refs() -> list[str]:
    """Recover the audited mission's artifacts from its delivery commit (535b295).

    The files were dropped from HEAD by a later gate-filter commit, so they are
    materialised here from git history; each recovered file's sha256 is recorded
    in audit/m29576/refs/MANIFEST.json.
    """
    import hashlib as _h
    man = {}
    mpath = HERE / "refs" / "MANIFEST.json"
    if mpath.exists():
        man = json.loads(mpath.read_text(encoding="utf-8"))
    recovered = []
    for rel in REF_FILES:
        dst = HERE / "refs" / rel
        if not dst.exists():
            p = subprocess.run(["git", "show", f"535b295:{rel}"], capture_output=True,
                               cwd=str(ROOT))
            if p.returncode != 0:
                raise SystemExit(f"cannot recover {rel} from 535b295")
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(p.stdout)
            recovered.append(rel)
        man[rel] = {"sha256": hashlib.sha256(dst.read_bytes()).hexdigest(),
                    "bytes": dst.stat().st_size,
                    "source": f"git show 535b295:{rel}"}
    mpath.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    return recovered


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    recovered = ensure_refs()
    R["recovered_from_commit"] = {"commit": "535b295", "files_recovered_now": recovered,
                                  "manifest": "audit/m29576/refs/MANIFEST.json"}
    R["checks"]["knowledge_ledger_closure"] = check_ledger(
        "knowledge", REFS / "knowledge" / "ledger.jsonl", REFS / "knowledge" / "summary.json")
    R["checks"]["reports_ledger_closure"] = check_ledger(
        "reports", REFS / "reports" / "ledger.jsonl", REFS / "reports" / "summary.json")
    R["checks"]["knowledge_source_anchor"] = anchor_files(REFS / "knowledge" / "ledger.jsonl")
    R["checks"]["reports_source_anchor"] = anchor_reports(REFS / "reports" / "ledger.jsonl")
    R["checks"]["reports_engine_rerun"] = rerun_reports(REFS / "reports" / "ledger.jsonl")
    R["checks"]["files_engine_rerun"] = rerun_files()
    R["checks"]["fault_injection"] = fault_injection()
    R["checks"]["precision_independent_probe"] = precision_probe(REFS / "reports" / "ledger.jsonl")
    R["checks"]["integration_scan"] = integration_scan()
    R["checks"]["tests"] = run_tests()
    (OUT / "audit_result.json").write_text(json.dumps(R, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "audit_log.txt").write_text("\n".join(RESULTS) + "\n", encoding="utf-8")
    print(f"\nwritten: {OUT/'audit_result.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

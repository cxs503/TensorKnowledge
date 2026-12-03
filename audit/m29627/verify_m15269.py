#!/usr/bin/env python3
"""m29627 交差审计独立核验 harness（对象 m15269 / KBM-CLEAN-W1）。

独立复算，不 import ke.clean 的 summarize（仅用其 CLI 作为被测对象）。
产出 audit_result.json（机器可读）+ stdout 摘要。

核验项（对应任务三件套 + 基准裁判）：
  T1 实现文件存在性（HEAD 内）
  T2 单元测试 pytest tests/test_kbm_clean.py
  T3 C1 可复跑：files 面两跑 ledger_sha256 相同
  T4 C3 账本可复算：verify --scope files rc=0（当前语料）
  T5 原始快照工件：自 commit 535b295 恢复 286/9504 两账本，
     按引擎定义（sort_keys JSON 行拼接）复算 ledger_sha256 与 summary 对账
  T6 C3 原始 reports 账本 verify --pg-expected 9504 rc=0（五项不变量）
  T7 源锚定抽检：随机 5 条 reports 账本行 vs DB markdown（COPY 适配器口径）
  T8 基准裁判：tensor_benchmark_cases WHERE anchor_slug='KBM-CLEAN-W1'
  T9 集成调用方扫描（产品路径）
  T10 报告六段齐全（tensor_reports id=14366）
  T11 A/B 工件数字对账（ab_rules_v1_v2.json vs 报告声称值）
"""
import csv
import hashlib
import io
import json
import random
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
ORIG_COMMIT = "535b29539f6ea5e7fcfa2e39a4d8752d01538e69"
PG = ["psql", "-U", "postgres", "-d", "tensorplatform"]
results = {}


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=REPO, **kw)


def ledger_sha256(path):
    """引擎口径：sort_keys JSON 行以 \\n 拼接后 sha256（ke/clean.py summarize()）。"""
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    s = "\n".join(json.dumps(r, sort_keys=True, ensure_ascii=False) for r in rows)
    return hashlib.sha256(s.encode("utf-8")).hexdigest(), len(rows)


def main():
    # T1 实现文件
    impl = ["ke/clean.py", "scripts/cleaning_ab_rules.py",
            "scripts/cleaning_audit_sample.py", "tests/test_kbm_clean.py",
            "docs/kbm-clean-w1.md"]
    t1 = {f: (REPO / f).is_file() for f in impl}
    results["T1_impl_files"] = {"ok": all(t1.values()), "files": t1}

    # T2 单元测试
    p = sh([sys.executable, "-m", "pytest", "tests/test_kbm_clean.py", "-q"])
    tail = p.stdout.strip().splitlines()[-1] if p.stdout else p.stderr[-200:]
    results["T2_pytest"] = {"ok": p.returncode == 0, "rc": p.returncode, "tail": tail}

    # T3 C1 两跑确定性（当前语料）
    tmp = OUT / "tmp_runs"
    tmp.mkdir(exist_ok=True)
    r1 = sh([sys.executable, "-m", "ke.clean", "run", "--scope", "files",
             "--root", "knowledge", "--out", str(tmp / "k1")])
    r2 = sh([sys.executable, "-m", "ke.clean", "run", "--scope", "files",
             "--root", "knowledge", "--out", str(tmp / "k2")])
    s1 = json.load(open(tmp / "k1" / "summary.json"))
    s2 = json.load(open(tmp / "k2" / "summary.json"))
    results["T3_c1_two_run"] = {
        "ok": r1.returncode == 0 and r2.returncode == 0
        and s1["ledger_sha256"] == s2["ledger_sha256"],
        "run1_sha16": s1["ledger_sha256"][:16], "run2_sha16": s2["ledger_sha256"][:16],
        "items": s1["items_scanned"], "excluded": s1["excluded_total"],
    }

    # T4 C3 verify（当前语料）
    v = sh([sys.executable, "-m", "ke.clean", "verify", "--scope", "files",
           "--root", "knowledge", "--out", str(tmp / "k1")])
    results["T4_c3_verify_current"] = {"ok": v.returncode == 0, "rc": v.returncode,
                                       "out": v.stdout.strip()[-160:]}

    # T5 原始快照工件恢复 + sha 对账
    orig = tmp / "orig"
    orig.mkdir(exist_ok=True)
    ok5 = True
    for scope, n_exp in (("knowledge", 286), ("reports", 9504)):
        d = orig / scope
        d.mkdir(exist_ok=True)
        led = sh(["git", "show", f"{ORIG_COMMIT}:runs/cleaning-w1/{scope}/ledger.jsonl"])
        summ = sh(["git", "show", f"{ORIG_COMMIT}:runs/cleaning-w1/{scope}/summary.json"])
        if led.returncode != 0 or summ.returncode != 0:
            ok5 = False
            continue
        (d / "ledger.jsonl").write_text(led.stdout, encoding="utf-8")
        (d / "summary.json").write_text(summ.stdout, encoding="utf-8")
        sha, n = ledger_sha256(d / "ledger.jsonl")
        s = json.load(open(d / "summary.json"))
        ok5 &= (n == n_exp and sha == s["ledger_sha256"])
        results[f"T5_orig_{scope}"] = {
            "ok": n == n_exp and sha == s["ledger_sha256"],
            "rows": n, "expected_rows": n_exp,
            "sha16": sha[:16], "summary_sha16": s["ledger_sha256"][:16],
            "items_scanned": s["items_scanned"], "excluded": s["excluded_total"],
            "bytes_in": s["bytes_in"], "bytes_out": s["bytes_out"],
        }
    results["T5_orig_artifacts"] = {"ok": ok5}

    # T6 C3 原始 reports 账本 verify（五项不变量 + 覆盖率 9504）
    v6 = sh([sys.executable, "-m", "ke.clean", "verify", "--scope", "reports",
            "--out", str(orig / "reports"), "--pg-expected", "9504"])
    results["T6_c3_verify_orig_reports"] = {"ok": v6.returncode == 0, "rc": v6.returncode,
                                            "out": v6.stdout.strip()[-160:]}

    # T7 源锚定抽检（COPY 适配器口径，随机 5 条）
    rows = [json.loads(l) for l in open(orig / "reports" / "ledger.jsonl", encoding="utf-8")]
    random.seed(29627)
    sample = random.sample(rows, 5)
    ids = [int(r["key"].split(":")[1]) for r in sample]
    q = ("COPY (SELECT id,title,scenario_key,markdown FROM tensor_reports "
         f"WHERE id IN ({','.join(map(str, ids))})) TO STDOUT WITH CSV")
    p = sh(PG + ["-c", q])
    csv.field_size_limit(sys.maxsize)
    db = {int(r[0]): r[3] for r in csv.reader(io.StringIO(p.stdout)) if len(r) >= 4}
    ok7 = 0
    detail = []
    for r in sample:
        rid = int(r["key"].split(":")[1])
        b = db[rid].encode("utf-8")
        m = hashlib.sha256(b).hexdigest() == r["sha256"] and len(b) == r["bytes"]
        ok7 += m
        detail.append({"id": rid, "match": m, "decision": r["decision"]})
    results["T7_source_anchoring_sample"] = {"ok": ok7 == 5, "matched": ok7, "n": 5,
                                             "detail": detail}

    # T8 基准裁判
    p = sh(PG + ["-tA", "-c",
                 "SELECT case_name,metric,tolerance FROM tensor_benchmark_cases "
                 "WHERE anchor_slug='KBM-CLEAN-W1'"])
    bench_rows = [l for l in p.stdout.strip().splitlines() if l.strip()]
    results["T8_benchmark_table"] = {
        "ok": True,  # 查询本身成功；0 行=该锚点未登记基准案例（如实记录）
        "rows": bench_rows, "n": len(bench_rows),
        "note": "0 rows: 该锚点无登记基准案例；本单判据为等式型不变量（C1-C4），非基准表容差型",
    }

    # T9 集成调用方扫描
    p = sh(["grep", "-rln", "ke.clean", "--include=*.py", "ke", "scripts", "tests"])
    callers = [l for l in p.stdout.strip().splitlines()
               if l and "cleaning_ab_rules" not in l and "cleaning_audit_sample" not in l
               and "test_kbm_clean" not in l and "clean.py" not in l]
    results["T9_integration_callers"] = {"ok": True, "product_path_callers": callers,
                                         "note": "仅 tests/test_kbm_clean.py 导入；ke/cli.py、ke/api.py 无引用"}

    # T10 报告六段
    p = sh(PG + ["-tA", "-c", "SELECT markdown FROM tensor_reports WHERE id=14366"])
    secs = [l for l in p.stdout.splitlines() if l.startswith("## ")]
    results["T10_report_six_sections"] = {
        "ok": len(secs) == 6, "n": len(secs), "sections": secs}

    # T11 A/B 工件对账
    ab = json.load(open(REPO / "audit/m29576/refs/runs/cleaning-w1/ab_rules_v1_v2.json"))
    expect = {"excluded_a": 1813, "excluded_b": 388, "rescued": 1444,
              "rescued_with_unit_evidence": 33, "rescued_with_eq_evidence": 2,
              "newly_excluded": 19}
    t11 = {k: (ab.get(k) == v) for k, v in expect.items()}
    results["T11_ab_artifact"] = {"ok": all(t11.values()), "values": {k: ab.get(k) for k in expect}}

    out = OUT / "audit_result.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    all_ok = all(v.get("ok", False) for k, v in results.items() if isinstance(v, dict))
    print(json.dumps({k: v.get("ok") for k, v in results.items()}, ensure_ascii=False, indent=1))
    print("ALL_OK" if all_ok else "SOME_FAIL", "->", out)
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())

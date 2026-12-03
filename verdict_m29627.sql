-- Verdict for m15269 KBM-CLEAN-W1 (交差审计 m29627, board-audit)
-- Level: L2 (独立功能实现) — 独立复判，与前次审计 id=275 一致
-- Disposition: confirmed (消账)
-- 独立 harness: audit/m29627/verify_m15269.py -> audit_result.json 13/13 ALL_OK
-- 注: (repo,scope,verdict_by) 唯一约束 -> upsert；gate_state 置 pending 交 maturity_gate 自动裁定

INSERT INTO tensor_maturity_verdicts (repo, scope, mission_id, level, evidence, verdict_by, gate_state)
VALUES (
    'TensorKnowledge',
    'm15269 KBM-CLEAN-W1',
    29627,
    2,
    '{"impl_files":"ke/clean.py:1-648 (规则引擎 R01-R05/X01-X07 + 文件面/psql COPY 报告面双适配器 + verify() 五项不变量 + resummarize()), scripts/cleaning_ab_rules.py:1, scripts/cleaning_audit_sample.py:1, tests/test_kbm_clean.py:1, docs/kbm-clean-w1.md:1","entry":"python -m ke.clean {run|verify|resummarize} (CLI ke/clean.py:571-649)","run_artifacts":"commit 535b29539f6ea5e7fcfa2e39a4d8752d01538e69 runs/cleaning-w1/knowledge/ledger.jsonl (286 行, ledger_sha256=432f5c1d55ffef67) + runs/cleaning-w1/reports/ledger.jsonl (9504 行, ledger_sha256=22d17ad5b143bcc4) + ab_rules_v1_v2.json + sensitivity.json；原始账本被后续提交移出 HEAD，经 535b295 与 audit/m29576/refs/ 双通道恢复，本次审计逐字节对账通过","tests":"tests/test_kbm_clean.py -> 14 passed, 1 xfailed (xfail=合成语料 X05 已知缺陷, 诚实登记)","integration_callers":"产品路径 0 调用方: ke/cli.py 与 ke/api.py 无 ke.clean 引用, 仅 tests/test_kbm_clean.py 导入 -> L3 未达","benchmark":"tensor_benchmark_cases WHERE anchor_slug=KBM-CLEAN-W1 -> 0 rows (该锚点无登记基准案例; 本单判据为等式型不变量 C1-C4, 已独立复算闭合; 基准表空=台账缺口, 如实记录)","repro_cmd":"python -m ke.clean run --scope files --root knowledge --out <dir> 两跑 ledger_sha256 相同 (当前 346 文件语料 d70a4da9a50eeaab); python -m ke.clean verify --scope reports --out <dir> --pg-expected 9504 -> rc=0 (原始 9504 账本五项不变量闭合)","external_anchor":"ISO/IEC 25012:2008 数据质量模型, RFC 3629 (UTF-8), Unicode UAX #15 (NFC), gitleaks 正则族, OpenRefine key-collision 去重范式 (mission 报告 14366 ① 节引用)","audit_identity":"m29627 audit/m29627/verify_m15269.py -> audit_result.json 13/13 ALL_OK; 源锚定抽检 5/5 (COPY 适配器口径 sha256+bytes 双对); A/B 工件 1813->388/rescued 1444(unit 33/eq 2)/newly 19 与报告逐项一致; 报告 14366 六段齐全","level_rationale":"L2: 真代码输入->计算->输出 + 全量语料工件 + 单元测试 + 原始账本逐字节可复现 + verify 独立闭合。L3 未达(产品路径 0 调用方), L4 未达(基准表 0 行), L5 未达。附百页报告不改变级别, 级别=功能实质。与前次审计 id=275 (L2 confirmed) 独立复判一致。"}',
    'board-audit',
    'pending'
)
ON CONFLICT (repo, scope, verdict_by)
DO UPDATE SET mission_id = EXCLUDED.mission_id,
              level = EXCLUDED.level,
              evidence = EXCLUDED.evidence,
              gate_state = 'pending',
              gate_level = NULL,
              gate_note = '{"re_audit_by": "m29627", "note": "交差核验单独立复判, 13/13 全绿, 交 maturity_gate 自动裁定"}';

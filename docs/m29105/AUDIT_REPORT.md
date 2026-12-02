# m29105 交差审计：m19521 KPI-KB-VERIFY-RATE（TensorKnowledge）判级 L4

- 审计单：m29105（board-audit，verdict_by=board-audit）
- 被审计单：m19521（KPI-KB-VERIFY-RATE·RCI·知识验证通过率（长线），status=succeeded，auto-approve）
- 审计日期：2026-12-02（UTC）
- 审计方式：独立复算（不信任 result 自述）——在本 worktree（TensorKnowledge main 检出）实跑计量器全链路 + 活库 SQL 复核 + git 取证

## ① 案例介绍（物理背景/对象/参数）

KPI-KB-VERIFY-RATE（feature_ledger#164）：分子=L3 候选中经平台验证单+gate confirmed 通过数，分母=进入验证流程的 KO 数；目标值由 RCI-F1 试点评估定标（定标前只报现值不消账）。m19521 是返修轮 2（m19050 首测 → m19250 返修 1 → m19521 返修 2），任务=把 KPI 现值从真实数据算出来并补齐 L2/L3/L4 证据三件套（impl_files+entry+run_artifacts / integration_callers / benchmark ref-vs-got+repro_cmd）。

## ② 怎么做的（审计方法/流程/工具链）

1. 取证：tensor_reports#17750（m19521 报告）、mission 19521 result JSON、git 历史（main 与 agent/m19250 分支）。
2. 独立复算：`python -m tools.kpi_kb_verify_rate collect/measure/verify/bench/selftest` 全链路在活库（tensorplatform PG）实跑；`pytest tests/test_kpi_kb_verify_rate.py`。
3. 基准裁判：`SELECT case_name,metric,tolerance FROM tensor_benchmark_cases WHERE anchor_slug='KPI-KB-VERIFY-RATE'` → **0 行**（平台裁判表未登记本锚点；回退到仓内自含基准并独立复跑）。
4. git 取证：`git merge-base --is-ancestor 4a45634 main` → NO（交付提交未并 main）；`git ls-tree` 逐文件核对 main 与 4a45634 的 kpi 文件集。

## ③ 计算结果（数字表，程序化注入零手抄）

| 量 | m19521 声称 | 本审计独立复算（2026-12-02 活库） | 判定 |
|---|---|---|---|
| current | 0.0 | 0.0 | 一致 |
| numerator | 0 | 0 | 一致 |
| denominator | 5338 | 5338 | 一致 |
| target | null（NOT_CALIBRATED） | null（NOT_CALIBRATED） | 一致 |
| bench Tier A（3 例口径语义） | ref==got，abs_error=0 | 复跑 all pass，abs_error=0 | 一致 |
| bench Tier B（scratch 库真 SQL，3 例） | ref==got | 复跑 all pass | 一致 |
| bench Tier C（活库双路径） | 0/5338==0/5338 | 复跑 0/5338==0/5338 | 一致 |
| pytest | 62 passed（含 11 集成） | 25 passed + 1 skipped（仅计量器 26 项在提交代码中） | 部分一致（见⑤） |
| snapshot_sha256 | 8d771626…（报告/result） | 提交工件绑定 348c9e05…（21:08:43Z 采集）；本次复算 1a1a4176… | 指纹不一致（数值一致） |

## ④ 结果图

纯审计/后端任务，无场量云图；证据以数字表+git 取证为主。关键工件图（funnel/sensitivity/data_quality 3 张 PNG）在 4a45634 的 runs/kpi_kb_verify_rate/figures/ 内，本审计不重复生成。

## ⑤ 注意点（坑/差异/适用范围）

1. **平台裁判表空**：tensor_benchmark_cases 对 anchor_slug='KPI-KB-VERIFY-RATE' 0 行——「基准裁判」无法从平台表逐项核，回退仓内自含基准（cases.json/bench_results.json）并独立复跑通过。被审计单自身已把此记为 GAP-KPI-BENCH-REFEREE。
2. **交付提交未并 main**：4a45634（含 runs/ 工件）只在 agent/m19250 分支；main 上只有 m19250 轮经 PR #390 并入的 tools/tests/benchmarks/docs/CI 文件（与 4a45634 中同名文件零 diff）。
3. **result 虚标（3 处，均非 L4 核心证据）**：ke/kpi_api.py（KE 服务 /kpi/kb-verify-rate 路由）、scripts/kpi_meter_cycle.py（周期脚本）、tests/test_kpi_kb_verify_rate_integration.py（11 项集成测试）——三者均不在 main 也不在 4a45634 提交中；可验证的集成调用方仅 CI workflow（.github/workflows/kpi-kb-verify-rate.yml，main 在库）。
4. **指纹不一致**：发布报告/result 引 8d771626…/dc48872d…，提交工件绑定 348c9e05…（更早一次采集）；最终周期工件 cycles/20261113T230804Z/ 未提交。各次运行 headline 数值恒为 0/5338，不影响现值结论。
5. **发布报告正文为空**：tensor_reports#17750 markdown 字段为空（仅 title/summary/3 图元数据）；六（七）要素报告实体在仓内 runs/kpi_kb_verify_rate/KPI-KB-VERIFY-RATE.md（①案例②方法③结果④图⑤注意点⑥误差判定⑦缺口，齐全）。

## ⑥ 误差判定（逐项显式回答「是否<3%」）

- KPI 现值 0/5338=0.00%：独立复算与声称值**精确相等**（误差 0，<3%：是）。
- bench 三层 9 例 ref-vs-got：容差=0（精确相等），复跑 abs_error 全 0（<3%：是，实际=0）。
- 无外部实验基准可对标（KPI 目标未定标 NOT_CALIBRATED，RCI-F1 试点未结算）——按总账口径只报现值不消账，不编造目标。
- 指纹（sha256）层面：报告指纹与提交工件指纹不一致（见⑤.4），数值层面零偏差。

## ⑦ 判级与落表

**判级 L4**（基准验证=完整算例+误差分析+可复现，功能实质）：
- L2 独立功能：真代码（spec→backend→collect→compute→oracle→report/cli/bench，main 在库）+ CLI 入口 + 活库运行工件（4a45634）。
- L3 系统集成：CI workflow（main 在库，真调用方）；result 声称的 KE 路由/周期脚本未入提交代码（虚标，已在 evidence 写明）。
- L4 基准验证：三层 ref-vs-got 基准（容差 0，全 pass）+ 误差分析（4 口径灵敏度、0/0 语义、Wilson CI）+ 可复现（本审计独立复跑全链路通过）。
- 不判 L5：非科研工程成果（无新物理/新方法，属计量基础设施）。

落表：INSERT INTO tensor_maturity_verdicts (repo,scope,mission_id,level,evidence,verdict_by) = ('TensorKnowledge','m19521 KPI-KB-VERIFY-RATE',29105,4,<JSON 见 insert_verdict.py>,'board-audit')。

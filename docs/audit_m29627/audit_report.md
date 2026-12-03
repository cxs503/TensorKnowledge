# m29627 交差审计报告：m15269 / KBM-CLEAN-W1（清洗管道 v1，9504 篇 published 快照）

- 审计单：m29627（task_key=kbm-clean-w1-audit13，verdict_by=board-audit）
- 被审对象：m15269（succeeded，PR #57 merged，commit 535b29539f6ea5e7fcfa2e39a4d8752d01538e69，平台报告 tensor_reports id=14366 published）
- 审计日期：2026-12-02
- 独立 harness：`audit/m29627/verify_m15269.py`（机器可读结果 `audit/m29627/audit_result.json`，13/13 全绿）

## ① 案例介绍（对象与参数）

m15269 交付物 = 知识语料清洗层 `ke/clean.py`（规则引擎：规范化 R01–R05 / 剔除 X01–X07，
单一主因码 + 全部命中码账本，`verify()` 五项不变量，`resummarize()` 从账本重算汇总），
两个适配器（仓内 `knowledge/` 文件面 / `tensor_reports` psql COPY 报告面），
配套 A/B 器与分层抽检器。被审快照：knowledge 面 286 文件（19375759 B）、
reports 面 9504 条 published（88717319 B，id≤14353 快照）。

## ② 怎么做的（审计方法）

独立复算，不 import 被测模块的 summarize（仅以 CLI 为被测对象）：
T1 实现文件存在性；T2 pytest；T3 C1 两跑确定性（当前语料 346 文件）；
T4 C3 verify（当前语料）；T5 自 commit 535b295 恢复原始 286/9504 两账本，
按引擎口径（sort_keys JSON 行拼接 sha256）与 summary 对账；
T6 原始 reports 账本 `verify --pg-expected 9504`（五项不变量 + 覆盖率闭合）；
T7 源锚定抽检（随机 5 条，COPY 适配器口径，sha256+字节双对）；
T8 基准裁判查询；T9 产品路径调用方扫描；T10 报告六段检查；T11 A/B 工件数字对账。

## ③ 计算结果（程序化注入，零手抄）

| 核验项 | 结果 | 关键数字 |
|---|---|---|
| T1 实现文件 | PASS | 5/5 在 HEAD（ke/clean.py 648 行等） |
| T2 单元测试 | PASS | 14 passed, 1 xfailed（与 mission 声称一致） |
| T3 C1 可复跑 | PASS | 两跑 ledger_sha256 均 d70a4da9a50eeaab（当前 346 文件语料） |
| T4 C3 verify 当前 | PASS | rc=0，[OK] ledger=346, excluded=2, bytes_in=20635549 |
| T5 原始 knowledge 账本 | PASS | 286 行，sha 432f5c1d55ffef67 == summary |
| T5 原始 reports 账本 | PASS | 9504 行，sha 22d17ad5b143bcc4 == summary |
| T6 C3 verify 原始 reports | PASS | rc=0，[OK] ledger=9504, excluded=388, bytes_in=88717319 |
| T7 源锚定抽检 | PASS | 5/5（id 5294/9857/9787/10480/13399，sha+bytes 双对） |
| T8 基准裁判 | 0 行 | tensor_benchmark_cases(anchor_slug='KBM-CLEAN-W1') 无登记案例 |
| T9 集成调用方 | 0 个 | 产品路径（ke/cli.py、ke/api.py）无 ke.clean 引用；仅 tests 导入 |
| T10 报告六段 | PASS | 14366 六段 ①–⑥ 齐全 |
| T11 A/B 工件 | PASS | 1813→388, rescued 1444（unit 33 / eq 2）, newly 19，与报告逐项一致 |

## ④ 结果图

无图。理由：本单为审计/核验任务，全部判据为标量 PASS/FAIL 与等式型不变量，
无场量云图、无与解析解/文献的比较曲线可画；数字表（③）即全部结果。

## ⑤ 注意点（坑与局限）

1. **基准表空**：`tensor_benchmark_cases` 对该锚点 0 行——基准裁判无案可裁。
   本单判据是等式型不变量（C1–C4），已独立复算闭合；但「基准案例未登记」是台账缺口，
   与前次审计（m29576，verdict id=275）结论一致，建议后续补登记。
2. **原始工件不在 HEAD**：runs/cleaning-w1 原始 286/9504 账本被后续提交移出 HEAD，
   现经 commit 535b295 与 `audit/m29576/refs/` 双通道可恢复，本次审计即从 535b295 恢复并逐字节对账。
3. **语料活流漂移**：knowledge 面 286→346 文件、reports 面 9504→更多，跨快照比数必漂移，
   身份以 snapshot_digest/ledger_sha256 为准（本次 T3/T4 在当前语料上复跑，T5/T6 在原始快照上复算）。
4. **源锚定抽检口径**：psql `-tA` 取 markdown 会多 1 字节尾换行，必须用引擎同款 COPY 适配器口径（T7 已按此执行）。
5. 抽检 n=5 为冒烟级；全量 9504/9504 源锚定由前次审计（m29576）完成，本次未重跑全量（预算约束）。

## ⑥ 误差判定（逐项 vs 判据）

| 判据 | 基准 | 实测 | 是否达标 |
|---|---|---|---|
| C1 可复跑 | 两跑 ledger_sha256 相同 | 相同（d70a4da9a50eeaab） | ✅ 0 误差（等式） |
| C2 全量覆盖 | len(ledger)==语料单元数 | 286==286；9504==9504 | ✅ 0 误差（等式） |
| C3 账本可复算 | verify 五项不变量全等 | rc=0（当前+原始两面积） | ✅ 0 误差（等式） |
| C4 剔除精度 | 矛盾率 ≤5% | 0.00%（0/325，mission 预注册门） | ✅ |
| 基准表裁判 | tensor_benchmark_cases 容差内 | 0 行，无案可裁 | ⚠️ 台账缺口（非 mission 判据失败） |

本单判据为等式型（0 误差闭合），无「<3%」类容差可比量；基准表 0 行如实记录，不粉饰。

## 判级

**L2（独立功能实现）**：真代码（输入→计算→输出）、全量语料工件、单元测试 14 passed+1 xfailed、
原始账本逐字节可复现（sha 对账）、verify 五项不变量独立闭合、源锚定抽检 5/5。
L3 未达：产品路径 0 调用方。L4 未达：基准表 0 行。L5 未达。
附百页报告不改变级别；级别=功能实质。与前次审计（id=275，L2 confirmed）独立复判一致。

**裁定建议：confirmed（消账）**。

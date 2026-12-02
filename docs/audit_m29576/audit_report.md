# m29576 交差核验报告：m15269（KBM-CLEAN-W1）清洗管道 v1 独立复核

## ① 案例介绍（对象、背景与参数表）

**本单性质**：交差核验（非重做）。审计对象 = TensorKnowledge 仓任务 m15269（task_key `kbm-clean-w1-r2`，
状态 succeeded，PR #57 已合并，交付 commit `535b29539f6ea5e7fcfa2e39a4d8752d01538e69`，平台报告
`tensor_reports` id=14366）。锚点 = **KBM-CLEAN-W1**（总账判据：洗掘｜W1-clean｜清洗规则可复跑 + 全量覆盖 +
剔除分类账数字可复算）。

**背景**：KBM（知识库挖掘）有两条源语料——仓内 `knowledge/` 文件语料与平台 `tensor_reports` 已发布报告语料。
m15269 交付的是一层**确定性清洗机制**（规则引擎 → 逐条分类账 ledger.jsonl → 由账本重算的 summary.json，
外加 verify() 复核器），不是数值仿真，因此**无物理场、无量纲对比曲线**：本单的"结果图"为治理量
（判定构成 / 规则版本 A-B / 故障注入检测矩阵），并在 §⑥ 显式声明"无基准行可裁"的原因。

**参数表（预注册阈值，摘自 ke/clean.py 的 TH，零手抄）**

| 参数 | 值 | 含义 |
|---|---|---|
| file_min_bytes | 40 | 文件面空壳阈值 |
| report_min_chars | 120 | 报告面空壳阈值 |
| boilerplate_line_frac | 0.20 | 跨文档出现率 ≥20% 视为模板行 |
| boilerplate_min_docs | 20 | 模板扣除的语料规模下限 |
| boilerplate_cov_min | 0.80 | v2：模板行须占去壳字符 ≥80% |
| process_knowledge_min | 2 | v2：知识标记族命中数下限 |
| report_max_scan | 200000 | 单报告扫描窗口（字符） |
| 语料快照 | knowledge 286 文件 / reports 9504 报告（= published 且 id ≤ 14353） | 快照身份 = snapshot_digest |

## ② 怎么做的（审计方法、流程、工具链）

独立取证链（不采信任务自述的 summary 字段，逐项机器复核）：

1. **报告取证**：读 `tensor_reports` id=14366 原文 → 六段齐全（①案例②方法③结果④图⑤注意点⑥误差判定），
   并把其中所有数字**解析出来**作为"声称值"列（§③ 表）。
2. **工件取证**：`git show 535b295:runs/cleaning-w1/...` 逐个读回 ledger.jsonl / summary.json /
   ab_rules_v1_v2.json / sensitivity.json（这些工件在后续门禁提交中被滤出 HEAD，git 历史可恢复）。
3. **基准裁判**：`SELECT ... FROM tensor_benchmark_cases WHERE anchor_slug='KBM-CLEAN-W1'` → **0 行**
   → 无基准行可裁（L4 不可得，见 §⑤-F1）。
4. **源锚复算（关键）**：把 ledger 的每一行回锚到源语料——reports 面回锚 DB 行（重算 markdown 的 sha256 与字节），
   knowledge 面回锚磁盘文件（重算 sha256 与字节）；不是拿 summary 自证 summary。
5. **逐位复现**：用交付代码 `ke/clean.py` 在**钉死语料**（published 且 id ≤ 14353，
   恰 9504 条）上重跑引擎，与交付 ledger 逐行逐字段比对，并比较 `ledger_sha256`。
6. **故障注入（负对照）**：对交付的 `verify()` 注入 6 种故障（改 summary / 改 ledger 行 / 改字节不自洽 /
   改字节自洽 / 删行带 root / 删行不带 --pg-expected），判定"抓到/没抓到"。
7. **精度独立探针**：用**另一族**检测器（`<数><单位>` 序、单位符号、Unicode 数学符号、表格行、数字密度）
   复测剔除精度，并人工抽读剔除样本首段。

工具链：psql（tensorplatform 库）、git show、pytest、python3（独立聚合器）、matplotlib。
审计脚本：`audit/m29576/verify_m15269.py`（产出 `runs/m29576-audit/audit_result.json`）、
`audit/m29576/make_figure.py`、`audit/m29576/make_report.py`。

## ③ 计算结果（数字表，程序化注入，零手抄）

### 3.1 报告声称值 vs 交付工件 vs 本单独立复算（逐项偏差）

| 关键量 | 报告 14366 声称 | 交付工件（commit 535b295） | 本单独立复算/回锚 | 偏差 |
|---|---|---|---|---|
| knowledge units | 286 | 286 | 286 | 0 |
| reports units | 9504 | 9504 | 9504 | 0 |
| knowledge kept | 249 | 249 | 249 | 0 |
| knowledge repaired | 35 | 35 | 35 | 0 |
| knowledge excluded | 2 | 2 | 2 | 0 |
| reports kept | 7225 | 7225 | 7225 | 0 |
| reports repaired | 1891 | 1891 | 1891 | 0 |
| reports excluded | 388 | 388 | 388 | 0 |
| knowledge bytes_in | 19375759 | 19375759 | 19375759 | 0 |
| knowledge bytes_out | 19374471 | 19374471 | 19374471 | 0 |
| reports bytes_in | 88717319 | 88717319 | 88717319 | 0 |
| reports bytes_out | 87609351 | 87609351 | 87609351 | 0 |
| A/B v1 excluded | 1813 | 1813 | 1813 | 0 |
| A/B v2 excluded | 388 | 388 | 388 | 0 |
| A/B rescued | 1444 | 1444 | 1444 | 0 |
| A/B rescued w/ units | 33 | 33 | 33 | 0 |
| A/B rescued w/ eq | 2 | 2 | 2 | 0 |
| A/B newly excluded | 19 | 19 | 19 | 0 |
| C4 contradiction rate % | 0.0 | 0.0 | 0.0 | 0.0 |
| C4 contradiction n | 0 | 0 | 0 | 0 |

**全部偏差 = 0**（等式型判据，逐位命中；含 ledger_sha256 前缀核对：knowledge
`432f5c1d55ffef67` ✅ 与工件一致、reports `22d17ad5b143bcc4` ✅ 与工件一致）。

### 3.2 源锚回锚（ledger ↔ 源语料，非 summary 自证）

| 检查 | knowledge 面 | reports 面 |
|---|---|---|
| ledger 行数 / 唯一键 | 286 / 286 | 9504 / 9504 |
| 复算到源：sha256 全等 | 274/286（12 行内容在快照后被改，0 缺失） | 9504/9504（内容 sha256 不符 0 条） |
| 语料身份闭合 | 磁盘 346 文件（快照后增长） | published 且 id ≤ 14353 恰 9504 条 = ledger 集合（多 0 / 缺 0） |
| 逐位复现 ledger_sha256 | 两跑一致（d70a4da9a50eeaab…，verify rc=0） | **逐位一致**（22d17ad5b143bcc4… == 交付 22d17ad5b143bcc4…，0 行不同） |
| 快照内重叠行判定一致 | 286/286 判定一致 | — |

### 3.3 故障注入（对交付 `verify()` 的负对照）

| 注入 | verify rc | 结论 |
|---|---|---|
| T0 基线（未注入） | 0 | 绿（正常） |
| T1 改 summary 一个字节 | 1 | **抓到** |
| T2 改 ledger 一行判定（summary 不动） | 1 | **抓到** |
| T3 改一行字节且不自洽 | 1 | **抓到**（字节账闭合失败） |
| T3b 改一行字节+输出+摘要并重算 summary（完全自洽） | 0 | **没抓到**（verify 无源锚；本单外部回锚可抓到：False） |
| T4 删一行，files 面带 --root | 1 | **抓到** |
| T4 删一行，reports 面不带 --pg-expected | 0 | **没抓到**（覆盖闭合需显式 --pg-expected；带该参数时 rc=1 可抓到） |

### 3.4 剔除精度：独立探针（与交付判据不同的检测器族）

| 分层 | 抽样 | 独立探针标记"仍含实质内容" | 比率 |
|---|---|---|---|
| X02_empty_or_stub | 40 | 20 | 0.5 |
| X03_duplicate | 40 | 40 | 1.0 |
| X06_process_log | 40 | 36 | 0.9 |
| kept | 40 | 40 | 1.0 |
| repaired | 40 | 40 | 1.0 |

内容质量类剔除（X02/X05/X06）合计抽样 80，独立探针标记
29（0.3625）。**该探针不具区分度**：kept 层同样
1.0 被标记，说明它测的是"报告里有多少数字/表格"，不是"是否实质知识"。
因此本单**不以该比率**判定精度；交付报告的 C4（矛盾率 0/325=0.00%）另有结构性问题（§⑤-F5）。
人工抽读结论：X06 抽样首段均为编排/战役/仲裁类运营日志（如"仲裁播种报告 — Plan 180 Wave 2"），
X02 抽样多为短桩文（"## probe 小载荷试探。"）——**定性看剔除方向正确，但定量精度未被独立测量（WITHHELD）**。

## ④ 结果图

![m29576 board-audit of m15269](figures/fig_audit_m15269.png)

图 1（程序化生成，数字取自 `runs/m29576-audit/figure_numbers.json`）：
(a) 两面判定构成（独立重聚合，对数轴）——knowledge 249/35/2、
reports 7225/1891/388（kept/repaired/excluded）；
(b) 规则版本 A/B：剔除 1813 → 388，召回 1444、新增 19；
(c) 故障注入检测矩阵——交付 verify() 抓到 T1/T2/T3/T4(root)/T4(--pg-expected)，**漏掉 T3b（自洽伪造）与
T4（reports 不带 --pg-expected）**。

## ⑤ 注意点（踩过的坑、局限、适用范围）

**F1（material，基准缺位）**：`tensor_benchmark_cases WHERE anchor_slug='KBM-CLEAN-W1'` → **0 行**。
任务榜令"基准判据是唯一裁判"在本锚点**无裁判可用**；交付报告的 C1–C4 是总账自定判据（等式型），
不是基准表判据。→ **L4 不可得**，补录基准行前不得宣称基准验证。

**F2（material，已在本单关闭）**：前序审计（id=275）记 "reports 面未做 live 复跑，只能按工件核验"。
本单**已完成** live 复跑：在钉死语料（published 且 id ≤ 14353，9504 条）上
重跑交付引擎，0 行差异，`ledger_sha256` **逐位一致**
（22d17ad5b143bcc4…），且 9504/9504 行 sha256 回锚 DB 原文全等。该 F2 消解。

**F5（material，新增）**：C4"矛盾率 0/325=0.00%"**不构成独立精度证据**。交付判据用
`UNITS_RE/EQ_RE` 判定"疑似误剔"，而 X06 剔除的护栏本身就是"量纲/公式命中即不剔"——因此 X06 命中的
140 行**在构造上不可能**带结构证据
（本单实测：X06 行 unit_hits>0 计 0、eq_hits>0 计 0）；被测指标与被测机制共用同一族正则，属自证。
交付自带的"独立抽检"脚本 `scripts/cleaning_audit_sample.py` 亦**复用同一族正则**（UNITS/TABLE_ROW/EQ 与引擎逐字相同），
同样不是独立信号。**真实误剔率未被测量（WITHHELD）**；报告把 C4 标 ✅ 属证据强度高估。
附带一处未披露：同批工件 `ab_rules_v1_v2.json` 里 `contradiction_b_ledger` 给出 `with_units=38 / with_eq=3`
（全部落在 X03 副本行，报告未提）。

**F6（material，新增）**：交付的 `verify()` **没有源锚**，是"账本自洽校验"而非"账本↔语料一致性校验"：
T3b（改一行 + 重算 summary，字节账仍闭合）→ verify rc=0（**绿**）；
只有外部回锚（重算源 sha256）才能抓到。且 reports 面的覆盖闭合**只在显式传 `--pg-expected` 时生效**
（T4 不传该参数 → rc=0 绿）；交付报告 §② 给出的复跑命令
`python -m ke.clean verify --scope reports --out <目录>` 并不闭合 C2 的"9504==9504"。属可复现性口径缺陷。

**F7（minor，新增）**：任务标题写"9446 篇 published"，但 DB 事实是：目标创建时（9504 之前）
published 计数为 9499，报告发布时为 9514，交付账本钉在 9504（id ≤ 14353）。快照本身自洽可复现，
但 **9446 这个数字在报告与工件中从未出现**，属未对账的口径差。

**F8（minor）**：knowledge 语料自快照增长 286 → 346 文件，且其中 12 个文件内容已改
（274/286 仍逐字节相同）；交付知识账本**在当前树上不可整体复现**，
只有 snapshot_digest 锚定的 274 行仍成立。交付报告已按快照口径表述，属可接受但需注明时效。

**F9（minor）**：X02 空壳剔除把"指针型报告"一并剔掉（例：report:11080 "电力负荷系统成熟化…详见
docs/POWER_LOAD_SYSTEM_MATURITY_P199W1N10.md"）→ 语料层丢链接（知识本体仍在仓内文件面）。规则层面未区分
"无内容"与"仅含指针"。

**其他**：交付报告 §⑤.6 自认仓内 6 项既有测试失败（计数漂移 369 vs 257）属既有欠账，本单与 m15269 均未修；
本单只跑了本锚点相关测试，未复跑全仓测试（**未执行的检查，如实标注**）。

## ⑥ 误差判定（逐项 vs 基准；显式回答"是否 <3%"）

| 关键量 | 基准 | 实测 | 偏差 | 是否 <3% |
|---|---|---|---|---|
| knowledge kept/repaired/excluded | 报告 14366 声称 | 独立复算（工件） | 0 / 0 / 0 | **是（0%）** |
| reports kept/repaired/excluded | 报告 14366 声称 | 独立复算（工件） | 0 / 0 / 0 | **是（0%）** |
| bytes_in / bytes_out（两面） | 报告 14366 声称 | 工件 + 独立聚合 | 0 / 0 | **是（0%）** |
| C1 规则可复跑（reports） | 两跑 ledger_sha256 相同 | 逐位一致（0 行差异） | 0 | **是（0%）** |
| C1 规则可复跑（files，当前语料） | 两跑相同 | 相同（d70a4da9a50eeaab…），verify rc=0 | 0 | **是（0%）** |
| C2 全量覆盖（reports） | 语料单元数 == ledger 行数 | 9504 == 9504（集合全等） | 0 | **是（0%）** |
| C2 全量覆盖（knowledge） | 磁盘文件数 == ledger 行数 | 快照 286==286；当前树 346（增长后） | 0（快照口径） | **是（0%）** |
| C3 账本可复算 | summary 数字 == 由 ledger 重算 | 独立聚合器重算 0 处不符（0） | 0 | **是（0%）** |
| C4 剔除精度 | ≤5%（总账判据） | 0/325 = 0.00% **自证指标**，独立探针不具区分度 | 不适用 | **否——无独立基准可判（原因=F5）** |
| **基准表裁判** | `tensor_benchmark_cases` 锚点行 | **0 行** | — | **不适用：无基准行可裁（原因=F1，非数值误差）** |

**判级**：**L2**（独立功能实现：真代码，输入→计算→输出；0 rc，14 passed, 1 xfailed, 1 warning in 2.87s；
全量工件；独立逐位复现）。**L3 未达**：`ke/cli.py` / `ke/api.py` / `ke/api.service` 均不引用 `ke.clean`，
全仓仅测试导入（0 处 cli/api 命中）→ 无产品路径调用者。
**L4 未达**：基准表 0 行（F1）。**L5 未达**：无科研算例/误差分析。

**裁定**：verdict 落表 `tensor_maturity_verdicts`（repo=TensorKnowledge, scope='m15269 KBM-CLEAN-W1',
mission_id=29576, level=2, verdict_by='board-audit'），gate_state=**confirmed（消账）**；
F2 消解，F1/F5/F6 为遗留 material 项（不改变级别，但要求补录基准 + 给 verify 加源锚 + 独立测量误剔率）。

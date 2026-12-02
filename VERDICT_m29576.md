# VERDICT m29576 — m15269（KBM-CLEAN-W1）交差核验

**对象**：TensorKnowledge 任务 m15269（`kbm-clean-w1-r2`，succeeded；PR #57，交付 commit `535b295`，平台报告 `tensor_reports` id=14366）
**锚点**：KBM-CLEAN-W1（总账判据：清洗规则可复跑 + 全量覆盖 + 剔除分类账数字可复算）
**核验单**：m29576（board-audit，独立复核，非重做）
**判级**：**L2**（独立功能实现）· **gate_state = confirmed（消账）**
**verdict 落表**：`tensor_maturity_verdicts`（repo=`TensorKnowledge`, scope=`m15269 KBM-CLEAN-W1`, mission_id=29576, level=2, verdict_by=`board-audit`）
**审计报告**：平台 `tensor_reports` id=26758；仓内 `docs/audit_m29576/audit_report.md`

## 复现命令与实测

```bash
python3 audit/m29576/verify_m15269.py     # 独立复算 + 源锚回锚 + 逐位复现 + 故障注入 + 精度探针
python3 -m ke.clean run --scope files --root knowledge --out /tmp/r1
python3 -m ke.clean run --scope files --root knowledge --out /tmp/r2   # 两跑 sha 相同 d70a4da9a50eeaab…
python3 -m ke.clean verify --scope files --root knowledge --out /tmp/r1  # rc=0 [OK] ledger=346 excluded=2 复算一致
```

| 检查 | 结果 |
|---|---|
| 报告 14366 声称值 ↔ 交付工件 ↔ 本单独立复算（20 个量） | 偏差 **0** |
| ledger→summary 闭合（独立聚合器，17 字段 ×2 面） | 0 处不符；字节账/判定账/主因码加总全闭合 |
| 源锚回锚（reports 9504 行 → DB 原文 sha256） | **9504/9504 全等**，语料集合恰为 `published AND id≤14353` |
| 逐位复现（钉死语料重跑交付引擎） | **0/9504 行差异**，`ledger_sha256=22d17ad5b143bcc4…` 逐位一致 |
| knowledge 面两跑确定性 | 同 sha，`verify rc=0`；快照 286→346，274/286 仍逐字节相同 |
| 故障注入（对交付 `verify()`） | 7 例：**抓到 5**（T1/T2/T3/T4+root/T4+pg-expected）、**漏 2**（T3b 自洽伪造、T4 reports 未传 `--pg-expected`） |
| 基准表裁判 | `tensor_benchmark_cases WHERE anchor_slug='KBM-CLEAN-W1'` → **0 行** → L4 不可裁 |
| 集成面 | `ke/cli.py`/`ke/api.py`/`ke/api.service` 对 `ke.clean` 引用数 = **0** → L3 未达 |

## 判级依据

- **L2 成立**：真代码（输入→计算→输出），单元验证 14 passed + 1 xfailed，全量工件，且交付账本可**逐位复现**、可**回锚源语料**。
- **L3 未达**：无产品路径调用者。
- **L4 未达**：锚点无基准行（机器裁判缺位）；报告 C1–C4 为总账自定判据。
- **L5 未达**：无科研算例与误差分析。附长报告不改变级别。

## 遗留项（不改变级别，但须修）

| ID | 级别 | 内容 |
|---|---|---|
| F1 | material | 锚点无基准行 → 须补录 `tensor_benchmark_cases` 后方可谈基准验证 |
| F2 | material（**本单已消解**） | 前序 verdict 记"reports 面未 live 复跑" → 本单已逐位复现 |
| F5 | material | C4「矛盾率 0/325」为**自证指标**：判据与 X06 护栏共用同一族正则（140 条 X06 行构造上不可能带结构证据），随附"独立抽检"脚本亦复用同一族正则 → 真实误剔率 **WITHHELD** |
| F6 | material | `verify()` **无源锚**：自洽伪造可通过（T3b），reports 面覆盖闭合需显式 `--pg-expected`（报告给出的复跑命令未传） |
| F7 | minor | 任务标题"9446 篇 published"与 DB 事实（目标时 9499 / 报告时 9514 / 账本 9504）未对账 |
| F8 | minor | knowledge 语料 286→346 且 12 文件内容已改，原快照仅 274 行仍成立 |
| F9 | minor | X02 空壳剔除连"指针型报告"一起剔（例 report:11080）→ 报告语料丢链接 |

**未执行的检查（如实标注）**：仓内全量测试未跑（交付报告自认 6 项既有失败：计数漂移 369 vs 257）；平台侧是否存在消费该账本的服务未在本仓核实（无产品路径证据）。

**工件**：`runs/m29576-audit/{audit_result.json,audit_log.txt,figure_numbers.json,fig_audit_m15269.png,report_payload.json}`、
`audit/m29576/{verify_m15269.py,make_figure.py,make_report.py,post_report.py}`、`docs/audit_m29576/{audit_report.md,upsert_verdict.py}`、
原始工件取回：`audit/m29576/refs/runs/cleaning-w1/**`（`git show 535b295:...`）。

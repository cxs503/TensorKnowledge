# KBM-CLEAN-W1 · 清洗分类账（scope=knowledge）

- 账本版本：`clean-w1/v1`
- 语料单元数：**346**（全量枚举，无抽样）
- 判定：kept 308 / repaired 36 / excluded 2
- 字节：in 20635549 → out 20634253（剔除 62，规范化缩水 1234）
- 保留率：按条数 0.9942，按字节 0.9999
- ledger_sha256：`d70a4da9a50eeaabaad8cca3240742631663507fbd75c57e81b6a12aa4a08c12`
- snapshot_digest：`10a187d4dd6a0cb44092e4e69566638274c254d89624ebb8b2078f4e876e0f76`

## 剔除分类账（按理由码）

| reason_code | 条数 | 说明 |
|---|---|---|
| X01_non_utf8 | 1 | 文本不可按 UTF-8 解码（非文本二进制资产或损坏编码） |
| X02_empty_or_stub | 1 | 去壳后有效正文 < 阈值（空壳/占位文件） |

## 修复动作

| repair_code | 条数 | 说明 |
|---|---|---|
| R03_trailing_ws | 8 | 逐行去除行尾空白 |
| R05_blank_collapse | 34 | ≥3 连续空行折叠为 1 空行 |

## 警示（不剔除）

- 无

## 复算方式

```bash
python -m ke.clean verify --out <本目录> --scope knowledge [--root knowledge]
```

`verify` 从 ledger.jsonl 重新聚合全部数字并与 summary.json 逐项比对；任一不等即非零退出。

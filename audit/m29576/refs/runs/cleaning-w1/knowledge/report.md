# KBM-CLEAN-W1 · 清洗分类账（scope=knowledge）

- 账本版本：`clean-w1/v1`
- 语料单元数：**286**（全量枚举，无抽样）
- 判定：kept 249 / repaired 35 / excluded 2
- 字节：in 19375759 → out 19374471（剔除 62，规范化缩水 1226）
- 保留率：按条数 0.9930，按字节 0.9999
- ledger_sha256：`432f5c1d55ffef67bd1a4b821d192dfb14db605cbfedc82a8fd3cbc3b2b6e7f0`
- snapshot_digest：`215e45a0e756453c08d7b540da9a3edab670aa6ca81571a8cf2177128824feb0`

## 剔除分类账（按理由码）

| reason_code | 条数 | 说明 |
|---|---|---|
| X01_non_utf8 | 1 | 文本不可按 UTF-8 解码（非文本二进制资产或损坏编码） |
| X02_empty_or_stub | 1 | 去壳后有效正文 < 阈值（空壳/占位文件） |

## 修复动作

| repair_code | 条数 | 说明 |
|---|---|---|
| R03_trailing_ws | 8 | 逐行去除行尾空白 |
| R05_blank_collapse | 33 | ≥3 连续空行折叠为 1 空行 |

## 警示（不剔除）

- 无

## 复算方式

```bash
python -m ke.clean verify --out <本目录> --scope knowledge [--root knowledge]
```

`verify` 从 ledger.jsonl 重新聚合全部数字并与 summary.json 逐项比对；任一不等即非零退出。

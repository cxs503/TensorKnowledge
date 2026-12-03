# KBM-CLEAN-W1 · 清洗分类账（scope=reports）

- 账本版本：`clean-w1/v1`
- 语料单元数：**15359**（全量枚举，无抽样）
- 判定：kept 12374 / repaired 2474 / excluded 511
- 字节：in 146072515 → out 144510345（剔除 1549763，规范化缩水 12407）
- 保留率：按条数 0.9667，按字节 0.9893
- ledger_sha256：`0a2959ef234746a8366306e364ce1f3bd4ceaeb3d32c8bef87a4428a7dc96dba`
- snapshot_digest：`14384bb3d3c3fb65f5e50eacf3e9d7c2075756e51b8eccd685c74f6658f44e65`

## 剔除分类账（按理由码）

| reason_code | 条数 | 说明 |
|---|---|---|
| X02_empty_or_stub | 223 | 去壳后有效正文 < 阈值（空壳/占位文件） |
| X03_duplicate | 110 | 内容 sha256 与更早的规范条目相同（冗余副本） |
| X06_process_log | 178 | 运营/流程日志型文本：流程词命中且知识标记族 < 阈值 |

## 修复动作

| repair_code | 条数 | 说明 |
|---|---|---|
| R03_trailing_ws | 1038 | 逐行去除行尾空白 |
| R04_unicode_nfc | 31 | Unicode NFC 规范化 |
| R05_blank_collapse | 1524 | ≥3 连续空行折叠为 1 空行 |

## 警示（不剔除）

- `W01_claims_without_artifact_refs`：776

## 复算方式

```bash
python -m ke.clean verify --out <本目录> --scope reports [--root knowledge]
```

`verify` 从 ledger.jsonl 重新聚合全部数字并与 summary.json 逐项比对；任一不等即非零退出。

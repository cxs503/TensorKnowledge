# KBM-CLEAN-W1 · 清洗分类账（scope=reports）

- 账本版本：`clean-w1/v1`
- 语料单元数：**9504**（全量枚举，无抽样）
- 判定：kept 7225 / repaired 1891 / excluded 388
- 字节：in 88717319 → out 87609351（剔除 1097752，规范化缩水 10216）
- 保留率：按条数 0.9592，按字节 0.9875
- ledger_sha256：`22d17ad5b143bcc4cc37593c1104a8e572629899f0b1f439af42448c4769bbb5`
- snapshot_digest：`e59c8c957459fb007f74186fcade03c2f49bf151a9166cb556be927f0b6bda55`

## 剔除分类账（按理由码）

| reason_code | 条数 | 说明 |
|---|---|---|
| X02_empty_or_stub | 185 | 去壳后有效正文 < 阈值（空壳/占位文件） |
| X03_duplicate | 63 | 内容 sha256 与更早的规范条目相同（冗余副本） |
| X06_process_log | 140 | 运营/流程日志型文本：流程词命中且知识标记族 < 阈值 |

## 修复动作

| repair_code | 条数 | 说明 |
|---|---|---|
| R03_trailing_ws | 829 | 逐行去除行尾空白 |
| R04_unicode_nfc | 29 | Unicode NFC 规范化 |
| R05_blank_collapse | 1137 | ≥3 连续空行折叠为 1 空行 |

## 警示（不剔除）

- `W01_claims_without_artifact_refs`：611

## 复算方式

```bash
python -m ke.clean verify --out <本目录> --scope reports [--root knowledge]
```

`verify` 从 ledger.jsonl 重新聚合全部数字并与 summary.json 逐项比对；任一不等即非零退出。

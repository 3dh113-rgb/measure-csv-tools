# measure-csv-tools

Python CLI to compare two measurement / inspection CSV files: row counts, missing keys, and numeric delta summaries.

对比两份测量/检验 CSV：行数、缺失键、数值偏差摘要的 Python 命令行工具。

## What it does / 做什么

Given a shared key column (default `part_id`):

- Count rows in each file
- List keys only in A or only in B
- For chosen numeric columns, on shared keys: min / max / mean absolute delta, plus mean signed `(b - a)`

给定共用键列（默认 `part_id`）：

- 统计两文件行数
- 列出仅在 A 或仅在 B 的键
- 对选定数值列，在共有键上给出绝对偏差的最小/最大/均值，以及有符号均值 `(b - a)`

## Synthetic examples / 合成示例

`examples/baseline.csv` and `examples/recheck.csv` use fake part IDs (`part-001`, …). They are **not** production measurements.

`examples/` 下为虚构件号，**不是**真实产线数据。

## Requirements / 依赖

Python 3.9+ (stdlib only).

## Usage / 用法

```bash
python3 measure_csv_tools.py examples/baseline.csv examples/recheck.csv
python3 measure_csv_tools.py examples/baseline.csv examples/recheck.csv \
  --key part_id --columns length_mm diameter_mm
```

## Tests / 测试

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT © 2026 Steven Yu

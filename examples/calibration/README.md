# Confusion matrices · 合成数据教学示例

[draw.io](figure.drawio?raw=true) · [PDF](figure.pdf) · [SVG](figure.svg) · [PNG](figure.png)

The [counts](data.csv) are synthetic and illustrate row normalization. They carry no experimental claim. The original exports, mapping and recipe are preserved together. For v0.7.1, use the [build command](../../docs/setup.md#rebuild-the-examples) in place of the legacy command in the recipe header.

[build.py](build.py) keeps the counts and keys, then adds the actual class, predicted class and percentage as `row`, `col` and `value` in `out-calibration/input/data.csv`. Every denominator uses the same stage and actual class. The original recipe computes percentages independently. The exporter checks both panels against this table and writes new files to `out-calibration/result/`.

本示例只用合成计数说明行归一化，不能作为实验结果。原图、映射和脚本保留原版。使用 v0.7.1 时，请按[复现说明](../../docs/setup.md#rebuild-the-examples)运行 `build.py`。它按阶段和真实类别计算分母，保留原始计数和标识，补全校验所需的行、列和百分比，另存新表和导出文件。

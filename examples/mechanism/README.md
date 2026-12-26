# One step of non-maximum suppression

The [drawing](../../skills/academic-figures/assets/standards/concept.png) uses an illustrative example to explain a decision. The rectangles and scores are teaching inputs. They carry no claims about detector performance. Change the threshold or the highest score in [draw.js](draw.js) to check how the overlap and selected candidates change.

从仓库根目录运行。使用已安装绘图依赖的 Python，在本地新建空输入目录，输出目录应尚不存在。本图用可复算的示意框和分数解释一次筛选，不能作为实测结论。调整阈值或最高分，核对参照框、交并比和结果能否一起改变。

Run from the repository root using the Python environment with the drawing tools installed. Choose a new output directory for each run.

~~~sh
python -c "from pathlib import Path; Path('input-empty').mkdir()"
python -B -X utf8 skills/academic-figures/scripts/framework.py examples/mechanism/draw.js input-empty example-nms-v1 182
~~~

Compare figure.png with the bundled example at 182 mm. Inspect the editable objects in figure.pptx and the text and route warnings in review.json.

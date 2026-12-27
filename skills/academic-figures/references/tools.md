> 新绘机制和框架时先用[制图与看图流程](studio.md)完成逐稿查看与成组检查。此页的 framework.py 用于底层导出、已有稿件修改或复绘。

# 工具与验收证据

使用 Python 3.10+。在副本或新目录工作。全套环境用 `python scripts/setup_tools.py` 建立，再用 `python scripts/doctor.py --python` 查询独立环境的 Python 路径。后文 python 指查到的解释器，所需模块已安装时可以直接复用。脚本相对 Skill 根。按所需功能安装到获准的独立环境，无须为只读审图改动全局软件。

|目的|命令和解释|
|---|---|
|环境|运行 `python scripts/doctor.py`。矢量通道使用 quickjs、defusedxml、PyMuPDF、Pillow、NumPy、Node 与可解析的 playwright。用 AF_CHROME 指向现有无头 Chromium 或使用 Playwright 的默认安装。没有字体时说明替代后重查。|
|组件与检索|见[素材说明](library.md)。只在选用后带上对应授权和来源。|
|矢量与数据|运行 `python scripts/compose.py draw.js input out 130`。依次为绘图脚本、含 UTF-8 CSV 或真实 frame.png 的目录、新输出目录及印宽 mm。使用图标时在末尾追加允许使用的素材编号。脚本在无系统接口的 QuickJS 中使用基础函数，由独立无头排版程序导出。保留脚本、原表及 mapping.json。|
|印宽|运行 `python scripts/proof.py paper.pdf out/proof 89 --page 2`。保留实际目标宽的彩色、灰度和缩略色觉模拟、有效字号、线宽和图像分辨率。有效值随字体替代、复用对象和裁框变化。嵌入字体另查 pdffonts，图上复查所有警告。|
|保护范围|对 PPTX 运行 `python scripts/scope.py old.pptx new.pptx --pages 2` 检查真实页序、递归依赖与非目标部件。对同分辨率页面运行 `python scripts/scope.py old.png new.png --rect 10 20 50 65`，矩形右、下边界排除，可重复。未授权差异退出 1，关系异常或额外部件须逐一查明。像素比较不识别对象，需另查框内未授权属性、共享资源、字体及母版。|

## draw.io 导出

`compose.py`、`framework.py` 和 `studio.py draw` 自动从同次生成的 SVG 导出 `figure.drawio`，无需安装 draw.io。已有项目 SVG 可用 `python scripts/drawio.py out/figure.svg another.drawio` 单独转换，也可向 `editable.py` 传入同样的两个路径。输出文件必须尚不存在。

- 打开文件后可直接编辑文字、基本图形、折线和分组。项目公式的上下标保留在同一标签中。箭头两端精确匹配同组内两个唯一的边中点时会连接到图形，其他端点可手工连接。
- 曲线和复合路径使用 draw.io 自定义矢量形状。素材库图标和内嵌 PNG 各保留为一个图片对象。请在目标编辑器复查字体与连线，印宽以 PDF 为准。
- 遇到不支持的 SVG 特性，单独转换以非零状态退出。常规构建保留其他格式，在 `mapping.json` 中记录 `drawio_error`。成功时文件摘要写入 `outputs`。对归档稿件的手工编辑应另存副本，数据图的数值变更请从源表重新生成并核查。

## 框架图一套源文件

新绘方法图或示意图在脚本开头声明画布后用 `AF.paper()`，按 studio 的 draw 与 finish 执行交付检查。独立复绘和开发时可另用 `python scripts/framework.py draw.js input out 182 --check-style`。复现旧稿或保护已有排版时沿用原脚本，不加检查开关。参数同 compose.py，input 可为本次新建空目录。可按需使用[结构组件](structure.md)。只给受限工具时通过其 render 运行同一脚本。输出目录必须不存在。原生转换也可独立运行 `python scripts/editable.py out/figure.svg another.pptx`。只处理自己生成且可信的静态 SVG。

为保留原生文字和图形，优先使用 vector.js 的基本形状、独立单行 text、group 和简单路径。混排只支持 [AF.paper 生成的扁平 tspan](structure.md)，PPTX 中映射为同一文本框内的可编辑字符。填色用 #RRGGBB，虚线用 line 的 dash。避免 CSS、滤镜、透明度、任意嵌套文字、嵌套 SVG、弧命令和复杂变换。画布宽高均须在 25.4–1422.4 mm。复杂图标可能只保留 SVG，此时需改用自绘图元或按 native.md 另制可编辑层。只在所需格式实存且可重开后宣称交付。

查 review.json 中 native 或 native_error、字号与线宽、越界、文字对、直线穿字。穿字提示给出文字、组名、画布中心坐标与图元类型，可能包含预期叠加，也可能漏掉斜线、曲线、遮挡和语义错误。预检辅助查找，需看真实导出。PPTX 与 PDF 从同一 SVG 派生，PDF 不代表演示软件中的渲染。

### 逐项处理排版与连线提醒

- `review.json` 的 `typography` 给出原生文字对象数、分层字号、上下标数量与异常。检查同级字号、字色、字体、混排字符的斜体及基线，并在 PDF 查非黑文字和可能的字体替换。用 `missing-role` 定位旧式或自定义输出，用 `use-inline-math` 定位可能混作普通字的公式。工具无法由单个字母判断其物理含义。单独查公式内数字、图形拼成的符号、上下标和字体替换。SVG 上下标为基准字号的 75%。因实测 LibreOffice 会把带基线偏移的文字缩为约 58%，PPTX 转换器对这些字符按 75/58 补偿名义字号并反向调整偏移。按重开后的实际显示核对，其他软件可能不同。7 pt 以下的原始预警含上下标，按字符复核。
- `routes` 只覆盖 `arrow` 和 `AF.route` 等记录的路径，含无头主干。`warnings` 按从 1 开始的路径号、组名和组内坐标列出折返、同轴绕行、非直角折点、多于两折或末段过短等情况。`review` 列出已标明用途的必要旁路，核对绕行原因和真实接入点。检查 `mapping.json` 的原始点序。普通直角单折也要看能否直连。对手绘线、曲线、变换组、交叉、截断和遮挡必须另看渲染图。无记录不代表没有折点。
- `--check-style` 遇到排版异常、走线警告或[疑似分隔线](studio.md#分隔线检查)会在保存草稿后返回非零。看完整记录，按问题修改后导出到新目录。受限编辑器检查 `render` 返回的摘要，未提供分隔线检查时逐条看图。按用户指定的不同规范或必要的例外保留时说明原因。检查通过仍要核字号可读性、边界、箭头、实际图意与编辑性。

## 绘图脚本接口

在 draw.js 声明 `const W=840,H=420` 等自选画布。输入 `widthMM` 为成品毫米宽。`tables["data.csv"]` 或 `rows` 是字符串字段数组。空串与 NA 不自动转零。用数组方法按记录键计算统计量，调用 `bind(id,keys,value,xy)` 保存来源、结果和坐标，配合 `group("唯一标识",()=>{...})` 创建可编辑分组。SVG 元素、路径、中心文字等见同目录上一级的 scripts/vector.js。自定义 `raw` 仅放静态 SVG。白底、字形、线和箭头要实看。容器只核几何、路径和渲染，数值正确性仍需独立复算。PDF 若色块或虚线导出异常，换渲染器后从原 SVG 重出，不能把整页转为位图。

PPTX 交付使用 python-pptx 或可用的原生制作工具。以用户指定画布、形状、可编辑文字、连接和逻辑分组制作。避免整图嵌入替代原生。改后在获准环境打开副本并导出，再做保护检查。SVG 与可编辑 PPTX 的对象编辑能力不同，按交付约定选择，不作无损互转承诺。

## 直接使用

- 从头画原生 PPTX 或只改指定形状的纯色，见[毫米画布与局改接口](native.md)。Python 环境需要 python-pptx。导出器和源对象的检查分开。
- 有核定表时见[折线、区间、散点与热图](charts.md)。没有完整数值就先解决证据缺口。既有绘图代码可沿用，只需接入适用的印宽检查。
- Python 检索与 [SVG 组件](library.md)使用标准库。可用 `python -m pip install python-pptx quickjs-ng defusedxml PyMuPDF Pillow numpy` 在获准的独立环境安装所需子集。对原生 PPTX 包与像素检查使用 defusedxml、Pillow、NumPy。需解析近期 PyMuPDF 的 pymupdf 模块。无 QuickJS 时可以 Python 生成矢量源，交付前在可信环境完成导出。
- Node 导出用 `require("playwright")`。在独立工具目录安装 `npm install playwright` 后，可将 NODE_PATH 指向该目录的 node_modules。用已有 AF_CHROME 或在授权环境准备相应 Chromium。命令中的路径始终按真实目录替换，避免把新文件写入 Skill 包。
- 真实截图通过 frame(x,y,w,h) 等比例嵌入本次输入的 frame.png。图标按目录编号调用，如 `icon("1000",x,y,w,h)`，并在命令末尾列出该编号。`045` 等编号须保留前导零。只传入已获准使用的素材。输入不含无关数据。只运行可信代码，不把本地绘图工具当作处理不受信任文件的安全边界。
- proof.py 的 out 是**不含扩展名的文件名前缀**。检查 PDF 二次渲染后，读同名前缀的 -proof.json，逐一核对小字、细线和位图。文字转路径后可能没有可提取字号。色觉模拟只帮助发现风险，不能替代实际打印。

## 排查相邻文字

保留 text_pairs_to_review 和 mapping.json 原始矩形相交记录。框架图可另查 review.json 的 glyph_pairs。每项为状态、前一个标签、后一个标签、后一个标签中心横纵坐标和组名。用相同浏览器按 5 倍 CSS 尺度在透明底上分别绘制可能相交的简单文本。像素透明通道至少 96/255 时计为笔画，中心相距不超过 3 个采样点提示贴近。仅对初筛命中的文本对作此辅助检查。图块过大、带子节点、组合过多或渲染不可用时手动检查原提示。旋转、替换字体、公式基线与原生排版仍需另看。肉眼误读即使提示为空也须调整。真实实测图的数据点和坐标禁止为了消除提示而移动。

---
name: academic-figures
description: 从论文、公式、授权数据或已有图稿自主绘制、局改和审核学术插图。用于完整方法框架图、系统架构和部署图、论文核心机制与局部原理示意图、可复现实验结果图、混合图和真实界面编排。支持可编辑 PPTX 和 draw.io（.drawio）、SVG、矢量 PDF 和印宽核查。Use for academic figures, system diagrams, worked visual explanations, data plots and print review. 仅改图题、普通幻灯片美化或只计算统计量时不触发。
metadata:
  version: "0.8.0"
---

# 先定读图问题，再选指南和样张

先核用户指定版本、用途、语言、尺寸、交付格式与修改范围。只审图或只要提示词时给意见或提示词，不改文件。局改先锁定底稿、页序、可改属性和保留区，读[改图判断](references/decisions.md)和[范围保护](references/review.md)，只交版本化副本。新绘按[构图](references/design.md)形成简短方案，默认交方案等确认。用户要求直接绘制、交成品或自主完成时，内部核对方案后连续做到成图、复看、修订和交付。

**用留白和对齐分组，默认不画装饰性横竖分隔线，浅色和虚线也一样。** 保留传达图意的线。按[图形与分区](references/profiles.md#图形与分区)逐条核对方法图的 `dividers`，删除装饰线后重绘，保留的语义线按[验收流程](references/studio.md#分隔线检查)逐条说明用途。

## 直接出图的默认入口

整篇论文的新机制图、框架图和独立局部示意，按下表分流后先读[制图与看图流程](references/studio.md)，使用随包的 `scripts/studio.py` 从 start、plan、draw 到 finish。用图像查看工具实际看本图种样张和每轮校样，在工作区留下和版本对应的观察。方法图与实验结果图的入口分开。新绘整篇方法图避免只运行底层 framework.py。若环境不能使用脚本或看图，执行同等可用步骤，标明未核项，不宣称已经过完整检查。

同篇多图先定共用对象与条件。每幅图独立选最大视觉区域和读序、写独立画面源码、单独看图。宿主支持独立工作区时用[分图和合并](references/studio.md#可选的分图工作区与图片回传)隔离各图，仅传获准原文、技能、本图任务及冻结的角色与算例条件。相互分工以问题为界，保留对象身份，禁止用同一个页面函数批量拼出主体。单一会话分图完成后再合看。样张用来学习图形推理与信息密度，勿复制具体内容。

## 按用途分流

对每张图或独立图层，先写下读者看完应能回答的问题和一种容易产生的误读。根据请求、图题、相邻正文、公式与数据定义判定，再读对应专项。一次只看本图种的样张。输入整篇论文、版面格式、是否有数字或条形都不能单独决定图种。

|读图问题|路线与首读|首稿应看得见什么|
|---|---|---|
|对象经过哪些部件到达输出？|**framework**　读[整体框架](references/framework.md)和[方法图画法](references/method.md)及其样张|沿一个实例追踪入口、关键变换、跨阶段产物和实际用途。让分支、共享关系、接收端及结果逐项对得上|
|哪一步改变了结果，为什么？|**concept**　读[机制示意](references/concept.md)。整篇原理读[方法图画法](references/method.md)及其样张，点名单步读[单步指南](references/single-operation.md)及其样张|整篇原理沿同一实例演示关键操作、可核的中间态和最终应用产物。用户明确指定单步时限定到该步|
|记录支持多大的差异或怎样的分布？|**evidence**　读[证据图](references/evidence.md)和[数据绘图](references/charts.md)，核实数据及用户指定的同类图|由代码按稳定记录键生成的可比较量、单位、刻度和缺失标记。禁止估图补数、手调实测点或生成式绘制|

- **mixed**　多图按张分工。混合图逐层判定，分别读所需专项。先固定可复算的数据层，再按稳定键放可编辑标注。框架中的局部放大要指回同一对象，分图能独立读懂。真实界面按[截图要求](references/evidence.md)保留同一状态，不能用截图证明性能。
- **unknown**　回查图注与上下文。实测曲线即使嵌在示意场景中仍按证据图处理。解释规则的假设分数条只属机制图。只有关键用途仍无法分辨且影响交付时再请用户选择。缺数据就说明缺项，先完成有依据的部分。
- 可用 `python scripts/intent.py "简短制图请求"` 或标准输入取得上述五种建议。它只识别常见中英文表述，结合原文和实际证据复判。受限工具没有此命令时直接按表判定。`scripts/routing.py` 只检查走线。

## 从整篇论文直接画方法图

[框架](references/framework.md)和[核心机制](references/concept.md)各走自己的入口，共用[从原文到成图](references/method.md)和本图种的样张。新绘这两类整篇方法图时，先读对应入口、共同画法、[改图经验](references/workshop.md)、[结构组件](references/structure.md)与[局部图元](references/instruments.md)。对照样张的层级、画面利用和对象演变，不复用它的论文内容。首选图形展示关键变换，在全图跟住同一条样例，核清各阶段实际传递的对象。把复杂方法的主贡献画得比外围步骤更具体。让入口和出口能辨认研究对象，把实例直接嵌入各阶段。只讲一个局部时沿用单步范围。

## 同篇只定一次角色

开始同篇组图或收到已有样式时，先读[论文级样式](references/paper-style.md)。在各图拆开绘制前定好角色、名称、颜色、轮廓或标记，以及哪些图确实使用同一样本。按用户和模板、已审定稿、原文、默认规范的次序取舍。同例时从相同条件出发，由 studio 的 example 自动绑定共享条件并从 sharedExample 派生内容。独立脚本按需用 `AF.example` 记录缩例参数。用 `AF.checkPaths` 检查关键汇合处的各路直达箭头，未登记的连线另行目视。同一对象的线型、标记方向和图例一起复用。点线图元用 AF.roleMark 和 AF.roleLine。各图只读同一份输入 `paper-style.json`，独立会话也按相同角色键绘制。区分背景、对象身份、局部状态和数值色阶。单独新绘一张且无共享约定时可直接采用对应指南。

## 制作与核验

1. 只用本次允许的材料。按[印宽与样式](references/profiles.md)和[工具](references/tools.md)制作。框架和机制图可用[结构组件](references/structure.md)、[局部图元](references/instruments.md)或[原生对象](references/native.md)。需查特定画法时看[构图实例](references/recipes.md)、[运算依赖](references/mechanisms.md)、[素材](references/library.md)或[改图经验](references/workshop.md)。需要用图标标识实体时，可按主题或名称检索[离线素材库](assets/index.html)中的 1,198 件 SVG。核对语义、印宽和[逐件许可](ARTWORK.md)后再嵌入，随稿保留署名。共享工具不改变已选图种。
2. 新 JS 方法图和示意图在声明 `W,H` 后先调用 `AF.paper()`。同级同字号，中文微软雅黑，普通英文与数字 Arial，公式 Times New Roman，变量斜体，上下标用可编辑字符格式。文字、数字、公式和符号默认纯黑。先安排对应对象与端口，再连短线。用户指定样式和保护区优先。
3. **实验结果图禁止 AI 生成。** 只可编写、运行、复核从真实记录或已核验原表读取数据的绘图代码。不得把测量值、点位或曲线写死在绘图脚本里，不用图片模型、手工描摹或示意数值代替实验。先对照用户指定的同类实验图，继承其图形、字体、轴框、网格、线标、图例、分图布局。尺度、单位与点位取自当前数据。内置数据绘图用 `plots.series` 或 `plots.heat`，渲染后运行 `python scripts/evidence.py input figure-v1` 逐条核验。换用外部绘图脚本时独立复核同等项目。
4. 保留首稿和后续渲染。按[成品复核](references/review.md)先看缩图，再看实际印宽、灰度及最密局部。读导出报告中的排版、走线、数据或角色异常，逐项解决或说明。框架从产物逆查各输入，机制换一个条件重算并确认仍可辨认本论文的贡献，证据独立核源键、分母和点值。首稿讲错问题时先重排。图组再按[论文级样式](references/paper-style.md)核对文件摘要与角色，目视检查同一实体的方向、位置、图例和标记。缺少绑定或检查能力时明确列为未核。
5. 用户需要 draw.io 时，交付同次构建的 `figure.drawio`。已有 SVG 可按[导出说明](references/tools.md#drawio-导出)单独转换。检查文件和 `drawio_error`，转换失败时说明原因。
6. 按约定交同名可编辑源、单页矢量 PDF 和由该 PDF 渲染的 PNG，另附来源、复现方法、实际尺寸和未核项。保留用户原稿及同期修改。替换原图、写回论文、安装和公开分发各按授权范围执行。

Follow the manuscript’s language and target width. All paths are relative to this skill. For new method diagrams follow references/studio.md and open both the reference and the proof images for each requested kind. Use the interpreter printed by `python scripts/doctor.py --python` when available. Keep outputs in the task folder. In a restricted editor, use the selected guide’s attached sample and available rendering tools. Use spacing and alignment instead of decorative horizontal or vertical rules. Review each flagged line in the proof, redraw without decoration and document the meaning of each retained candidate in `divider_reasons`. Inspect the actual image before delivery.

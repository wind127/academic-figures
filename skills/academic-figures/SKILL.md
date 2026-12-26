---
name: academic-figures
description: 从整篇论文自主生成整体方法框架图，或从论文正文、公式、数据或已有图稿设计、新绘、局部修改和审核学术插图。适用于中文学位论文和英文论文的框架图、机制图、流程拓扑、系统部署、实验数据图及真实截图编排，支持可编辑 PPTX、SVG、矢量 PDF 和目标印宽核查。Use for academic diagrams, paper figures, editable PowerPoint methods, reproducible plots from CSV, figure revisions and print-width review. 仅改图题、普通幻灯片美化或只计算统计量时不触发。
---

# 用图讲清论文中的关键变化

先读用户指定版本的图题、引图段、相关公式或数据定义，以及出版尺寸和授权范围。把**读者应能从图中指出的一处变化**写成一句话。再明确一种最容易产生的误读。用这两句选择图形和核对成品。

Follow the user’s language and the manuscript’s labels. For English requests, read the linked design notes as needed and produce English copy. Follow the venue's actual column width. If the drawing environment was set up, use the interpreter printed by `python scripts/doctor.py --python` from this skill directory. Never write generated figures into the installed skill.

## 从整篇论文直接画方法图

用户提供论文并要求画出整体方法、机制框架或系统架构时，先读[从原文到框架成图](references/framework.md)、[改图经验](references/workshop.md)和[结构组件接口](references/structure.md)。若包内有 references/instruments.md，同时读其接口。若有 assets/standards/plate.png，画前必须打开这张内置风格样张，受限环境通过读取框架指南随附查看。对照样张的层级、画面利用和对象演变自查，不复用其论文内容。明确要求画出成品时，独立完成论文理解、构图、绘制、读图、修订和导出。遵守明确的先看方案、仅审阅、格式与语言要求。首选图形展示关键变换，在全图跟住同一条样例，核清各阶段实际传递的对象。把复杂方法的主贡献画得比外围步骤更具体。保留可改源和初次渲染，检查最终成图，勿停在流程文字或自动检测结果。

**新绘方法、原理与系统图**先读[印宽、文字与走线](references/profiles.md)。除非用户或模板另有要求，中文用微软雅黑，英文缩写、单位和普通数字用 Arial，公式及式内数字用 Times New Roman，变量斜体，数字和运算符正体。上下标用可编辑字符格式。同级同字号，文字、数字、公式和数学符号统一纯黑。颜色只编码图形和连线。内置样张只示范图意、层次和密度，不沿用其字色。保留用户指定的底稿、保护区及专用规范。

新图用 JS 时，在声明 `W,H` 后、绘图前调用一次 `AF.paper()`，混排公式和字号角色按[接口示例](references/structure.md)写。自然分区用 `AF.panel`，每区按实际对象分配空间。先对齐端口再连短直箭头，能直连就不折，必要转折用最少的直角，残差与反馈单独留道。交付前检查 `review.json` 的 `typography` 和 `routes`，逐项解决或说明例外。受限环境同样执行，不依赖工作区另有说明。

局改、审图、机制与系统图也先用[改图经验](references/workshop.md)定位症状及对应验收。对照已有规范，图上看得见、文中查得到、输出能复改三项分别检查。

## 按请求行动

- **新绘**　按[构图](references/design.md)提出简短方案，写明主问题、输入和关键操作、分支或对照、布局取舍、证据、印宽与交付格式。默认提交方案后等确认。用户要求直接画、交成品或自主完成时，内部核对方案后连续做到出图、复看、修订和交付。缺少关键数据时保留有依据的部分，列出缺口。
- **局改**　先读[改图判断](references/decisions.md)和[范围保护](references/review.md)。锁定底稿、页序、对象、只许改变的属性和保留区。按用户指定回退或跨版取件。记录已满足项，保留同期修改，只交版本化副本和必要差异。
- **只审图**　看实际印宽的原图，先独立复述，再查输入，按[复核](references/review.md)给位置、问题、影响、改法与核验办法。只要提示词就给可执行提示词。两者均不改文件。

## 选择绘法

|内容|先做什么|
|---|---|
|组织结构、场景、分组、算法、模型、拓扑与系统|按[图意选择画法](references/recipes.md)，涉及运算时核[依赖和算例](references/mechanisms.md)。原生可编辑图优先用[原生对象工具](references/native.md)。需要代码控制路径或跨平台矢量编辑可用 SVG。|
|分布、趋势、性能、误差、热图和案例数据|读[证据图](references/evidence.md)。只用代码读取已核实数据，保留来源和复算方法。禁止生成式绘制、估读补数或手调数据点。|
|混合图与界面|逐层按上述规则处理。截取一个真实完整状态，标注另放。没有原件时不伪造。|

按[印宽与样式](references/profiles.md)确定版面。实体需要辨认时按[素材指南](references/library.md)先查本地候选，操作和数值优先直接画。读[工具说明](references/tools.md)选择制作与导出方式。所有路径相对本 Skill，输出另存当前任务目录。项目已有底稿与规范时，按其要求处理版本、授权和入稿。

## 自主成图时主动消除返工

1. 画出一条从输入到结果的完整路径，再补齐其他必要路径。用[改图判断](references/decisions.md)检查单调、重复、归属不明和绕线。先调对象位置再画箭头。每个新增图形须能回答一个具体问题。
2. 首稿另存并渲染。按[成品复核](references/review.md)从输出逆推来源、从输入正向还原、横向比较同类对象。对照事实、最终印宽、灰度和颜色辨识度修订。每轮保留上个可用版本。达到读图目标且无实质缺陷就停。连续两次局改仍误读时重选结构，受限处明示。
3. 按约定交同名可编辑源、单页矢量 PDF、由该 PDF 导出的 PNG。数据图另交代码、来源定位和复现命令。说明尺寸、核验环境、未验证项和局部位图。论文写回、替换原图、安装、公开分发均分别遵守授权。

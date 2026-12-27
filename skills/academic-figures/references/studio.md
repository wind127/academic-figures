# 新方法图的看图、绘制和验收

在技能目录运行以下命令。把 `python` 换成 `python scripts/doctor.py --python` 打印的解释器，工作区用自己的可写路径。受限环境提供运行已安装脚本的工具时，直接传脚本相对路径和参数。每篇一个全新目录。文中以 `work` 为例。下文的记录存入工作区，不写入图内。单图只保留所需图种。

## 1　查看基准和原文

```sh
python scripts/studio.py start work concept framework
```

可只给 `concept` 或 `framework`。明确要求局部算子则用 `step`。导出支持 50–400 mm。已知印宽追加 `--width 182`，单位为 mm。打开输出列出的 **work/图种-guide.png** 图像，用看图工具直接看画面。页脚的六位 PROOF 码与这一张查看页绑定，用来避免把文件存在当成已经看图。只在校样上有页脚。无法看图时不猜码，说明限制。

读本图种的指南、[排版](profiles.md)、[结构组件](structure.md)，结合论文方法、原图、公式和必要附录核准一个有辨识度的具体实例。优先原文的实例，合理缩例标“示意”。对照两种读序和构图再决定。例如，机制可以把同一对象在几种条件下的变化放在同一场景中，框架沿一条主路径展开多个接口。两图不共享页面、边框模板、容器坐标或大段解释。

写 `work/plan.json`，下列文字为字段说明，按论文填入自己的内容。运行 `python scripts/studio.py plan work`，它会检查查看页回执和分工，再生成只读样式并打印颜色。

```json
{
  "paper":"short-paper-key",
  "roles":{"source":"输入对象","target":"目标对象"},
  "example":{"items":5,"order":"abcde"},
  "concept":{"proof":"六位码","lesson":"从画面指认一处改变判断的细节","question":"本图的核心问题","layout":"主体、最大局部和变化如何对齐","alternative":"另一个可行排法","reason":"为什么原排法解释更直接","source":"方法章节、图号或公式及条件"},
  "framework":{"proof":"另一张的六位码","lesson":"样张哪项物体如何跨过接口","question":"整体依赖和输出的问题","layout":"主轴、跨区接口及汇合位置","alternative":"另一种读序","reason":"主路如何减轻回读","source":"阶段、输入和产物出处"}
}
```

只保留实际存在的条件。roles 的键取短英文，值取互异的短名称，建议 2–5 个贯穿实例的对象。单张可省略 roles。已有指定样式可在 plan 前把对应的 paper-style.json 放进 work/input，paper 和 roles 需一致。example 用 1–24 个简短标量固定影响算例的条件，比如规模、顺序、方向、预算、单位或索引。不可填真实敏感标识、测量值或绘图指令。**程序把这些值作为只读 sharedExample 对象传进各图脚本**，从中派生图形和计算，不重复声明变量或调用同名 AF.example。两图确实不同例时省去 example 并用 separate 字段说明原因。计划和样式确认后保持不变，改条件需用新工作目录。

## 2　每幅图独立写 JS，分别渲染

使用 [vector.js](../scripts/vector.js) 的 QuickJS 接口，首行定义 `const W=1800,H=1040; AF.paper();`，按内容调整画布。没有文件、网络、DOM 或 require。已有变量名见源码，避免顶层重名。图元按绘制顺序覆盖，背景和跨区主线预留通道。组名全图唯一。分区用 AF.panel，字号按 panel、module、note，避免大标题和说明占据主图。画出有结构的场景、细粒度运算和独特的结果。把核心变化画到放大后也有细节可查。

- 角色绑定示意 `AF.entity('source','src-1',r=>{rect(x,y,w,h,r.fill,r.color,2,5)})`。只在 entity 中用对应色，内部其他线条用黑白、灰或 #172637。带多种颜色的复杂实物按部位分组，实体组不要嵌套。角色只绑定同一含义的图元。分区背景独立。
- 用 `AF.checkPaths({nodes:{a:[x,y,w,h],b:[X,Y,Wb,Hb]},edges:[['a','b']]})` 声明可核的关键直达边。画前按语义列全，不用上游图元的箭头反推预期。跨栏给实际接收端留位置。非直达的空间关系单独目视核查。
- 保留每图可修改的原始 JS。以同一个 work 目录绘制两种图时，分别用独立的源。首张查看后可以接着做另一张。每次绘制自动新建版本，不覆盖旧稿。

```sh
python scripts/studio.py draw work concept concept.js
python scripts/studio.py draw work framework framework.js
```

有图标时先按素材指南查库，通过重复 `--icon 编号` 许可本图使用的图标。

## 3　看成图再修订

每次画完立刻打开返回的 `work/图种-编号/proof.png`。上部为彩色，下部为灰度。按实际尺寸查看同目录 figure.png，放大交接、密集字和有疑问的局部。对比图和样张时先看视觉焦点，再核公式、状态、方向和输出。分别检查哪些关系只能从文字知道，关键条件换掉后哪些可见部分应改变，每个输出端收到哪些对象。看到整幅图像数表或操作清单、主步骤靠长句说明、输入与输出需要猜测对应时，直接重排草稿。不要把排版无报错作为停止理由。

检查 blocked、issues、warnings 及 review.json。阻断项先修复，预警逐项目视。版式偏离时优先恢复组件，只有用户指定样式、出版要求或明确的几何误报可注明 exception。修订时修改自己的源文件再运行同一 draw 命令，追加 `--after 上一次成功渲染的六位码`。失败稿仍保留。不要从注入变量后的归档版 draw.js 再次注入。

### 分隔线检查

`draw` 和 `inspection.json` 的 `dividers` 列出可疑线段的编号、方向、两端坐标和线宽。坐标使用 SVG 的 viewBox 单位。完整记录在 `review.json` 的 `visual.dividers`。可用 `python scripts/dividers.py work/concept-01/figure.svg` 单独复查旧稿。

1. 在校样中找到对应位置，遮住线条再读。仅作排版分隔时，在绘图源码中去掉该线，改用间距和对齐。按上一步重新出图并查看新校样。不要直接改导出文件，也不要给装饰线套上数据或实体标记。
2. 若确有语义，在 `decisions.json` 对应图种内增加 `divider_reasons`。键用所选稿的实际编号，值写出它区分的对象或编码的量。例如 `"divider_reasons":{"rule-0123456789ab":"该线表示水面，样品在其下方才算浸没。"}`。每条候选都要有对应说明。无候选时省略此字段。
3. `finish` 对所选 SVG 重新检查。缺项、多余编号或过短的说明会阻止验收，通用 `exception` 不能代替逐条说明。通过后可在 `approved.json` 对应图种的 `dividers` 和 `reading` 查到线段和理由。

程序按尺寸、两侧内容、连接和标记识别可疑线条，不自动删线。主要检查随包绘图工具生成的直线、直线路径、共线折线和窄长矩形。真实语义由看图者确认。留意短线、拼接线、复杂路径和未纳入检查的图表或实体内部，空列表也要目视核对。实验结果图仍由真实数据与代码绘制，保留轴、刻度、参考线和误差线。

## 4　合看同篇，交付

用所选实际版本和观察结果写 `work/decisions.json`。每种图各一项，单图省去 together。若没有可声明的直达边，补 ports 说明逐项人工核查的关系。程序提示版式相似时先重看，确需沿用时补 distinct 解释分工。角色未共用时核对并补 roles 说明。

```json
{
  "concept":{"edition":"concept-01","proof":"成图码","trace":"从哪里能看到条件改变了结果","countercheck":"改变哪项条件，图中哪项随之变化","visual":"实际看图发现什么、改了什么、余下风险"},
  "framework":{"edition":"framework-01","proof":"成图码","trace":"从最终输出逆向追到关键输入","countercheck":"移掉或交换一个输入会怎样","visual":"说明缩图、灰度、接收端、重叠和预警处理"},
  "together":"两图的具体对象、条件与符号是否相同，哪处只需在一张图展开"
}
```

运行 `python scripts/studio.py finish work`。approved.json 仅记录本次自检和版本选择。交付每个选中版本的可编辑 PPTX、成功导出的 `figure.drawio`、矢量 PDF、SVG、PNG、draw.js，以及对应 input 目录、plan.json、decisions.json 和核验摘要。复现单个归档文件时调用 `python scripts/framework.py work/concept-01/draw.js work/input new-output 182`，沿用原宽和图标编号。无需再次制作样张。技术检查不评判科学正确性与审美。

## 可选的分图工作区与图片回传

普通用户仍然只需提供原文和请求。宿主有无历史子会话和独立挂载能力时，主会话先核对原文、样张和共用条件，完成 plan。对每种图调用一次 [handoff.py](../scripts/handoff.py)。

```sh
python scripts/handoff.py split work concept jobs/concept
python scripts/handoff.py split work framework jobs/framework
```

将各自的子目录单独作为其工作目录交给绘制者，只挂载获准的同一原文、技能和本图工作包。不挂载父目录、其他图稿、历史记录或项目说明。每个子会话先打开本图 guide，再按上文独立 draw、看校样、修订、finish。各自的素材、页坐标、分组代码和草稿限定在本图范围。主会话收到两份结果后打开所选原图，检查分工和共用对象的对应。checks.json 只写上文的 together 和按需的 distinct、roles。合并到新目录，不覆盖父任务。

```sh
python scripts/handoff.py merge work jobs joined checks.json
```

工具宿主可在 start、split 或 draw 成功后调用 `handoff.echo(work, result, send)`，用 `send(relative_name, png_bytes)` 将校验过的图片直接作为工具结果返回给当前绘制者。work 对应本次图片所在的工作目录。只支持文本的终端不会自动看图，仍要用看图工具打开。脚本不调用模型或联网，不能创建宿主会话、清空已有聊天或限制操作系统权限。无独立工作区时按单次请求分图完成，如实记录使用的方式。

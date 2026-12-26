# 用原生 PPTX 对象绘制示意图

在 Skill 根目录导入 [native.py](../scripts/native.py)。使用 Python 3.10+ 和 `python-pptx==1.0.2`。下例只在内存构造一页。把保存路径换成工作目录内的新文件后再取消末行注释。

```python
from scripts.native import Canvas

c = Canvas(90, 32)
c.panel("tray", 2, 2, 86, 28, "选出左上格（示意）")
c.matrix("tiles", 19, 12, 7, [["6995C9", "FFFFFF"], ["FFFFFF", "FFFFFF"]])
c.arrow("pick", [(34, 15.5), (56, 15.5)])
c.shape("tile", 57, 12, 7, 7, fill="6995C9")
c.text("label", 51, 20, 19, 6, "左上格")
# c.save("tray-v1.pptx")
```

用[文字与走线规范](profiles.md)设定字体、同级字号、纯黑字色与箭头端口。`Canvas.text` 是单样式接口。需要变量与说明混排、上下标或自动核查走线时用 [AF.paper 和 framework.py](tools.md)，或在原生文本框内逐段设置字体、斜体及基线并另核。

坐标从左上角向右、向下增加。画布、位置和尺寸用 mm，字号和线宽用 pt。按整页原宽插入时即为设定尺寸。裁边、缩放后按[成品尺寸](profiles.md)重算。PowerPoint 页面每边至少 25.4 mm。

|接口|使用要点|
|---|---|
|`shape(name,x,y,w,h)`|矩形默认白底黑线。可传 `kind=MSO_SHAPE.OVAL` 等 `pptx.enum.shapes` 枚举。`fill` 和 `stroke` 用六位 RGB，传 `None` 取消。|
|`text(name,x,y,w,h,value)`|居中 8 pt，默认 Arial 和微软雅黑。用 `size`、`font`、`italic`、`bold` 设置单一文字样式。用换行符手动分行。|
|`panel(name,x,y,w,h,title)`|生成同组的虚线外框、9 pt 标题及白色圆角内框，返回内框的 `(x,y,w,h)`。内容另加，留出圆角净空。|
|`matrix(name,x,y,cell,colors)`|每行按从左到右传格色，行自上而下，格宽与格高同为 `cell`。格名为 `组名.行.列`，下标从 0 起。|
|`arrow(name,points)`|按先后给出起点、可选拐点和终点。多段自动成组，仅末段带箭头。`head=False` 去箭头，`dashed=True` 画虚线。端点无自动吸附，移动对象后重查。|

名称须唯一。用 `c.objects[name].shape_id` 记录页内 ID。另存既有稿局部改色时，仅对确认过页序和对象身份的可信、无签名 PPTX 使用以下调用。页码从 1 开始，ID 取当前底稿相应对象的 `p:cNvPr/@id`。

```python
from scripts.native import recolor_copy
recolor_copy(source, output, page, object_id, expected, replacement)
```

旧色 `expected` 和新色 `replacement` 均为六位 RGB。只支持形状上直接指定的纯色填充。主题色、带透明度等变换的颜色、组继承色及旧色不符均停止。只重写目标页 XML，其他部件保留内容。两种保存方法都拒绝覆盖。局改后按[工具说明](tools.md)比对部件、页内对象属性与保留区像素。

工具不检查文字溢出、互相遮挡、线端越界或公式含义。导出 PDF 和 PNG 后仍须按[复核与修改](review.md)查实际字形、方向与可编辑性。构造报错时从新画布重建，避免保存不完整的组。

---
name: ppt-deck-builder
description: 用 slidep DSL 从零逐页搭建 1280×720 中文演示文稿的工程化流程，含设计系统、版式骨架、图片取材规范、排版自检脚本与踩坑清单。适合「从零做一份演示文稿」「按给定 PPT 模板的视觉风格重排版面」「需要精确控制坐标/字号/对齐」「批量统一多页版式」这类任务，也负责把长文档、讲稿或论文转成演示文稿。用户点名「ppt-deck-builder」时直接使用。不适用于只改一行字、加动画、调切换效果的轻量编辑。
agent_created: true
---

# PPT 演示文稿构建

用 `slidep` 的现代 DSL（`<Slide>/<Box>/<Text>/<Image>`）从零逐页拼装 PPTX：先定设计系统，再定页面骨架，最后按页填内容并过自检门禁。适用于需要统一视觉语言、可控排版精度、能反复改稿的中文演示文稿。

## 何时使用

- 从零做一份演示文稿，页数在 10～40 页之间。
- 用户提供长文档、讲稿、论文或一堆素材，需要转成演示文稿。
- 已有 PPTX 需要重排、统一版式、批量改风格。
- 需要精确控制 1280×720 画布上的坐标、字号、对齐。

不适用：需要 PowerPoint 母版/动画/切换效果的场合；需要**逐页原样保留**单位固定模板的场合（改用 `slidep template-reuse`，直接在模板页上改内容）。

中间态——「借用模板的视觉语言，但内容区重新排」——按第 8 步处理，不要拿模板页当画布。

## 工作流

### 第 1 步 定规模与骨架

先算页数再动手。中文口播每分钟约 1.8～2 页，10 分钟≈18 页，20 分钟≈35 页。结构按「封面 + 目录 + 若干章 + 致谢」拆分：

- 每章开头一张扉页（8 秒左右、只有章节名与一句话导语），扉页总数控制在 4 张以内；扉页过多会把时间耗在过渡上。
- 章内页数按论证密度分配，不要平均分。
- 页数与时长不匹配时，先砍「补充信息页」（案例细节、科普背景），不要砍论证链上的页。

写完先落一份页面清单（页码 / 标题 / 一句话要点 / 版式类型），与用户确认后再逐页实现。

### 第 2 步 建工程

```bash
mkdir -p <project>/slides <project>/assets
slidep create <project>/deck.pptx --width 1280 --height 720
```

- 每一页存成 `<project>/slides/NN.slide`，编号补零，与页码一致。
- 图片、logo 统一放 `<project>/assets/`，DSL 里用相对路径 `assets/xxx.jpg`，写入时带 `--project-dir <project>`。
- 每完成一版可交付的稿子，立刻 `cp deck.pptx _vN.pptx` 存快照；没有快照只能靠会话记录反查，回退代价极高。

### 第 3 步 逐页写 DSL

按 `references/design-system.md` 的栅格与配色、`references/dsl-recipes.md` 的组件代码写页面。每页固定结构：

1. 顶部 72px 白色导航条（logo + 四项导航 + 当前项下划线）。
2. 眉标（13px 主色，如「01 · 来源与背景」）+ 主标题（30px），定位在 top 88。
3. 154 处一条 1px 分隔线，内容区从 168 开始，到 640 结束。
4. 底部分隔线 652，左侧来源说明 666，右侧页码 664。

写之前先定字号口径：**在纸上按 pt 定，乘 1.333 再填进 `fontSize`**。`fontSize` 是 px，PPT 存 pt，差 25%。模板要求「正文 ≥ 18pt」= 24px；写成 `fontSize: 18` 只有 13.5pt，整页会小一圈。这是最容易返工的地方，详见 `design-system.md`「单位换算」。

单页落盘后立刻校验，不要等 18 页写完再查：

```bash
slidep lint <project>/deck.pptx --dsl-file <project>/slides/04.slide --project-dir <project>
```

lint 报 text-contrast、overflow、overlap 必须当场修掉，这些在成稿后极难排查。

### 第 4 步 写入与排序

```bash
# 顺序追加（多页时不传 page-index）
slidep upsert-dsl <project>/deck.pptx --dsl-file <project>/slides/01.slide --project-dir <project>

# 替换已存在页（0-based）
slidep upsert-dsl <project>/deck.pptx --dsl-file <project>/slides/09.slide --page-index 8 --project-dir <project>
```

- 追加必须在空文件上按 01→N 顺序执行；顺序错了只能重建。**重建前先 `rm` 旧 pptx**，否则会叠成双倍页数。
- `upsert-dsl` 会重写目标页的 XML，任何需要手工改 XML 的收尾（例如封面标题换字体）必须放在最后一次 upsert 之后。

### 第 5 步 自检门禁

四件事，缺一不可：

```bash
# 1) 版式硬伤：出界、重叠、字号过小、空白率、横向填充率
python <skill>/scripts/check_layout.py <project>/deck.pptx

# 2) 内容回读：确认每页文字与预期一致（防串页、防漏页）
python <skill>/scripts/extract_text.py <project>/deck.pptx

# 3) 出图目视（不可省略）
slidep template-reuse shots <project>/deck.pptx <project>/preview --long-edge 1400

# 4) 页数与体积复核
```

- `check_layout.py` 的空白率超过 40%、或报出「横向填充不足」时必须处理。填充不足意味着某行字只写到框宽的一半，右侧一条白——这是页面显空最常见的原因，靠加卡片、挪位置都解决不了，要改文案或收窄框。
- **一定要看第 3 步的截图**。lint 与脚本都只读形状外框和字数，看不出「文字折行后压住下一块」「卡片底边切掉最后一行」「两页骨架雷同」「层级主次颠倒」。这几类问题只能靠眼睛，漏看一次就要整版返工。
- `extract_text.py` 的回读结果要逐页对照页面清单，重点看标题与页码是否错位。

### 第 6 步 图片

按 `references/image-sourcing.md` 执行：Pexels 直链下载 → 逐张目视核验 → 必要时 ffmpeg 裁切 → 落 `assets/`。禁止「按标题猜图」，图库搜索结果与语义偏差极大，未核验的图有很高概率是错的主题。

### 第 7 步 交付

- 输出到用户指定目录，文件名含主题与版本（如 `主题_场景_18页.pptx`）。
- 同时交付讲稿或页面说明时，页数与讲稿的页码标注必须一致；改页序后要同步改讲稿。
- 交付前确认文件未被占用（同目录出现 `~$xxx.pptx` 说明被 PowerPoint 打开，只能另存新名）。

### 第 8 步 移植既有模板的视觉语言（中间态场景）

手上有一份单位模板，但只想要它的**观感**（配色、页眉页脚、页码位置），内容区要自己重排。不要拿模板页当画布去改——模板页里的占位文字、示范图表、错位元素会一路带着走。

做法是「先拆后建」：

```bash
# 1) 只为提取坐标与配色而转换，不直接使用它的页面
slidep template-reuse convert "template.pptx" "run"
```

```python
# 2) 把骨架坐标读出来：标题、分隔线、页脚条、页码各自在哪儿
import re
s = open('run/template/slides/05.slide', encoding='utf-8').read()
for m in re.finditer(r'<(Shape|Image)\s+id="[^"]+"', s):
    seg = s[m.end():s.find('/>', m.end())]
    st = re.search(r"left: (-?[\d.]+), top: (-?[\d.]+), width: ([\d.]+), height: ([\d.]+)", seg)
    tx = ''.join(re.findall(r'"t":"([^"]*)"', seg))
    if st:
        print([round(float(v)) for v in st.groups()], tx[:30])
```

3. 记下四样东西：**主色 / 深色 / 强调色 / 页面底色**，以及**标题基线、分隔线、内容区上下界、页码位置**。
4. 用 `slidep create` 新建 1280×720，按 skill 的栅格与字号规范填内容，但把上面四项坐标照搬过来。
5. **不要沿用模板示范页的字号**。模板里的「正文 ≥18pt」规范，和它自己示范页上写的 12.5pt 经常互相矛盾；以 pt 规范为准，换算成 px 再填。

这样既保住单位模板的观感，又不会继承它的版式缺陷。

## 事故清单

踩过的坑按症状归类在 `references/pitfalls.md`，改稿前先扫一遍。最高频的五条：

1. **字号换算错**：`fontSize` 是 px，PPT 是 pt，1px = 0.75pt。按 pt 填 px 会小三成，整页字都偏小。
2. **文字被压住但 lint 不报**：脚本只看外框，看不见折行后的真实高度。卡片内三行大字号是极限，按「高度 ÷ 字号 ≥ 行数 × 1.6」验一遍。
3. **页面显空其实是字太少**：某行只写到框宽一半，右侧一条白。按填充率公式加到 70% 以上，或套卡片承托。
4. **图片被自动裁掉一截**：JPEG 的 EXIF 分辨率让工具算错比例。优先按原图等比设宽高，让 `srcRect` 必然为 0。
5. **手工改 XML 时正则太宽**：`<a:off x="\d+"` 会匹配全页每个形状，把整页坐标改成同一个值，页面塌成一个色块。只在 `<p:pic>` 内部替换，改完用坐标集合比对。

另外三条基础坑仍然有效：DSL 里裸双引号会截断解析（中文引号写「」）；行内 `Box` 不要写 `flex: 0`；浅色装饰字会触发对比度门禁（白底用 `T.mid`，深底用 `#7FB3D5`）。

## 资源索引

- `references/design-system.md` — 画布、栅格、配色、字号阶梯（含 px/pt 换算）、横向填充率、卡片承托。
- `references/dsl-recipes.md` — 导航条、标题区、页脚、四卡、对照表、时间轴、卡片承托时间轴、引文块、KPI、图文页的可复制代码。
- `references/pitfalls.md` — 症状 → 原因 → 修法的排查表（含行高预算、EXIF 裁切、手工改 XML）。
- `references/image-sourcing.md` — 图库检索、同页多图图注配对、核验、裁切与版权口径。
- `scripts/check_layout.py` — 出界 / 重叠 / 空白率 / 小字号 / 横向填充率检测。
- `scripts/extract_text.py` — 按页导出全部文字，用于内容回读。
- `assets/skeleton-body.slide` — 标准内容页骨架，复制后直接填内容。
- `assets/skeleton-cover.slide` — 全幅图封面骨架。

两个骨架里的 `assets/logo.png` 与 `assets/cover.jpg` 是占位路径，用前替换成本地实际文件，否则 lint 会报图片缺失（不影响其它检查）。脚本用 `python <skill>/scripts/xxx.py` 调用，仅依赖标准库。

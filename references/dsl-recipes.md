# DSL 配方

`slidep` 的 DSL 是一段返回 `<Slide>` 的 JSX。只用到四种元素：`<Slide>`、`<Box>`、`<Text>`、`<Image>`。没有 CSS 选择器、没有 class、没有伪元素，所有样式写在 `style` 里。

## 语法要点

- 文本内容用 `{...}` 表达式或直接写字面量；字面量里的中文引号必须写成「」，裸双引号会截断解析。
- 绝对定位优先：`position: 'absolute', left:, top:, width:, height:`。1280×720 画布上，绝对定位比嵌套 flex 稳定得多。
- 行内横向排列用 `flexDirection: 'row'` + `gap`；占满剩余空间用 `flex: 1`。**不要写 `flex: 0`**。
- 文字不会自动换行到指定宽度，靠外层 `Box` 的 `width` 约束，所以文字块一定给宽度或给 `flex: 1`。
- 图片必须给 `width` 与 `height`，配 `objectFit: 'cover'` 才不拉伸。
- 支持 `linear-gradient(...)`、`rgba(...)`、`boxShadow`、`borderRadius`、`letterSpacing`、`lineHeight`。
- 不支持：grid、伪元素、`::before`、外部 CSS、动画。

## 公共常量

```js
const T = {
  main: '#0F4C81', dark: '#0A3358', mid: '#3D7EA6',
  paper: '#FFFFFF', page: '#F3F6FA', light: '#E8F0F7',
  ink: '#1A2430', sub: '#4A5566', mute: '#6B7887', line: '#D9E2EC'
};
const SH = '0 6px 16px rgba(10,51,88,0.10)';
const NAV = ['来源与背景', '原理工艺', '应用案例', '总结展望'];
const ACTIVE = 0;              // 当前章节下标，封面用 -1
```

## 顶部导航条

```jsx
<Box style={{ position: 'absolute', left: 0, top: 0, width: 1280, height: 72, background: T.paper,
  flexDirection: 'row', alignItems: 'center', paddingLeft: 56, paddingRight: 56,
  boxShadow: '0 2px 10px rgba(10,51,88,0.10)' }}>
  <Image src="assets/logo.png" style={{ position: 'absolute', left: 44, top: 11, width: 165, height: 50 }} />
  <Box style={{ width: 150 }} />
  <Box style={{ flex: 1 }} />
  <Box style={{ flexDirection: 'row', gap: 34, alignItems: 'center' }}>
    {NAV.map((t, i) => (
      <Box key={i} style={{ flexDirection: 'column', alignItems: 'center' }}>
        <Text style={{ fontSize: 15, color: i === ACTIVE ? T.main : T.mute,
          fontWeight: i === ACTIVE ? 'bold' : 'normal' }}>{t}</Text>
        <Box style={{ width: 24, height: 3, background: i === ACTIVE ? T.main : 'transparent', marginTop: 5 }} />
      </Box>
    ))}
  </Box>
</Box>
```

没有 logo 时删掉 `<Image>`，把 `width: 150` 的占位盒改成 40。

## 标题区 + 分隔线

```jsx
<Box style={{ position: 'absolute', left: 56, top: 88, width: 1168 }}>
  <Text style={{ fontSize: 13, color: T.main, fontWeight: 'bold', letterSpacing: 2 }}>01 · 来源与背景</Text>
  <Text style={{ fontSize: 30, color: T.dark, fontWeight: 'bold', marginTop: 5 }}>为什么需要低温加工？</Text>
</Box>
<Box style={{ position: 'absolute', left: 56, top: 154, width: 1168, height: 1, background: T.line }} />
```

标题超过 22 字会换行，届时把标题区高度算到 76，内容区起点下移到 182。

## 页脚（每页必有）

```jsx
<Box style={{ position: 'absolute', left: 56, top: 652, width: 1168, height: 1, background: T.line }} />
<Text style={{ position: 'absolute', left: 56, top: 666, fontSize: 12, color: T.mute }}>来源：XXX</Text>
<Text style={{ position: 'absolute', left: 1176, top: 664, fontSize: 13, color: T.main, fontWeight: 'bold' }}>04</Text>
```

页码写两位数字符串，与页序一致；页码错位是最常见的返工点。

## 白卡

```jsx
<Box style={{ flex: 1, background: T.paper, borderRadius: 12, padding: 24,
  flexDirection: 'column', boxShadow: SH }}>
  <Text style={{ fontSize: 18, color: T.ink, fontWeight: 'bold' }}>卡片标题</Text>
  <Text style={{ fontSize: 15, color: T.sub, lineHeight: 1.45, marginTop: 6 }}>一句判断句。</Text>
</Box>
```

## 四卡行

```jsx
<Box style={{ position: 'absolute', left: 56, top: 168, width: 1168, flexDirection: 'row', gap: 20 }}>
  {items.map((it, i) => (
    <Box key={i} style={{ flex: 1, background: T.paper, borderRadius: 12, padding: 22, boxShadow: SH }}>
      <Text style={{ fontSize: 13, color: T.mid, fontWeight: 'bold' }}>{'0' + (i + 1)}</Text>
      <Text style={{ fontSize: 19, color: T.ink, fontWeight: 'bold', marginTop: 8 }}>{it.t}</Text>
      <Text style={{ fontSize: 15, color: T.sub, lineHeight: 1.45, marginTop: 6 }}>{it.d}</Text>
    </Box>
  ))}
</Box>
```

四卡总宽 1168、gap 20×3，每卡实际宽度约 277。卡片内文字超过 3 行会溢出卡片，写之前先按每行 15 字估算。

## 双栏对照

```jsx
<Box style={{ position: 'absolute', left: 56, top: 168, width: 1168, height: 330, flexDirection: 'row', gap: 20 }}>
  <Box style={{ flex: 1, background: T.paper, borderRadius: 12, padding: 24, flexDirection: 'column', boxShadow: SH }}>
    <Box style={{ flexDirection: 'row', alignItems: 'center', gap: 10, marginBottom: 8 }}>
      <Box style={{ width: 34, height: 34, background: '#D9534F', borderRadius: 8,
        justifyContent: 'center', alignItems: 'center' }}>
        <Text style={{ fontSize: 18, color: T.paper, fontWeight: 'bold' }}>热</Text>
      </Box>
      <Text style={{ fontSize: 23, color: '#B04642', fontWeight: 'bold' }}>传统热加工</Text>
      <Box style={{ flex: 1 }} />
      <Text style={{ fontSize: 14, color: '#B04642' }}>60~120℃</Text>
    </Box>
    <Text style={{ fontSize: 16, color: T.sub, lineHeight: 1.5, marginBottom: 10 }}>一句话定调。</Text>
    {/* 三条要点用 01/02/03 序号 + 主副两行 */}
  </Box>
  {/* 右栏同上 */}
</Box>
```

## 结论条（底部）

```jsx
<Box style={{ position: 'absolute', left: 56, top: 598, width: 1168, background: T.main, borderRadius: 10,
  padding: '13px 24px', flexDirection: 'row', alignItems: 'center', gap: 14,
  boxShadow: '0 6px 16px rgba(15,76,129,0.24)' }}>
  <Text style={{ fontSize: 15, color: '#FFC107', fontWeight: 'bold' }}>结论</Text>
  <Box style={{ flex: 1 }}>
    <Text style={{ fontSize: 18, color: T.paper, lineHeight: 1.3 }}>一句总结，控制在 40 字内。</Text>
  </Box>
</Box>
```

结论条占 598～660，会压住页脚线上的空间，用它的页面要把内容区上移到 580 以内。

## 时间轴（四节点）

```jsx
<Box style={{ position: 'absolute', left: 56, top: 300, width: 1168, height: 2, background: T.line }} />
{periods.map((p, i) => (
  <Box key={i} style={{ position: 'absolute', left: 72 + i * 296, top: 160, width: 248 }}>
    <Text style={{ fontSize: 14, color: T.mid, fontWeight: 'bold' }}>{p.tag}</Text>
    <Text style={{ fontSize: 26, color: T.main, fontWeight: 'bold', marginTop: 90 }}>{p.year}</Text>
    <Text style={{ fontSize: 18, color: T.ink, fontWeight: 'bold', marginTop: 4 }}>{p.title}</Text>
    <Text style={{ fontSize: 14, color: T.sub, lineHeight: 1.45, marginTop: 6 }}>{p.desc}</Text>
  </Box>
))}
```

节点间距 296，四节点正好铺满 1168。

## KPI 行

```jsx
<Box style={{ position: 'absolute', left: 56, top: 180, width: 1168, flexDirection: 'row', gap: 24 }}>
  {kpis.map((k, i) => (
    <Box key={i} style={{ flex: 1, flexDirection: 'column' }}>
      <Box style={{ flexDirection: 'row', alignItems: 'flex-end', gap: 4 }}>
        <Text style={{ fontSize: 48, color: T.main, fontWeight: 'bold', lineHeight: 1.1 }}>{k.v}</Text>
        <Text style={{ fontSize: 15, color: T.sub, marginBottom: 8 }}>{k.u}</Text>
      </Box>
      <Text style={{ fontSize: 15, color: T.sub, marginTop: 4 }}>{k.d}</Text>
    </Box>
  ))}
</Box>
```

数字与单位必须 `alignItems: 'flex-end'`，否则单位会飘到数字顶端。

## 表格页

表格用 Box 逐行拼，不要指望 `<table>`：

```jsx
<Box style={{ position: 'absolute', left: 56, top: 168, width: 1168, background: T.paper,
  borderRadius: 12, overflow: 'hidden', boxShadow: SH }}>
  <Box style={{ flexDirection: 'row', background: T.light, height: 44, alignItems: 'center' }}>
    <Text style={{ width: 182, fontSize: 14, color: T.main, fontWeight: 'bold', paddingLeft: 18 }}>维度</Text>
    <Text style={{ width: 466, fontSize: 14, color: T.main, fontWeight: 'bold' }}>左项</Text>
    <Text style={{ width: 466, fontSize: 14, color: T.main, fontWeight: 'bold' }}>右项</Text>
  </Box>
  {rows.map((r, i) => (
    <Box key={i} style={{ flexDirection: 'row', alignItems: 'center', height: 44,
      borderTopWidth: 1, borderTopColor: T.line }}>
      <Text style={{ width: 182, fontSize: 14, color: T.sub, paddingLeft: 18 }}>{r.k}</Text>
      <Text style={{ width: 466, fontSize: 14, color: T.ink }}>{r.a}</Text>
      <Text style={{ width: 466, fontSize: 14, color: T.ink }}>{r.b}</Text>
    </Box>
  ))}
</Box>
```

七行以上（含表头）单行高度压到 38，否则会顶到页脚。

## 图文页（左图右文）

```jsx
<Image src="assets/photo.jpg" style={{ position: 'absolute', left: 56, top: 168, width: 520, height: 420,
  borderRadius: 14, objectFit: 'cover' }} />
<Box style={{ position: 'absolute', left: 600, top: 180, width: 624, flexDirection: 'column', gap: 14 }}>
  {/* 三条说明，每条一个 18px 小标题 + 15px 描述 */}
</Box>
```

图片一定给 `objectFit: 'cover'`，且在图下方留 12px 放图注（13px，`T.mute`），注明「示意图」或来源。

## 卡片承托的竖向时间轴

年份在外、内容在内，每个节点用一个白卡承住，适合「几个关键年份 + 主体/事件」的页面。裸文字挂时间轴上时，短文案会在右侧留出大片空白；套卡之后同样面积变成「卡内余白」，观感完全不同。

```jsx
const nodes = [
  { y: 162, yr: '2019', t: '立项', p: '研发部', d: '完成需求调研，确定第一版技术方案' },
  { y: 272, yr: '2021', t: '首版', p: '核心团队', d: '三个月内迭代四版，覆盖首批用户' },
  { y: 382, yr: '2023', t: '扩容', p: '平台组', d: '并发量提升十倍，延迟压到 200ms' },
  { y: 492, yr: '2025', t: '开源', p: '社区维护', d: '移交社区，形成稳定贡献者梯队' },
  // ...每节点间隔 110，四节点正好铺满 162～594
];

<Box style={{ position: 'absolute', left: 148, top: 210, width: 2, height: 330, background: T.gold }} />
{nodes.map((n, i) => (
  <Box key={i}>
    {/* 年份：30px 右对齐到轴线左侧 10px */}
    <Text style={{ position: 'absolute', left: 26, top: n.y + 6, width: 104, fontSize: 30,
      color: T.gold2, fontWeight: 'bold', textAlign: 'right', fontFamily: 'Arial' }}>{n.yr}</Text>
    {/* 圆点：带 4px 底色描边，把轴线断开，看起来是「串」上去的 */}
    <Box style={{ position: 'absolute', left: 139, top: n.y + 38, width: 20, height: 20,
      borderRadius: 10, background: i < 2 ? T.main : T.gold2, border: '4px solid ' + T.page }} />
    {/* 内容卡：452×96，两行结构 */}
    <Box style={{ position: 'absolute', left: 178, top: n.y, width: 452, height: 96,
      background: T.paper, borderRadius: 6, border: '1px solid ' + T.line, boxShadow: SH,
      paddingLeft: 20, paddingTop: 16, paddingRight: 16 }}>
      <Box style={{ flexDirection: 'row', alignItems: 'baseline', gap: 12 }}>
        <Text style={{ fontSize: 24, color: T.dark, fontWeight: 'bold' }}>{n.t}</Text>
        <Text style={{ fontSize: 19, color: T.main, fontWeight: 'bold' }}>{n.p}</Text>
      </Box>
      <Text style={{ fontSize: 20, color: T.sub, fontFamily: '宋体', marginTop: 8 }}>{n.d}</Text>
    </Box>
  </Box>
))}
```

要点：

- **卡片内一定用两行**（标题 + 主体同行，事件一行）。三行大字号塞进 96px 必然被底边切掉，见 `pitfalls.md`「行高预算」。
- 事件文案写到 `框宽 ÷ 字号 ÷ 1.02` 的 **80% 以上**（452 宽、20px 时约 18 字），否则右侧空一半。
- 卡片间隙 12～16px；小于 8px 会连成一片，像列表而不像节点。
- 圆点用 `border: '4px solid ' + T.page` 挖出底色，轴线的断口才干净。

## 引文块（页面中部放一句原话）

用来在「主张」和「具体做法」之间放一条证据。比标语有分量，因为它可核验。

```jsx
<Box style={{ position: 'absolute', left: 500, top: 346, width: 5, height: 62, background: T.gold }} />
<Text style={{ position: 'absolute', left: 522, top: 342, width: 700, fontSize: 24,
  color: T.dark, fontFamily: '宋体', lineHeight: 1.32 }}>此处换成被引者的原话，控制在两行以内，第二行不要只剩几个字。</Text>
<Text style={{ position: 'absolute', left: 522, top: 424, width: 700, fontSize: 15,
  color: T.mute, fontFamily: '宋体' }}>机构《篇名》（YYYY-MM-DD）</Text>
```

- **引文必须真实可核验**，出处写到「机构 + 篇名 + 日期」，不要只写「据资料」，更不要自己编一句像名言的句子。查不到原话时，改用数据或事实陈述，不要造引文。
- 竖线高度只覆盖引文本身，**不要延伸到出处那一行**，否则视觉上把出处吞进引文里。
- 出处距离引文末行至少 20px。24px 字配 15px 出处时，行距稍紧就会贴成一体。
- 引文控制在两行，且两行长度接近；如果第二行只剩七八个字，加长文案到「框宽 × 2 ÷ 字号 × 0.85」左右。
- 引文一定要有出处，且出处写到「机构 + 篇名 + 日期」，不要只写「据资料」。

## 章节扉页


```jsx
<Text style={{ position: 'absolute', left: 52, top: 150, fontSize: 180, color: T.light,
  fontWeight: 'bold', lineHeight: 1 }}>01</Text>
<Text style={{ position: 'absolute', left: 60, top: 208, fontSize: 13, color: T.main,
  fontWeight: 'bold', letterSpacing: 3 }}>PART 01</Text>
<Text style={{ position: 'absolute', left: 60, top: 237, fontSize: 42, color: T.dark,
  fontWeight: 'bold' }}>来源与背景</Text>
```

右侧放三条本章要点（序号 + 小标题 + 一句解释），下方放「本章导览」的页码条，让听众知道接下来几页讲什么。

## 封面

全幅图封面有三层：

```jsx
<Image src="assets/cover.jpg" style={{ position: 'absolute', left: 0, top: 72, width: 1280, height: 860, objectFit: 'cover' }} />
<Box style={{ position: 'absolute', left: 0, top: 72, width: 1280, height: 648, background: 'rgba(10,51,88,0.30)' }} />
<Box style={{ position: 'absolute', left: 0, top: 72, width: 900, height: 648,
  background: 'linear-gradient(90deg, rgba(10,51,88,0.97) 0%, rgba(10,51,88,0.94) 38%, rgba(10,51,88,0.66) 58%, rgba(10,51,88,0.16) 76%, rgba(10,51,88,0) 88%)' }} />
```

- 图片高度 860 而不是 648：让 `objectFit: cover` 把 16:9 原图放大后仍能盖住 72～720，避免主体被裁掉半截。
- 压色层把杂色统一到深蓝，左侧渐变给标题留出可读区。
- 标题区放在左侧 72 起，颜色用 `#FFFFFF`，副标题用 `#B8D4E8`。字号 48～60，两行以内。
- 封面标题若需换成宋体等非默认字体，只能在最后一次 `upsert-dsl` 之后重打包 zip 改 XML：匹配 `<a:rPr ... sz="4800">` 与 `sz="2550"` 的 run，把 `typeface="Microsoft YaHei"` 改成目标字体。先做这步再做别的，会被后续 upsert 覆盖。

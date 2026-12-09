# ppt-deck-builder

> 用 `slidep` DSL 从零搭中文演示文稿的工程化流程 —— 一套让 AI（或人）做 PPT 时不至于「字太小、页面空、版式塌」的规则与自检工具。

A rulebook + linter for building Chinese slide decks from scratch with the `slidep` DSL. 1280×720, no masters, no templates required.

---

## 它解决什么问题

用 AI 做 PPT 最常见的三种翻车，这套流程都是被它们逼出来的：

| 症状 | 真实原因 | 本项目的对策 |
|---|---|---|
| 「字怎么这么小」 | DSL 的 `fontSize` 是 px，PPTX 存的是 pt，**差 25%** | 固定「先按 pt 定、乘 1.333 再填」的换算口径 |
| 「页面好空」 | 不是面积不够，是**每行字只写到框宽的一半** | 横向填充率公式，要求 70–95%；短内容强制套卡承托 |
| 「整页塌成一个色块」 | 手工改 XML 时正则泛匹配了所有形状坐标 | 限定作用域的改法 + 改完的坐标集合比对 |

另外还有一条：`lint` 通过了，但文字压着下一块、卡片底边切掉最后一行——**这类问题静态检查永远查不出来**，所以流程里强制要求出图目视。

## 特性

- **设计系统**：1280×720 栅格、7 色语义调色板、8 级字号阶梯（px 与 pt 双列对照）。
- **版式配方**：导航条、四卡、双栏对照、时间轴、卡片承托时间轴、引文块、KPI、表格页、图文页、封面、章节扉页，全部可直接复制。
- **自检脚本**：出界、文本重叠、空白率、小字号、**横向填充率**五项检查，只依赖 Python 标准库。
- **踩坑清单**：40+ 条「症状 → 原因 → 修法」，含行高预算公式、图片 EXIF 自动裁切、手工改 XML 的高危操作。
- **图片取材规范**：图库检索、同页多图按文档位置配对图注（附可执行代码）、等比免裁切写法、版权口径。

## 快速开始

```bash
# 1. 建工程
mkdir -p mydeck/slides mydeck/assets
slidep create mydeck/deck.pptx --width 1280 --height 720

# 2. 写一页（参考 references/dsl-recipes.md）
#    mydeck/slides/01.slide

# 3. 写入
slidep upsert-dsl mydeck/deck.pptx --dsl-file mydeck/slides/01.slide --project-dir mydeck

# 4. 自检
python scripts/check_layout.py mydeck/deck.pptx
python scripts/extract_text.py mydeck/deck.pptx

# 5. 出图看一遍（不可省略）
slidep template-reuse shots mydeck/deck.pptx mydeck/preview --long-edge 1400
```

## 自检脚本

```bash
python scripts/check_layout.py deck.pptx                 # 默认阈值
python scripts/check_layout.py deck.pptx --min-fill 0.6  # 填充率提到 60%
python scripts/check_layout.py deck.pptx --max-blank 0.2 # 空白率上限收到 20%
python scripts/check_layout.py deck.pptx --min-font 14   # 最小字号要求 14pt
```

| 检查项 | 抓什么 | 默认阈值 |
|---|---|---|
| 出界 | 元素超出画布或压到页脚 | 0 容忍 |
| 文本重叠 | 按字数与字号估算文字实际占位后再判相交 | 0 容忍 |
| 小字号 | 正文低于可读下限 | 11pt |
| 空白率 | 全页 32px 网格的未覆盖比例 | > 40% 警告 |
| **横向填充率** | 单行文字占框宽过低，右侧留白 | < 50% 警告 |

填充率检查会跳过图注（15px 以下）、大标题（30px 以上）、居中与右对齐、加粗短标签——这些「短」是设计意图，不是排版缺陷。

## 目录结构

```
ppt-deck-builder/
├── SKILL.md                    入口：工作流（8 步）与事故清单
├── INSTALL.md                  安装与触发说明
├── references/
│   ├── design-system.md        画布、栅格、配色、字号（含 px↔pt）、填充率、卡片承托
│   ├── dsl-recipes.md          可复制的版式代码
│   ├── pitfalls.md             症状 → 原因 → 修法
│   └── image-sourcing.md       图片取材与图注配对
├── scripts/
│   ├── check_layout.py         版式自检
│   └── extract_text.py         按页导出文字，用于内容回读
└── assets/
    ├── skeleton-body.slide     内容页骨架
    └── skeleton-cover.slide    封面骨架
```

## 依赖

| 依赖 | 说明 |
|---|---|
| [`slidep`](https://www.workbuddy.cn) | DSL 解析与 PPTX 生成。随 WorkBuddy 的 PPT 能力提供，非独立软件。`slidep --version` 可验证 |
| Python 3.8+ | 仅用标准库，**无需 pip 安装任何包** |

## 作为 Skill 使用

本仓库同时是一个 WorkBuddy Skill。把整个目录放进 `~/.workbuddy/skills/`（用户级）或 `<项目>/.workbuddy/skills/`（项目级），新开会话即可。详见 [INSTALL.md](INSTALL.md)。

## 已知限制

- 画布固定 1280×720（16:9），4:3 需自行调整栅格。
- 不含 PowerPoint 母版、动画与切换效果。
- `check_layout.py` 只做静态估算，查不出文字折行后压住下一块——务必出图目视。
- `assets/` 里两个骨架引用了不存在的 `assets/logo.png`、`assets/cover.jpg` 占位路径，跑 `lint` 会报图片缺失，不影响其它检查。

## 许可

[MIT](LICENSE)

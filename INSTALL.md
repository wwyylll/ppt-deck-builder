# ppt-deck-builder 安装说明

一套「从零搭中文演示文稿」的工程化流程：设计系统 + 版式配方 + 图片取材规范 + 排版自检脚本 + 踩坑清单。基于 `slidep` 的 DSL 逐页生成 1280×720（16:9）的 PPTX。

---

## 一、前置条件

| 依赖 | 要求 | 怎么确认 |
|---|---|---|
| WorkBuddy | 桌面版 | 能打开即可 |
| PPT 插件 | 提供 `slidep` 命令行 | 终端执行 `slidep --version`，有版本号即通过（本文写作时为 6.11.4） |
| Python | 3.8+ | `python --version`。脚本只用标准库，**不需要 pip 安装任何包** |

> `slidep` 不是独立软件，它随 WorkBuddy 的 PPT 能力一起提供。如果 `slidep --version` 报「找不到命令」，先装/启用 WorkBuddy 的 PPT 插件。

---

## 二、安装

解压后应得到 `ppt-deck-builder/` 目录，里面必须有 `SKILL.md`。放到下面任一处：

**用户级**（推荐，所有项目都能用）

```
Windows:      C:\Users\<你的用户名>\.workbuddy\skills\ppt-deck-builder\
macOS/Linux:  ~/.workbuddy/skills/ppt-deck-builder/
```

**项目级**（只在某个项目里生效）

```
<项目根目录>/.workbuddy/skills/ppt-deck-builder/
```

放好后目录结构应是：

```
ppt-deck-builder/
├── SKILL.md                    ← 入口，必须有
├── references/
│   ├── design-system.md        画布/栅格/配色/字号（含 px↔pt 换算）
│   ├── dsl-recipes.md          可直接复制的版式代码
│   ├── pitfalls.md             症状 → 原因 → 修法
│   └── image-sourcing.md       图片取材与图注配对
├── scripts/
│   ├── check_layout.py         版式自检（出界/重叠/空白率/填充率）
│   └── extract_text.py         按页导出文字，用于内容回读
└── assets/
    ├── skeleton-body.slide     内容页骨架
    └── skeleton-cover.slide    封面骨架
```

---

## 三、验证装好了没

1. **新开一个会话**（技能列表在会话启动时载入，旧会话不刷新）。
2. 说其中任一句：
   - 「用 ppt-deck-builder 做一页测试页」
   - 「列出你能用的 PPT 相关技能」
3. 看到它开始读 `SKILL.md`、按「定骨架 → 建工程 → 写 DSL → 自检」的步骤走，就是生效了。

也可以直接手动试跑脚本，确认 Python 环境没问题：

```bash
python <skill路径>/scripts/check_layout.py 任意一个.pptx
```

---

## 四、怎么触发

| 说法 | 命中概率 | 说明 |
|---|---|---|
| 「用 ppt-deck-builder 做……」 | 最高 | **点名最稳**，不会和其它 PPT 技能混淆 |
| 「从零做一份演示文稿，要精确控制版式/字号/坐标」 | 高 | 描述里点到了本技能的独有能力 |
| 「按这份模板的视觉风格重排这几页」 | 高 | 对应 SKILL.md 第 8 步的中间态场景 |
| 「做 PPT」 | 中 | 可能被内置的 PPT 技能接走，因为它更通用 |

**如果发现它没被调用**：直接点名，或在需求里加上「从零搭建版式」「精确控制坐标」「用 slidep 的 DSL」这类词。

---

## 五、已知限制

- `assets/` 里两个骨架引用了 `assets/logo.png`、`assets/cover.jpg` 这两个占位路径，实际没有这两个文件。直接拿骨架跑 `lint` 会报图片缺失，**不影响其它检查**，替换成自己的图即可。
- 画布固定 1280×720。要 4:3 需自行调 `--width/--height` 并重算栅格。
- 本技能不含 PowerPoint 母版、动画与切换效果；需要这些请用你环境里的其它 PPT 能力。
- `scripts/` 只做静态检查，查不出「文字折行后压住下一块」这类行高问题，所以流程里强制要求出截图目视一遍。

---

## 六、一句话工作流

```
定页数与清单 → slidep create 建工程 → 逐页写 .slide → 单页 lint
→ upsert 写入 → check_layout + extract_text → 出图目视 → 交付并存快照
```

细节看 `SKILL.md`，改稿前先扫 `references/pitfalls.md`。

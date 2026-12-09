# 图片取材

## 来源优先级

1. **Pexels 直链**（最稳）：`https://images.pexels.com/photos/<ID>/pexels-photo-<ID>.jpeg?w=1600` 可直接 curl 下载，无需登录。
2. Unsplash 源图：部分 ID 已失效，命中率低于 Pexels。
3. Wikimedia Commons：国内网络时常不通，不作为首选。

检索方式：用 WebFetch 打开 Pexels 搜索页，取出候选的 `ID|slug` 列表，再按 ID 拼直链下载。

```bash
curl -L --max-time 20 -o assets/candidate_1.jpg \
  "https://images.pexels.com/photos/1234567/pexels-photo-1234567.jpeg?w=1600"
```

## 必须逐张核验

图库的 slug 与画面经常不符，且同一关键词下混着完全无关的题材（搜 freeze dried strawberry 会返回风干草莓、苹果、甚至钞票）。规则：

- 每张候选都用 `ViewImage` 看一眼，确认主体、构图、色调与页面的语义一致。
- 一次看 4～6 张，挑 1～2 张；不合格的不将就，宁可该页改用纯版式（数字 + 卡片）也不要错图。
- 记录每张图的实际内容，避免后续把「风干」当「冻干」用。

## 同页多图必须按文档位置配对（配错比没图更糟）

一篇文章里常有多张配图，图注写在每张图之后。如果按「我下载的先后」给文件命名，很容易与原文图注错位——踩过一次：同一页面三张图，把 A 图存成了 B 图的名字，结果幻灯片上用的是 A 的画面、标的却是 B 的图注，而且是「画面里明显不是那个场景」的那种错。

**正确做法：按 HTML 中的字节位置排序，图与紧随其后的图注配对。**

```python
import re
h = open('page.html', encoding='utf-8', errors='ignore').read()

events = []
for m in re.finditer(r'<img[^>]*?src="([^"]*(?:jpg|png))"', h):
    events.append((m.start(), 'IMG', m.group(1).split('/')[-1]))
for m in re.finditer(r'图注关键词1|图注关键词2|（\d{4}年\d?月?）', h):
    events.append((m.start(), 'CAP', m.group(0)))
events.sort()

for pos, kind, val in events:
    print(('>>> ' if kind == 'IMG' else '      图注: ') + val)
```

输出里每张 `>>> 文件名` 之后紧跟的那条「图注」就是它的说明。若某张图后面没有图注、而下一条属于下一张图，说明这张是装饰图，不要用。

命名与记录：

- 文件名带**年份或图注关键词**，例如 `su_youth_1990.jpg`、`su_fudan_1980.jpg`，不要用 `su_deng` / `su_2` 这种靠猜测的名字。
- **配图之前必须回看画面与图注是否自洽**：图注写「与少年在一起」的，画面里就得有少年；写「接见」的，就得有会见场景。这一眼花三秒，能挡掉最严重的错误。
- 交付清单里逐张登记：包内路径、原图尺寸、图注原文、来源 URL、获取日期。

## 处理

- 裁掉边角水印或品牌字：`ffmpeg -i in.jpg -vf crop=1400:948:0:0 out.jpg`，参数顺序是 `w:h:x:y`。
- **优先按原图等比设 width/height，不要依赖 `objectFit` 自动裁**。JPEG 的 EXIF 分辨率标记会让 slidep 算错比例、自动加 `<a:srcRect>`（见 `pitfalls.md`「图片被自动裁切」）。等比写法：原图 500×389 要放进 386 宽 → 高填 `386 × 389 ÷ 500 = 300`。
- 确实需要裁切时（例如宽图要放进方框），把裁切比例算清楚再留：`需裁比例 = 1 - (原图宽高比 ÷ 目标宽高比)`，并在交付清单里注明裁掉了哪里（上下还是左右、各百分之几）。
- 统一尺寸不必精确，但原图宽度建议 ≥1200，否则投影会虚。
- 封面主图要选主体偏中间、四周留白的构图，才能承受 860 高度放大的裁切。
- 本机若无 PIL/numpy，用 ffmpeg；PowerShell 的 `Add-Type`/System.Drawing 在部分环境被安全策略拦截，不要依赖。

## 版权口径

- 交付时在最后一页或页脚注明「图片来源：Pexels / Unsplash，仅用于课程交流」。
- 带第三方水印的图不要用作封面主视觉；必须用时在图注标明出处，并提示不可对外发布。
- 商业用途需替换为授权素材，不要以「图库免费」为由直接用于印刷品。

## 图文页构图纪律

- 图占一侧（宽 480～520），文字另一侧，图与文字基线对齐。
- 图下方留 12px 放图注，13px、`T.mute`，写清是什么、哪来的。
- 一页最多一张主图；需要多图时用横向三卡（每卡 350×220），不要堆成大杂烩。

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""版式自检：出界元素、文本重叠、字号过小、空白率、横向填充率。

用法：
    python check_layout.py deck.pptx [--canvas 1280x720] [--max-blank 0.40] [--min-fill 0.5]

退出码：0 无阻断问题；1 有出界 / 重叠。
注意：本脚本只看形状外框与字数估算，查不出「文字折行后压住下一块」
     这类行高问题，也不能替代出图目视。交付前务必 shots 看一遍。
"""
import argparse
import re
import sys
import zipfile
from pathlib import Path

EMU_PER_PX = 9525
GRID = 32


def parse_shapes(xml):
    """返回 [(x, y, w, h, kind, has_text, min_sz, chars, algn)]，单位为 px。"""
    shapes = []
    blocks = re.findall(r"(<p:(sp|pic)>.*?</p:\2>)", xml, re.S)
    for block, kind in blocks:
        off = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"/>', block)
        ext = re.search(r'<a:ext cx="(\d+)" cy="(\d+)"/>', block)
        if not (off and ext):
            continue
        x, y = int(off.group(1)) / EMU_PER_PX, int(off.group(2)) / EMU_PER_PX
        w, h = int(ext.group(1)) / EMU_PER_PX, int(ext.group(2)) / EMU_PER_PX
        if w <= 1 or h <= 1:
            continue
        texts = re.findall(r"<a:t>(.*?)</a:t>", block, re.S)
        sizes = [int(s) for s in re.findall(r'<a:rPr[^>]*sz="(\d+)"', block)]
        chars = len("".join(texts).strip())
        algn = re.search(r'<a:pPr[^>]*algn="(\w+)"', block)
        bold = re.search(r'<a:rPr[^>]*\bb="1"', block) is not None
        sz_pt = min(sizes) / 100 if sizes else None
        shapes.append(
            {
                "x": x,
                "y": y,
                "w": w,
                "h": h,
                "kind": kind,
                "chars": chars,
                "has_text": bool("".join(texts).strip()),
                "min_sz": sz_pt,
                # 宽度是 px、a:rPr 的 sz 是 pt，算文字占宽必须统一到 px
                "sz_px": sz_pt * 4 / 3 if sz_pt else None,
                "algn": algn.group(1) if algn else "l",
                "bold": bold,
            }
        )
    return shapes



def ink_box(s):
    """按字数与字号估算文字实际占据的区域，避免宽而空的文本框互相误判。"""
    sz = s.get("sz_px") or 19
    if not s["has_text"]:
        return s
    per_line = max(1, int(s["w"] / (sz * 1.02)))
    if s["chars"] <= per_line:                      # 单行：宽度按字数收窄
        iw = min(s["w"], s["chars"] * sz * 1.02)
        ih = min(s["h"], sz * 1.35)
    else:                                           # 多行：占满宽度，高度按行数
        lines = -(-s["chars"] // per_line)
        iw = s["w"]
        ih = min(s["h"], lines * sz * 1.35)
    return {"x": s["x"], "y": s["y"], "w": max(1.0, iw), "h": max(1.0, ih)}


def overlap_ratio(a, b):
    a, b = ink_box(a), ink_box(b)
    ax2, ay2 = a["x"] + a["w"], a["y"] + a["h"]
    bx2, by2 = b["x"] + b["w"], b["y"] + b["h"]
    ix = max(0, min(ax2, bx2) - max(a["x"], b["x"]))
    iy = max(0, min(ay2, by2) - max(a["y"], b["y"]))
    inter = ix * iy
    if inter <= 0:
        return 0.0
    return inter / max(1.0, min(a["w"] * a["h"], b["w"] * b["h"]))


def blank_ratio(shapes, cw, ch):
    cols, rows = int(cw // GRID) + 1, int(ch // GRID) + 1
    covered = [[False] * cols for _ in range(rows)]
    for s in shapes:
        if s["w"] >= cw - 10 and s["h"] >= ch - 10:
            continue  # 全屏背景不计
        if s["w"] * s["h"] < 600:
            continue  # 装饰细线不计
        c0 = max(0, int(s["x"] // GRID))
        c1 = min(cols - 1, int((s["x"] + s["w"]) // GRID))
        r0 = max(0, int(s["y"] // GRID))
        r1 = min(rows - 1, int((s["y"] + s["h"]) // GRID))
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                covered[r][c] = True
    total = cols * rows
    used = sum(1 for r in covered for v in r if v)
    return 1 - used / total


def low_fill(shapes, cw, min_fill):
    """单行文字占框宽过低：右侧会留一条无内容的空白。

    这是「页面显空」最常见的原因——不是面积不够，而是字太少。
    多行文本不检查（末行短属正常排版）；居中/右对齐、窄框、
    大字号标题、以及 4 字以内的序号标签也跳过。
    """
    hits = []
    for s in shapes:
        if not s["has_text"] or not s["sz_px"]:
            continue
        sz = s["sz_px"]
        if sz < 16:                    # 图注、来源、页码：短是常态
            continue
        if sz >= 30:                   # 大标题：框宽留了换行余量，属正常
            continue
        if s["chars"] < 4:             # 序号、单字标签
            continue
        if s.get("bold") and s["chars"] <= 8:   # 加粗短标题（栏目名、卡片名）
            continue
        if s["w"] < 180 or s["w"] >= cw - 1:
            continue
        if s["algn"] in ("ctr", "r"):  # 居中、右对齐：短是设计意图
            continue
        per_line = max(1, int(s["w"] / (sz * 1.02)))
        if s["chars"] > per_line:      # 已折行，末行短正常
            continue
        fill = s["chars"] * sz * 1.02 / s["w"]
        if fill < min_fill:
            hits.append((s["x"], s["y"], s["w"], sz, s["chars"], fill))
    return hits



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx")
    ap.add_argument("--canvas", default="1280x720")
    ap.add_argument("--max-blank", type=float, default=0.40)
    ap.add_argument("--min-font", type=float, default=11.0)
    ap.add_argument("--min-fill", type=float, default=0.5,
                    help="单行正文文字的最低横向填充率，低于此值会报出")
    args = ap.parse_args()

    cw, ch = [int(v) for v in args.canvas.lower().split("x")]
    path = Path(args.pptx)
    if not path.exists():
        print("文件不存在：%s" % path)
        return 2

    with zipfile.ZipFile(path) as zf:
        names = [n for n in zf.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
        names.sort(key=lambda n: int(re.search(r"slide(\d+)\.xml", n).group(1)))

    blocking, warnings, small_pages = [], [], []
    for name in names:
        idx = int(re.search(r"slide(\d+)\.xml", name).group(1))
        with zipfile.ZipFile(path) as zf:
            xml = zf.read(name).decode("utf-8", "ignore")
        shapes = parse_shapes(xml)

        oob, offscreen = [], []
        for s in shapes:
            if s["w"] >= cw - 1 or s["h"] >= ch - 1:
                continue  # 全幅背景、封面主视觉：有意溢出，不算出界
            if s["x"] + s["w"] < 0 or s["y"] + s["h"] < 0 or s["x"] > cw or s["y"] > ch:
                offscreen.append(s)
                continue
            over = max(
                -s["x"], -s["y"], s["x"] + s["w"] - cw, s["y"] + s["h"] - ch
            )
            if over > 30:
                oob.append(s)
        if oob:
            blocking.append(
                "P%02d 出界 %d 处：%s"
                % (
                    idx,
                    len(oob),
                    "; ".join(
                        "%.0f,%.0f %.0fx%.0f" % (s["x"], s["y"], s["w"], s["h"]) for s in oob[:3]
                    ),
                )
            )
        if offscreen:
            warnings.append("P%02d 画布外元素 %d 处（不可见，确认是否多余）" % (idx, len(offscreen)))

        texts = [s for s in shapes if s["has_text"] and (s["min_sz"] or 0) <= 40]
        hits = []
        for i in range(len(texts)):
            for j in range(i + 1, len(texts)):
                if overlap_ratio(texts[i], texts[j]) > 0.5:
                    hits.append((texts[i], texts[j]))
        if hits:
            blocking.append("P%02d 文本重叠 %d 对" % (idx, len(hits)))

        small = [s for s in shapes if s["min_sz"] and s["min_sz"] < args.min_font and s["has_text"]]
        if small:
            small_pages.append((idx, len(small), min(s["min_sz"] for s in small)))

        blank = blank_ratio(shapes, cw, ch)
        if blank > args.max_blank:
            warnings.append("P%02d 空白率 %.0f%%（上限 %.0f%%）" % (idx, blank * 100, args.max_blank * 100))

        thin = low_fill(shapes, cw, args.min_fill)
        if thin:
            worst = min(t[5] for t in thin)
            detail = "; ".join(
                "%.0f,%.0f 宽%.0f 写%d字 %.0f%%" % (t[0], t[1], t[2], t[4], t[5] * 100) for t in thin[:3]
            )
            warnings.append(
                "P%02d 横向填充不足 %d 处，最低 %.0f%%：%s。加长文案或收窄框宽"
                % (idx, len(thin), worst * 100, detail)
            )

    if small_pages:
        worst = min(s[2] for s in small_pages)
        warnings.insert(
            0,
            "小字号文本：%d 页存在 < %.0fpt 的文本，最小 %.1fpt（%s）。"
            "来源、页码可忽略，正文需放大到 ≥ %.0fpt。"
            % (
                len(small_pages),
                args.min_font,
                worst,
                "、".join("P%02d" % s[0] for s in small_pages[:8]),
                args.min_font,
            ),
        )

    print("页数：%d" % len(names))
    if blocking:
        print("\n[必须修]")
        for b in blocking:
            print("  - " + b)
    if warnings:
        print("\n[建议看]")
        for w in warnings:
            print("  - " + w)
    if not blocking and not warnings:
        print("\n版式自检通过：无出界、无重叠、无空白超标。")
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())

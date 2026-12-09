#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 PPTX 的每页文字按顺序导出，用于内容回读与页码核对。

用法：
    python extract_text.py deck.pptx            # 打印到终端
    python extract_text.py deck.pptx -o out.txt # 存文件
"""
import argparse
import html
import re
import sys
import zipfile
from pathlib import Path


def slide_texts(xml):
    out = []
    for sp in re.findall(r"<p:(?:sp|pic)>.*?</p:(?:sp|pic)>", xml, re.S):
        name = re.search(r'name="([^"]*)"', sp)
        lines = []
        for p in re.findall(r"<a:p>.*?</a:p>", sp, re.S):
            txt = "".join(re.findall(r"<a:t>(.*?)</a:t>", p, re.S))
            txt = html.unescape(txt).strip()
            if txt:
                lines.append(txt)
        if lines:
            out.append((name.group(1) if name else "", lines))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx")
    ap.add_argument("-o", "--out", default=None)
    args = ap.parse_args()

    path = Path(args.pptx)
    if not path.exists():
        print("文件不存在：%s" % path)
        return 2

    with zipfile.ZipFile(path) as zf:
        names = [n for n in zf.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
        names.sort(key=lambda n: int(re.search(r"slide(\d+)\.xml", n).group(1)))
        buf = []
        for name in names:
            idx = int(re.search(r"slide(\d+)\.xml", name).group(1))
            buf.append("=" * 16 + " P%02d " % idx + "=" * 16)
            for nm, lines in slide_texts(zf.read(name).decode("utf-8", "ignore")):
                buf.append("[%s]" % nm if nm else "")
                buf.extend("    " + l for l in lines)
        text = "\n".join(buf)

    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print("已写出：%s（%d 页）" % (args.out, len(names)))
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

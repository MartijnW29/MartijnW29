"""Combine the three stats cards into one SVG with a fixed layout.

Usage: python build_dashboard.py <stats.svg> <top-langs.svg> <languages.svg> <out.svg>

Row 1: stats card and top languages card side by side, padded to the same
height. Row 2: the lines of code card across the full width.
Each card is embedded as a data URI image, so their styles and ids never
clash, and GitHub shows the whole block as one picture that cannot wrap.
"""
import base64
import re
import sys

GAP = 10


def size(svg: str) -> tuple[int, int]:
    head = svg[: svg.index(">")]
    w = re.search(r'width="([\d.]+)"', head).group(1)
    h = re.search(r'height="([\d.]+)"', head).group(1)
    return round(float(w)), round(float(h))


def set_height(svg: str, height: int) -> str:
    """Make a card taller; its background rect uses a percentage height."""
    end = svg.index(">")
    head, rest = svg[:end], svg[end:]
    w, _ = size(svg)
    head = re.sub(r'height="[\d.]+"', f'height="{height}"', head, count=1)
    head = re.sub(r'viewBox="[^"]*"', f'viewBox="0 0 {w} {height}"', head, count=1)
    return head + rest


def embed(svg: str, x: int, y: int) -> str:
    w, h = size(svg)
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (
        f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
        f'href="data:image/svg+xml;base64,{data}"/>'
    )


def main() -> None:
    stats, langs, lines = (open(p, encoding="utf-8").read().strip() for p in sys.argv[1:4])

    row1 = max(size(stats)[1], size(langs)[1])
    stats, langs = set_height(stats, row1), set_height(langs, row1)

    sw, _ = size(stats)
    lw, _ = size(langs)
    width = sw + GAP + lw
    _, lh = size(lines)
    height = row1 + GAP + lh

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="GitHub stats, most used languages and lines of code per language">',
        embed(stats, 0, 0),
        embed(langs, sw + GAP, 0),
        embed(lines, 0, row1 + GAP),
        "</svg>",
    ]
    with open(sys.argv[4], "w", encoding="utf-8") as f:
        f.write("\n".join(parts))


if __name__ == "__main__":
    main()

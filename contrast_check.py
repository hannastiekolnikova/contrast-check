"""
contrast-check: checks text and background colours against WCAG 2.2.

Two ways to use it:
    python contrast_check.py "#e2231a" "#ffffff"     -> check one pair
    python contrast_check.py colors.json              -> check every pair in a file

Made by Hanna Stiekolnikova.
"""

import json  # reads .json files
import sys   # gives us the words typed after "python contrast_check.py"

# WCAG 2.2 minimum contrast ratios
AA_NORMAL = 4.5   # normal text, level AA
AA_LARGE = 3.0    # large text (24px+, or 18.5px+ bold) and UI parts like icons
AAA_NORMAL = 7.0  # normal text, level AAA


def hex_to_rgb(hex_color):
    """Turn "#e2231a" into three numbers: (226, 35, 26)."""
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:                      # short form like "#fff"
        h = "".join(ch * 2 for ch in h)  # becomes "ffffff"
    if len(h) != 6:
        raise ValueError(f"Not a colour: {hex_color}")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    """The opposite: (226, 35, 26) -> "#e2231a"."""
    return "#" + "".join(f"{round(c):02x}" for c in rgb)


def luminance(rgb):
    """How bright a colour looks to the eye, from 0 (black) to 1 (white).
    This is the official WCAG formula."""
    def channel(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(c) for c in rgb)
    # our eyes see green as brightest and blue as darkest, so they count differently
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(text_hex, bg_hex):
    """Contrast ratio from 1:1 (no contrast) to 21:1 (black on white)."""
    l1 = luminance(hex_to_rgb(text_hex))
    l2 = luminance(hex_to_rgb(bg_hex))
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def suggest(text_hex, bg_hex, target=AA_NORMAL):
    """Find the closest text colour that passes: step by step towards
    black (on a light background) or white (on a dark one)."""
    rgb = hex_to_rgb(text_hex)
    bg_is_light = luminance(hex_to_rgb(bg_hex)) > 0.5
    goal = (0, 0, 0) if bg_is_light else (255, 255, 255)
    for step in range(1, 101):
        mix = step / 100
        candidate = tuple(c + (g - c) * mix for c, g in zip(rgb, goal))
        if contrast(rgb_to_hex(candidate), bg_hex) >= target:
            return rgb_to_hex(candidate)
    return rgb_to_hex(goal)


def check(name, text_hex, bg_hex, large=False):
    """Check one pair and return one line of the report."""
    ratio = contrast(text_hex, bg_hex)
    need = AA_LARGE if large else AA_NORMAL
    passed = ratio >= need
    mark = "PASS" if passed else "FAIL"
    aaa = " · AAA" if ratio >= AAA_NORMAL else ""
    line = f"{mark}  {ratio:5.2f}:1  {name}  ({text_hex} on {bg_hex}{', large text' if large else ''}){aaa}"
    if not passed:
        line += f"\n      try {suggest(text_hex, bg_hex, need)} instead"
    return passed, line


def main():
    args = sys.argv[1:]

    if len(args) == 2:                    # two colours typed directly
        _, line = check("pair", args[0], args[1])
        print(line)
        return

    if len(args) == 1:                    # a .json file with many pairs
        with open(args[0], encoding="utf-8") as f:
            data = json.load(f)
        results = [check(p["name"], p["text"], p["background"], p.get("large", False))
                   for p in data["pairs"]]
        for _, line in results:
            print(line)
        failed = sum(1 for ok, _ in results if not ok)
        print(f"\n{len(results) - failed} of {len(results)} pairs pass WCAG 2.2 AA.")
        return

    print(__doc__)


if __name__ == "__main__":
    main()

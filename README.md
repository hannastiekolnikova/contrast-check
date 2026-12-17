# contrast-check

A small Python tool that checks text and background colours against **WCAG 2.2** contrast rules and suggests a fix when a pair fails.

I'm a UX/UI designer focused on accessibility. I built this to check my own design work quickly, without opening a website for every colour pair.

## What it does
- Calculates the contrast ratio with the official WCAG formula
- Checks **AA** for normal text (4.5:1) and large text (3:1), and marks **AAA** (7:1)
- When a pair fails, suggests the closest colour that passes

## Usage
Needs Python 3, no extra packages.

Check one pair:
```
python contrast_check.py "#777777" "#ffffff"
FAIL   4.48:1  pair  (#777777 on #ffffff)
      try #767676 instead
```

Check a whole palette from a JSON file:
```
python contrast_check.py behance-trends-colors.json
```

JSON format:
```json
{
  "pairs": [
    { "name": "Body text", "text": "#141414", "background": "#f6f3ec" },
    { "name": "Heading", "text": "#e2231a", "background": "#f6f3ec", "large": true }
  ]
}
```

## Case: auditing my own Behance project
I ran it on the colours of my project
[Accessible AI Design Trends 2027](https://www.behance.net/gallery/260122853/Accessible-AI-Design-Trends-2027).
9 of 10 pairs passed. The footer text (`#8a8a84` on `#f6f3ec`, 3.13:1) failed, and the tool suggested `#6e6e6a`.
A good reminder that even a project about accessibility needs checking.

## Ideas for next steps
- Read colours straight from a Figma variables export
- A Figma plugin version

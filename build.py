#!/usr/bin/env python3
"""Fill src/theme.json with each accent from palette.json, and write the pi themes."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent

MESSAGES = ("userMessageBg", "customMessageBg")
TOOLS = ("toolPendingBg", "toolSuccessBg", "toolErrorBg")
SYNTAX = ("Comment", "Keyword", "Function", "Variable", "String", "Number", "Type", "Operator", "Punctuation")
MARKDOWN = ("mdHeading", "mdLink", "mdLinkUrl", "mdCode", "mdCodeBlock")
MARKS = ("mdQuote", "mdListBullet", "mdCodeBlockBorder")
SIGNALS = ("success", "error", "warning", "toolDiffAdded", "toolDiffRemoved", "bashMode")

# The text pi draws on each background, and the least WCAG contrast it must keep there. "" is the page.
READABLE = [
    (("text",), ("", "selectedBg"), 7),
    (("userMessageText",), ("userMessageBg",), 7),
    (("customMessageText",), ("customMessageBg",), 7),
    (("toolTitle",), TOOLS, 7),
    (("accent", "muted", "dim"), ("", "selectedBg", "customMessageBg", *TOOLS), 4.5),
    (("thinkingText", "borderAccent"), ("",), 4.5),
    (("customMessageLabel",), ("customMessageBg",), 4.5),
    (("toolOutput", "toolDiffContext"), ("", *TOOLS), 4.5),
    (MARKDOWN, ("", *MESSAGES), 4.5),
    (MARKS, ("", "customMessageBg"), 4.5),
    (MARKS, ("userMessageBg",), 4),
    (tuple(f"syntax{token}" for token in SYNTAX), ("", *MESSAGES, *TOOLS), 4.5),
    (("searchMatchText",), ("searchMatchBg",), 4.5),
    (SIGNALS, ("",), 4.5),
    # The signal colors mark whole lines rather than tokens in code, so they may go a little lower on a panel.
    (SIGNALS, TOOLS, 3.9),
]


def blend(hex_color, page):
    """The color seen when a hex, possibly with transparency, lies over the page."""
    channels = [int(hex_color[i : i + 2], 16) / 255 for i in range(1, len(hex_color), 2)]
    alpha = channels.pop() if len(channels) == 4 else 1
    return [c * alpha + p * (1 - alpha) for c, p in zip(channels, page)]


def contrast(a, b):
    def luminance(rgb):
        r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


def check(name, text, background, least):
    ratio = contrast(blend(text, [0, 0, 0]), blend(background, [0, 0, 0]))
    if ratio < least:
        raise SystemExit(f"{name} is only {ratio:.2f}:1, below {least}")


def variants():
    """Every accent in light and dark: its name, mode and colors."""
    palette = json.loads((ROOT / "palette.json").read_text())
    roles = json.loads((ROOT / "src/roles.json").read_text())
    for accent, modes in palette["accent"].items():
        for mode, shades in modes.items():
            colors = {f"gray-{step}": color["hex"] for step, color in palette["gray"].items()}
            colors |= {name: color["hex"] for name, color in shades.items()}
            colors |= {name: color[mode]["hex"] for name, color in palette["signal"].items()}
            colors["highlight"] = palette["highlight"][mode]["hex"]
            colors |= {role: colors[value] for role, value in roles[mode].items()}
            yield f"knurl-{accent}-{mode}", mode, colors


def fill(template, colors):
    """The template with its colors, each made opaque over the page: pi has no transparency."""

    def opaque(match):
        channels = blend(colors[match[1]] + (match[2] or ""), blend(colors["editor"], [0, 0, 0]))
        return "#" + "".join(f"{round(channel * 255):02x}" for channel in channels)

    return re.sub(r"\{([a-z0-9-]+)\}([0-9a-f]{2})?", opaque, template)


template = (ROOT / "src/theme.json").read_text()
(ROOT / "themes").mkdir(exist_ok=True)
for name, mode, colors in variants():
    look = json.loads(fill(template, colors))
    for texts, backgrounds, least in READABLE:
        for text in texts:
            for background in backgrounds:
                behind = look["colors"][background] if background else colors["editor"]
                check(f"{name}: {text} on {background or 'the page'}", look["colors"][text], behind, least)
    # What you said has to stand apart from the page and from what the tools did.
    check(f"{name}: your messages on the page", look["colors"]["userMessageBg"], colors["editor"], 1.25)
    for background in "toolPendingBg", "toolSuccessBg":
        check(f"{name}: your messages beside {background}", look["colors"]["userMessageBg"], look["colors"][background], 1.1)
    theme = {"$schema": "https://pi.dev/schemas/theme.schema.json", "name": name, "appearance": mode} | look
    (ROOT / "themes" / f"{name}.json").write_text(json.dumps(theme, indent="\t") + "\n")
    print(name)

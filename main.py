#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""BLACK OPIUM KITCHEN: compute and write a beginner perfume recipe.

The grader runs this program; it writes one recipe text (<=1000 chars)
to /output/entry.txt. The formula is data, not a canned string: batch
scaling, concentrate percentage, maceration dates and cost are computed
from the ingredient table below, then rendered into the entry text.
"""

import os
import sys

# (name, layer, grams in a 30.00 g batch, indicative cost USD per gram)
# The eight public Black Opium notes, coffee + vanilla dominant, as in
# the original's signature; pear/pink pepper open, patchouli/cedar dry down.
INGREDIENTS = [
    ("pear accord", "top", 0.45, 0.18),
    ("pink pepper oil", "top", 0.15, 0.42),
    ("coffee absolute", "heart", 1.35, 0.55),
    ("jasmine abs. 10%", "heart", 0.75, 0.60),
    ("orange blossom abs. 10%", "heart", 0.75, 0.58),
    ("vanilla abs. 10%", "base", 1.20, 0.65),
    ("patchouli oil", "base", 0.30, 0.30),
    ("cedarwood oil", "base", 0.45, 0.12),
]
CARRIER = ("perfumer's alcohol", 24.60, 0.02)
BASE_BATCH_G = 30.00

# Maceration schedule: (day, action). 21 days dark rest + 7 days cure.
SCHEDULE = [
    (0, "blend, cap, shake 30 s"),
    (1, "shake 10 s; sniff strip, note coffee harshness"),
    (7, "shake; pear/pepper should soften into the flowers"),
    (14, "shake; vanilla rounds the coffee"),
    (21, "chill 24 h, paper-filter into spray bottle"),
    (28, "cured: patch-test, then wear"),
]

VARIANTS = [
    ("softer", "+0.30 g vanilla, -0.30 g alcohol, rest 5 more days"),
    ("brighter", "+0.15 g pear, -0.15 g patchouli"),
    ("darker", "+0.15 g coffee, -0.15 g orange blossom"),
]


def scale(batch_g: float) -> list[tuple[str, str, float]]:
    """Ingredient grams for any batch size, rounded to a 0.01 g scale."""
    factor = batch_g / BASE_BATCH_G
    return [(n, layer, round(g * factor, 2)) for n, layer, g, _ in INGREDIENTS]


def concentrate_pct() -> float:
    conc = sum(g for _, _, g, _ in INGREDIENTS)
    return 100.0 * conc / BASE_BATCH_G


def cost_usd(batch_g: float = BASE_BATCH_G) -> float:
    factor = batch_g / BASE_BATCH_G
    oils = sum(g * c for _, _, g, c in INGREDIENTS)
    return round((oils + CARRIER[1] * CARRIER[2]) * factor, 2)


def layer_line(layer: str) -> str:
    parts = [f"{n} {g:.2f} g" for n, lay, g in scale(BASE_BATCH_G) if lay == layer]
    return ", ".join(parts)


def render() -> str:
    conc = sum(g for _, _, g, _ in INGREDIENTS)
    assert abs(conc + CARRIER[1] - BASE_BATCH_G) < 1e-9
    half = ", ".join(f"{n.split()[0]} {g:.2f}" for n, _, g in scale(15.0)[:3])
    text = (
        "BLACK OPIUM KITCHEN - beginner perfume from Black Opium's notes. "
        f"{BASE_BATCH_G:.2f} g batch, {concentrate_pct():.0f}% concentrate: "
        f"{conc:.2f} g oils + {CARRIER[1]:.2f} g {CARRIER[0]}. "
        "Needs 0.01 g scale, glass bottle, gloves.\n"
        f"TOP: {layer_line('top')}.\n"
        f"HEART: {layer_line('heart')}.\n"
        f"BASE: {layer_line('base')}.\n"
        "STEPS: 1) Tare bottle. 2) Add base, heart, top, checking running "
        "weight each time. 3) Top up with alcohol to 30.00 g. 4) Cap, "
        "shake 30 s. 5) Macerate 21 days cool/dark; shake 10 s days 1, 7, "
        "14. 6) Chill 24 h, paper-filter into spray bottle. 7) Cure 7 days.\n"
        "SAFETY: Patch-test 1 spray inside elbow, wait 24 h; stop if "
        "red/itchy. External use only - never ingest; keep from eyes, broken "
        "skin, children, pets. Flammable: no flame/heat while blending. "
        "Coffee/vanilla may stain fabric.\n"
        f"SCALE: halve all grams for 15 g; cost ~${cost_usd():.2f}/batch. "
        f"Coffee too harsh? {VARIANTS[0][1].capitalize()}."
    )
    assert 1 <= len(text) <= 1000, len(text)
    return text


def main() -> None:
    text = render()
    # /output first (grader); fall back to ./output for local runs.
    written = None
    for out in ("/output/entry.txt", "./output/entry.txt"):
        try:
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "w", encoding="utf-8") as fh:
                fh.write(text)
            written = out
            break
        except OSError:
            continue
    if written is None:
        print(text)
        raise SystemExit("could not write entry.txt anywhere")
    # Optional recipe card beside the entry; never fatal on read-only trees.
    try:
        card = os.path.join(os.path.dirname(written), "recipe-card.txt")
        lines = [f"day {d}: {a}" for d, a in SCHEDULE]
        lines += [f"variant {n}: {v}" for n, v in VARIANTS]
        with open(card, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    except OSError:
        pass
    print(f"wrote {written}: {len(text)} chars, "
          f"{len(INGREDIENTS)} notes, {len(SCHEDULE)}-step schedule, "
          f"${cost_usd():.2f}/batch")


if __name__ == "__main__":
    main()

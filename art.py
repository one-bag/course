"""Every drawing on the site, as inline SVG written by hand.

Nothing here is a picture file: the icons, the eight drawings of the week and
the bag are a few shapes each, coloured by the stylesheet. That is why they
follow the light and the dark theme, and why they stay sharp at any size.

    icon("search")            a 24 px line icon, the colour of the text around it
    stop("tree")              one of the eight drawings of the week
    bag()                     the bag, the mascot of the course
    loop()                    the loop of the course logo

Colours come from classes, set in theme/style.css under ".art":
    s sky   l lime   o orange   n navy   p paper   k ink line   f faint
"""

from __future__ import annotations

import html


def _svg(view: str, body: str, cls: str, label: str | None = None) -> str:
    aria = (f'role="img" aria-label="{html.escape(label)}"' if label
            else 'aria-hidden="true" focusable="false"')
    return f'<svg class="{cls}" viewBox="{view}" {aria}>{body}</svg>'


# ------------------------------------------------------------------ icons --
# 24 by 24, drawn with a 1.8 line. The stylesheet gives them the stroke.

ICONS = {
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/>',
    "moon": '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
    "copy": '<rect x="8.5" y="8.5" width="11" height="11" rx="2.5"/><path d="M15.5 8.5V6.5a2 2 0 0 0-2-2h-7a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h2"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3.2 2"/>',
    "right": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "left": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "down": '<path d="M6 9.5l6 6 6-6"/>',
    "download": '<path d="M12 4v11M7 10.5l5 5 5-5M5 20h14"/>',
    "coffee": '<path d="M5 9h11v5a5 5 0 0 1-5 5h-1a5 5 0 0 1-5-5zM16 10.5h1.5a2.5 2.5 0 0 1 0 5H16M8 3.5v2M12 3.5v2"/>',
    "lunch": '<path d="M7 3v7a2 2 0 0 0 2 2v9M5 3v5M9 3v5M16 21V3c-2.5 1.5-3.5 4-3.5 7.5 0 1.5 1 2.5 3.5 2.5"/>',
    "terminal": '<rect x="3" y="4.5" width="18" height="15" rx="3"/><path d="M7 10l3 2.5L7 15M12.5 15H17"/>',
    "slides": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M12 16v4M8 20h8M7.5 12l3-3 2.5 2 3.5-3.5"/>',
    "pin": '<path d="M12 21s6.5-5.6 6.5-11a6.5 6.5 0 0 0-13 0c0 5.400 6.500 11 6.500 11z"/><circle cx="12" cy="10" r="2.400"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M3.500 10h17M8 3v4M16 3v4"/>',
    "folder": '<path d="M3.500 7.500a2 2 0 0 1 2-2h4l2 2.500h7a2 2 0 0 1 2 2V17a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/>',
    "eye": '<path d="M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12z"/><circle cx="12" cy="12" r="2.800"/>',
    "question": '<circle cx="12" cy="12" r="8.500"/><path d="M9.500 9.500a2.500 2.500 0 1 1 3.700 2.200c-.8.5-1.200 1-1.200 1.800M12 16.800v.2"/>',
    "list": '<path d="M9 6.500h11M9 12h11M9 17.500h11M4.500 6.500h.01M4.500 12h.01M4.500 17.500h.01"/>',
    "tools": '<path d="M14.500 6.500a4 4 0 0 0-5.300 5.300L4 17l3 3 5.200-5.200a4 4 0 0 0 5.300-5.300L15 12l-3-3z"/>',
    "people": '<circle cx="9" cy="8.500" r="3.200"/><path d="M3 19.500c.5-3.500 3-5 6-5s5.500 1.500 6 5M16 5.600a3.200 3.200 0 0 1 0 5.800M18 14.800c1.700.7 2.700 2.200 3 4.700"/>',
    "book": '<path d="M12 6.500C10 5 7 4.500 4 5v13.500c3-.5 6 0 8 1.500 2-1.500 5-2 8-1.500V5c-3-.5-6 0-8 1.500zM12 6.500V20"/>',
    "external": '<path d="M14 5h5v5M19 5l-8 8M17 14v4a1.500 1.500 0 0 1-1.500 1.500h-9A1.500 1.500 0 0 1 5 18V9a1.500 1.500 0 0 1 1.500-1.500H10"/>',
    "home": '<path d="M4 11l8-7 8 7M6 9.500V19.500h12V9.500M10 19.500v-5h4v5"/>',
    "flag": '<path d="M5 21V4M5 5h11l-2 3.500 2 3.500H5"/>',
    "laptop": '<rect x="5" y="5" width="14" height="10" rx="2"/><path d="M3 18.500h18"/>',
    "server": '<rect x="4" y="4" width="16" height="7" rx="2"/><rect x="4" y="13" width="16" height="7" rx="2"/><path d="M7.500 7.500h.01M7.500 16.500h.01M11 7.500h5.500M11 16.500h5.500"/>',
    "data": '<ellipse cx="12" cy="6.500" rx="7.500" ry="3"/><path d="M4.500 6.500v11c0 1.700 3.400 3 7.500 3s7.500-1.300 7.500-3v-11M4.500 12c0 1.700 3.400 3 7.500 3s7.500-1.300 7.500-3"/>',
    "edit": '<path d="M4 20l1-4.500L16 4.500l3.500 3.500L8.500 19zM14 6.500l3.500 3.500"/>',
    "zoom": '<circle cx="11" cy="11" r="6.500"/><path d="M16 16l4.500 4.500M11 8.500v5M8.500 11h5"/>',
}


def icon(name: str, cls: str = "") -> str:
    return _svg("0 0 24 24", ICONS[name], ("ic " + cls).strip())


# ---------------------------------------------- the eight stops of the week --
# 80 by 64. One drawing for each pair of theory and practical: what the
# sequence looks like at that point of the week, from loose reads to a tree.

STOPS = {
    # loose reads, and a check: quality control
    "reads": (
        '<rect class="s" x="5" y="7" width="34" height="8" rx="4"/>'
        '<rect class="l" x="22" y="19" width="38" height="8" rx="4"/>'
        '<rect class="s" x="9" y="31" width="27" height="8" rx="4"/>'
        '<rect class="f" x="3" y="43" width="22" height="8" rx="4"/>'
        '<rect class="o" x="29" y="43" width="18" height="8" rx="4"/>'
        '<rect class="f" x="14" y="55" width="26" height="6" rx="3"/>'
        '<circle class="p k" cx="62" cy="46" r="12.500"/>'
        '<path class="kl" d="M56 46.500l4.300 4.300 7.700-8.800"/>'
    ),
    # reads against a reference, with one column that differs
    "snps": (
        '<rect class="n" x="5" y="7" width="70" height="7" rx="3.500"/>'
        '<rect class="s" x="5" y="22" width="48" height="7" rx="3.500"/>'
        '<rect class="s" x="24" y="33" width="51" height="7" rx="3.500"/>'
        '<rect class="s" x="11" y="44" width="46" height="7" rx="3.500"/>'
        '<rect class="s" x="33" y="55" width="38" height="6" rx="3"/>'
        '<rect class="o" x="41" y="20.500" width="8" height="10" rx="2.500"/>'
        '<rect class="o" x="41" y="31.500" width="8" height="10" rx="2.500"/>'
        '<rect class="o" x="41" y="42.500" width="8" height="10" rx="2.500"/>'
        '<rect class="o" x="41" y="53.500" width="8" height="9" rx="2.500"/>'
    ),
    # overlapping pieces become one contig
    "assembly": (
        '<rect class="s" x="5" y="6" width="30" height="8" rx="4"/>'
        '<rect class="l" x="25" y="17" width="30" height="8" rx="4"/>'
        '<rect class="o" x="45" y="28" width="30" height="8" rx="4"/>'
        '<path class="k" d="M40 41v8M35.500 45l4.500 4.500 4.500-4.500"/>'
        '<rect class="n" x="5" y="53" width="70" height="8" rx="4"/>'
    ),
    # an assembly graph with a bubble: the place where an assembly goes wrong
    "graph": (
        '<path class="ws" d="M7 32h17"/>'
        '<path class="wl" d="M24 32c7-19 25-19 32 0"/>'
        '<path class="wo" d="M24 32c7 19 25 19 32 0"/>'
        '<path class="ws" d="M56 32h17"/>'
        '<circle class="n" cx="24" cy="32" r="5"/><circle class="n" cx="56" cy="32" r="5"/>'
        '<circle class="p" cx="24" cy="32" r="1.800"/><circle class="p" cx="56" cy="32" r="1.800"/>'
    ),
    # genes present and absent across genomes: core on the left, accessory on the right
    "pangenome": "".join(
        f'<rect class="{"n" if c < 2 else ("l" if on else "e")}" x="{5 + c * 12}" y="{9 + r * 12}" '
        f'width="10" height="10" rx="2.500"/>'
        for r, row in enumerate(["111010", "110110", "111101", "110010"])
        for c, on in enumerate(int(ch) for ch in row)
    ),
    # two genomes side by side, with one block the other way round
    "align": (
        '<path class="s r" d="M5 16h22v32H5z"/>'
        '<path class="l r" d="M30 16h20l25 32H55z"/>'
        '<path class="o r" d="M53 16h22L52 48H30z"/>'
        '<rect class="s" x="5" y="9" width="22" height="8" rx="2.500"/>'
        '<rect class="l" x="30" y="9" width="20" height="8" rx="2.500"/>'
        '<rect class="o" x="53" y="9" width="22" height="8" rx="2.500"/>'
        '<rect class="s" x="5" y="47" width="22" height="8" rx="2.500"/>'
        '<rect class="o" x="30" y="47" width="22" height="8" rx="2.500"/>'
        '<rect class="l" x="55" y="47" width="20" height="8" rx="2.500"/>'
    ),
    # a plasmid with a resistance gene, and a typing profile beside it
    "typing": (
        '<circle class="wn" cx="29" cy="32" r="20"/>'
        '<path class="wo" d="M29 12a20 20 0 0 1 19 14"/>'
        '<path class="wl" d="M12.500 43.500A20 20 0 0 0 29 52"/>'
        '<rect class="s" x="60" y="8" width="13" height="10" rx="2.500"/>'
        '<rect class="l" x="60" y="21" width="13" height="10" rx="2.500"/>'
        '<rect class="s" x="60" y="34" width="13" height="10" rx="2.500"/>'
        '<rect class="o" x="60" y="47" width="13" height="10" rx="2.500"/>'
    ),
    # a tree, its tips coloured by where the isolates came from
    "tree": (
        '<path class="k" d="M6 32h12M18 15v33M18 15h14M32 7v16M32 7h28M32 23h19M18 48h22M40 40v16M40 40h25M40 56h14"/>'
        '<circle class="s" cx="63" cy="7" r="4.500"/><circle class="s" cx="54" cy="23" r="4.500"/>'
        '<circle class="l" cx="68" cy="40" r="4.500"/><circle class="o" cx="57" cy="56" r="4.500"/>'
    ),
}


def stop(name: str, label: str | None = None) -> str:
    return _svg("0 0 80 64", STOPS[name], "art art--stop", label)


# ---------------------------------------------------------------- the loop --
# The lemniscate of the course logo, the one in the favicon.

LOOP = "M32 32C26.500 20.500 11 21 11 32s15.500 11.500 21 0c5.500-11.500 21-11 21 0s-15.500 11.500-21 0Z"


def loop(cls: str = "loop", uid: str = "lg") -> str:
    return (f'<svg class="{cls}" viewBox="6 16 52 32" aria-hidden="true" focusable="false">'
            f'<defs><linearGradient id="{uid}" x1="0" y1="1" x2="1" y2="0">'
            '<stop offset="0" stop-color="#94c428"/><stop offset=".5" stop-color="#0d8fe3"/>'
            '<stop offset="1" stop-color="#fd9411"/></linearGradient></defs>'
            f'<path d="{LOOP}" fill="none" stroke="url(#{uid})" stroke-width="6.500" stroke-linecap="round"/>'
            '</svg>')


# ----------------------------------------------------------------- the bag --
# The mascot: a small backpack, drawn like a sticker with a white edge. It
# carries the week: it shows where the course is and waits on empty pages.

# The pieces that come out of the bag, or go into it: short reads, as in the
# drawings of the stops. For each: colour, x, width, drift, turn, delay.
_BAG_READS = [("s", 50, 18, -22, -24, 0.0), ("l", 54, 14, 15, 18, 0.9), ("o", 52, 16, -6, 10, 1.8),
              ("n", 56, 12, 27, 30, 2.7), ("s", 51, 15, -31, -36, 3.6)]


def _bag_shapes(mood: str) -> str:
    """The bag, in pieces that the stylesheet can move on their own: the two side
    pockets are its arms, the eyes blink and look about, and short reads leave it
    (happy) or are packed into it (busy). Asleep, it breathes and snores."""
    eyes = ('<g class="bag__look"><g class="bag__eyes">'
            '<g class="bag__eye"><circle class="bn" cx="45" cy="86" r="5.400"/>'
            '<circle class="bw" cx="47" cy="84" r="1.900"/></g>'
            '<g class="bag__eye bag__eye--r"><circle class="bn" cx="75" cy="86" r="5.400"/>'
            '<circle class="bw" cx="77" cy="84" r="1.900"/></g></g></g>')
    face = {
        "happy": eyes + '<path class="bn bag__mouth" d="M52.500 93.500h15a7.500 7.500 0 0 1-15 0z"/>',
        "busy": ('<path class="bk" d="M39.500 87q5.500-6 11 0M69.500 87q5.500-6 11 0"/>'
                 '<path class="bk" d="M54 96q6 3.500 12 0"/>'),
        "sleepy": ('<path class="bk" d="M39.500 85q5.500 5 11 0M69.500 85q5.500 5 11 0"/>'
                   '<ellipse class="bn bag__snore" cx="60" cy="97" rx="3" ry="2.600"/>'),
    }[mood]
    extra = ""
    if mood in ("happy", "busy"):
        extra = "".join(
            f'<rect class="bag__r bag__r--{c}" x="{x}" y="22" width="{w}" height="5" rx="2.500" '
            f'style="--dx:{dx}px;--rot:{rot}deg;--d:{d}s"/>' for c, x, w, dx, rot, d in _BAG_READS)
    if mood == "sleepy":
        extra = "".join(
            f'<path class="bag__z" d="M{x} {y}h{w}l-{w} {w + 1}h{w}" style="--d:{d}s"/>'
            for x, y, w, d in ((88, 26, 6, 0.0), (94, 20, 7, 1.7), (99, 13, 8, 3.4)))
    return (
        # the side pockets, behind the body
        '<rect class="bl bag__arm bag__arm--l" x="10" y="60" width="18" height="38" rx="8"/>'
        '<rect class="bl bag__arm bag__arm--r" x="92" y="60" width="18" height="38" rx="8"/>'
        # the handle
        '<path class="bh bag__handle" d="M46 27c0-17 28-17 28 0"/>'
        # what leaves the bag or goes into it, behind the body so it comes out of the top
        + extra +
        # the body
        '<rect class="bb" x="21" y="24" width="78" height="92" rx="24"/>'
        # the flap
        '<path class="bf" d="M21 54v-6a24 24 0 0 1 24-24h30a24 24 0 0 1 24 24v6c0 8-12 13.500-39 13.500S21 62 21 54z"/>'
        # the buckle
        '<rect class="bo" x="53" y="59" width="14" height="13" rx="3.500"/>'
        # the cheeks
        '<ellipse class="bc" cx="35" cy="95" rx="4.600" ry="3"/>'
        '<ellipse class="bc" cx="85" cy="95" rx="4.600" ry="3"/>'
        + face
    )


def bag(mood: str = "happy", cls: str = "", label: str | None = None) -> str:
    # the white edge of the sticker: the same pieces, so each moves with its own
    edge = ('<g class="bag__edge">'
            '<rect class="bag__arm bag__arm--l" x="10" y="60" width="18" height="38" rx="8"/>'
            '<rect class="bag__arm bag__arm--r" x="92" y="60" width="18" height="38" rx="8"/>'
            '<path class="bag__handle" d="M46 27c0-17 28-17 28 0" fill="none"/>'
            '<rect x="21" y="24" width="78" height="92" rx="24"/></g>')
    body = ('<ellipse class="bag__shadow" cx="60" cy="122" rx="31" ry="3.200"/>'
            '<g class="bag__all">' + edge + _bag_shapes(mood) + '</g>')
    return _svg("0 0 120 126", body, f"bag bag--{mood} {cls}".strip(), label)

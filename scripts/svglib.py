"""Tiny helpers for hand-built animated SVGs (SMIL + CSS). Everything is self-contained:
no external fonts/images, so GitHub's image proxy renders them exactly as built."""
import html

FONT = ("ui-monospace,'SF Mono','JetBrains Mono',Menlo,Consolas,"
        "'DejaVu Sans Mono','Liberation Mono',monospace")
CYAN, RED, AMBER, GREEN = "#00e5ff", "#ff2e4d", "#ffb300", "#39ff88"
TEXT, MUTED, DIM = "#c9d6e8", "#6b7f99", "#0f3a52"

_n = [0]


def uid(p="u"):
    _n[0] += 1
    return f"{p}{_n[0]}"


def esc(s):
    return html.escape(str(s), quote=True)


def tw(s, size, cw=0.6):
    return len(s) * size * cw


def T(x, y, s, size=14, fill=TEXT, cw=0.6, weight=None, anchor="start",
      opacity=None, cls=None, extra=""):
    """Text with a forced width (textLength) so layout is identical on every OS/font."""
    w = tw(s, size, cw)
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    a = (f'<text x="{x:.1f}" y="{y}" font-size="{size}" fill="{fill}" '
         f'textLength="{w:.1f}" lengthAdjust="spacingAndGlyphs"')
    if weight:
        a += f' font-weight="{weight}"'
    if opacity is not None:
        a += f' opacity="{opacity}"'
    if cls:
        a += f' class="{cls}"'
    if extra:
        a += " " + extra
    return a + f">{esc(s)}</text>"


def kt(vals):
    return ";".join(f"{v:.4f}" for v in vals)


BASE_CSS = (
    ".blink{animation:blink 1s steps(1) infinite}"
    "@keyframes blink{50%{opacity:0}}"
    "@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}"
    ".pulse{animation:pulse 2.4s ease-in-out infinite}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)

DEFS_COMMON = (
    '<linearGradient id="bgp" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#070c18"/><stop offset="1" stop-color="#0a1628"/></linearGradient>'
    '<filter id="glow" x="-60%" y="-60%" width="220%" height="220%">'
    '<feGaussianBlur stdDeviation="3" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    '<filter id="blur6" x="-30%" y="-30%" width="160%" height="160%">'
    '<feGaussianBlur stdDeviation="6"/></filter>'
    '<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">'
    '<path d="M32 0H0V32" fill="none" stroke="#12324c" stroke-width="1" opacity=".55"/></pattern>'
)


def svg_doc(w, h, body, css="", defs="", title=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}" '
        f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
        f"<defs>{DEFS_COMMON}{defs}<style>{BASE_CSS}{css}</style></defs>{body}</svg>"
    )


def panel(w, h, rx=14, stroke=DIM, grid=True):
    s = (f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#bgp)"/>')
    if grid:
        s += f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#grid)" opacity=".5"/>'
    s += (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{rx}" fill="none" '
          f'stroke="{stroke}" stroke-opacity=".9"/>')
    return s


def win(on, off, loop):
    """<animate> that shows its parent between `on` and `off` seconds of a `loop`-second cycle."""
    return (f'<animate attributeName="opacity" dur="{loop}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{kt([0, on / loop, off / loop, 1])}" values="0;1;0;0"/>')


def reveal(content, on, off, loop, fade=0.25, slide=0, base=1):
    """Fade (and optionally slide) content in at `on`, out at `off` inside a looping cycle."""
    off = min(off, loop - fade - 0.01)
    kts = [0, on / loop, (on + fade) / loop, off / loop, (off + fade) / loop, 1]
    g = (f'<g{"" if base else " opacity=\"0\""}><animate attributeName="opacity" dur="{loop}s" repeatCount="indefinite" '
         f'keyTimes="{kt(kts)}" values="0;0;1;1;0;0"/>')
    if slide:
        g += (f'<animateTransform attributeName="transform" type="translate" dur="{loop}s" '
              f'repeatCount="indefinite" keyTimes="{kt(kts)}" '
              f'values="{slide} 0;{slide} 0;0 0;0 0;0 0;0 0"/>')
    return g + content + "</g>"


def typed(x, y, s, size, fill, t0, tt, t_off, loop, cw=0.6, weight=None,
          cursor=CYAN, cursor_on=True, hold=None):
    """Typewriter: char-by-char reveal starting at t0 (seconds) taking tt seconds,
    erased at t_off, inside a looping cycle of `loop` seconds."""
    n = len(s)
    cwp = size * cw
    cid = uid("tc")
    times, widths = [0.0], [0.0]
    for j in range(1, n + 1):
        times.append((t0 + j * tt / n) / loop)
        widths.append(j * cwp)
    times += [t_off / loop, 1.0]
    widths += [0.0, 0.0]
    clip = (f'<clipPath id="{cid}"><rect x="{x-1:.1f}" y="{y-size*1.05:.1f}" height="{size*1.45:.1f}" width="{n * cwp:.1f}">'
            f'<animate attributeName="width" dur="{loop}s" repeatCount="indefinite" calcMode="discrete" '
            f'keyTimes="{kt(times)}" values="{";".join(f"{v:.1f}" for v in widths)}"/></rect></clipPath>')
    txt = T(x, y, s, size, fill, cw, weight=weight)
    out = clip + f'<g clip-path="url(#{cid})">{txt}</g>'
    if cursor_on:
        xs = [x + w for w in widths]
        c_off = t_off if hold is None else min(t0 + tt + hold, t_off)
        cur = (f'<g opacity="0">{win(max(t0 - 0.05, 0), c_off, loop)}'
               f'<rect class="blink" y="{y-size*0.95:.1f}" width="{cwp*0.75:.1f}" height="{size*1.1:.1f}" fill="{cursor}" x="{x:.1f}">'
               f'<animate attributeName="x" dur="{loop}s" repeatCount="indefinite" calcMode="discrete" '
               f'keyTimes="{kt(times)}" values="{";".join(f"{v:.1f}" for v in xs)}"/></rect></g>')
        out += cur
    return out

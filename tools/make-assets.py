"""Generate the self-hosted SVG assets for Nadeem's GitHub profile README.

Outputs (into ../readme/assets):
  header.svg      - animated banner: name, typing roles, idea->ship route, Rumi in a shipping box
  rumi-badge.svg  - Rumi's swinging staff ID badge
  footer.svg      - sign-off strip with a little truck

Fonts are subset and embedded as base64 so the SVGs look identical everywhere
(GitHub renders README images in a sandbox that can't fetch web fonts).

Want different typing phrases or colours? Edit PHRASES / the palette below, then:
    npm i --no-save @fontsource/space-grotesk @fontsource/jetbrains-mono
    pip install fonttools brotli
    python tools/make-assets.py        # run from the repo root
"""
import base64
import io
import pathlib

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).parent
OUT = ROOT.parent / "assets"
OUT.mkdir(parents=True, exist_ok=True)
FONTS = pathlib.Path.cwd() / "node_modules" / "@fontsource"

# ---------------------------------------------------------------- palette
NAVY_0 = "#0B1020"
NAVY_1 = "#1B1742"
CREAM = "#FBF1E3"
PEACH = "#FFC58A"
ORANGE = "#F97316"
SKY = "#38BDF8"
MUTED = "#8B93B5"
KRAFT = "#C98B4F"
KRAFT_DK = "#9E6634"
KRAFT_LT = "#DDA567"
SEAL = "#4A3226"  # Siamese seal-point brown
SEAL_DK = "#2B1B14"
FUR = "#F3E4CF"


# ---------------------------------------------------------------- fonts
def font_face(family: str, path: pathlib.Path, weight: int, text: str) -> str:
    font = TTFont(path)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(sorted(set(text))))
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return (
        f"@font-face{{font-family:'{family}';font-weight:{weight};"
        f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
    )


ASCII = "".join(chr(c) for c in range(32, 127)) + "·→•—"


def fonts_css(text_display: str, text_mono: str) -> str:
    sg = FONTS / "space-grotesk" / "files"
    jb = FONTS / "jetbrains-mono" / "files"
    return "".join(
        [
            font_face("SG", sg / "space-grotesk-latin-700-normal.woff2", 700, text_display),
            font_face("SG", sg / "space-grotesk-latin-500-normal.woff2", 500, text_display),
            font_face("JB", jb / "jetbrains-mono-latin-400-normal.woff2", 400, text_mono),
            font_face("JB", jb / "jetbrains-mono-latin-700-normal.woff2", 700, text_mono),
        ]
    )


BASE_CSS = """
.sg{font-family:'SG','Space Grotesk','Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif}
.jb{font-family:'JB','JetBrains Mono',SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace}
"""


# ---------------------------------------------------------------- drawing helpers
def cat_head(cx: float, cy: float, uid: str, blink_begin: str = "0s") -> str:
    """A Siamese cat head (seal point, blue eyes) centred at (cx, cy).

    Head spans roughly cx±66 horizontally, cy-62..cy+60 vertically, ears to cy-92.
    """
    def eye(ex: float, tilt: float) -> str:
        return f"""
      <g transform="translate({ex} {cy - 4}) rotate({tilt})">
        <g>
          <animateTransform attributeName="transform" type="scale" dur="5.2s" begin="{blink_begin}"
            repeatCount="indefinite" values="1 1;1 1;1 0.08;1 1;1 1" keyTimes="0;0.9;0.93;0.96;1"/>
          <ellipse rx="14" ry="10.5" fill="url(#eye{uid})"/>
          <ellipse rx="3.4" ry="8.2" fill="#0A0A14"/>
          <circle cx="4.5" cy="-4" r="2.6" fill="#fff"/>
          <circle cx="-4" cy="3.5" r="1.2" fill="#fff" opacity=".7"/>
        </g>
      </g>"""

    x, y = cx, cy
    return f"""
    <g>
      <!-- ears -->
      <path d="M{x-58} {y-22} L{x-60} {y-88} Q{x-58} {y-96} {x-50} {y-91} L{x-12} {y-56} Z" fill="{SEAL}"/>
      <path d="M{x+58} {y-22} L{x+60} {y-88} Q{x+58} {y-96} {x+50} {y-91} L{x+12} {y-56} Z" fill="{SEAL}"/>
      <path d="M{x-50} {y-34} L{x-52} {y-78} L{x-24} {y-54} Z" fill="#7A5644"/>
      <path d="M{x+50} {y-34} L{x+52} {y-78} L{x+24} {y-54} Z" fill="#7A5644"/>
      <!-- head -->
      <path d="M{x-66} {y} C{x-66} {y-42} {x-36} {y-64} {x} {y-64} C{x+36} {y-64} {x+66} {y-42} {x+66} {y}
               C{x+66} {y+38} {x+38} {y+60} {x} {y+60} C{x-38} {y+60} {x-66} {y+38} {x-66} {y} Z"
            fill="url(#fur{uid})"/>
      <!-- seal-point mask -->
      <ellipse cx="{x}" cy="{y+14}" rx="48" ry="44" fill="url(#mask{uid})"/>
      <!-- eyes -->
      {eye(x - 25, 12)}
      {eye(x + 25, -12)}
      <!-- nose + mouth -->
      <path d="M{x-7} {y+16} Q{x} {y+13} {x+7} {y+16} L{x} {y+24} Z" fill="{SEAL_DK}"/>
      <path d="M{x} {y+24} Q{x-6} {y+32} {x-12} {y+29} M{x} {y+24} Q{x+6} {y+32} {x+12} {y+29}"
            fill="none" stroke="{SEAL_DK}" stroke-width="2.2" stroke-linecap="round"/>
      <!-- whiskers -->
      <g stroke="#F6EBDD" stroke-width="1.6" stroke-linecap="round" opacity=".75">
        <path d="M{x-30} {y+20} Q{x-60} {y+12} {x-86} {y+12}"/>
        <path d="M{x-30} {y+26} Q{x-60} {y+28} {x-84} {y+36}"/>
        <path d="M{x+30} {y+20} Q{x+60} {y+12} {x+86} {y+12}"/>
        <path d="M{x+30} {y+26} Q{x+60} {y+28} {x+84} {y+36}"/>
      </g>
    </g>"""


def cat_defs(uid: str) -> str:
    return f"""
    <radialGradient id="fur{uid}" cx="50%" cy="38%" r="70%">
      <stop offset="0" stop-color="#FFF8EE"/><stop offset=".7" stop-color="{FUR}"/><stop offset="1" stop-color="#DCC6A8"/>
    </radialGradient>
    <radialGradient id="mask{uid}" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{SEAL_DK}"/><stop offset=".35" stop-color="{SEAL}"/>
      <stop offset=".7" stop-color="{SEAL}" stop-opacity=".55"/><stop offset="1" stop-color="{SEAL}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="eye{uid}" cx="40%" cy="35%" r="70%">
      <stop offset="0" stop-color="#9BE0FF"/><stop offset=".55" stop-color="#3AA0E8"/><stop offset="1" stop-color="#1D5FA8"/>
    </radialGradient>"""


def truck(label: str = "NA") -> str:
    """Little freight truck facing right, ~64x30, origin at the bottom-left of the wheels' baseline."""
    return f"""
      <g>
        <rect x="0" y="-30" width="40" height="22" rx="3" fill="{ORANGE}"/>
        <rect x="0" y="-30" width="40" height="4" rx="2" fill="#FFB46B"/>
        <text x="20" y="-14" text-anchor="middle" class="jb" font-size="9" font-weight="700" fill="{NAVY_0}">{label}</text>
        <path d="M42 -24 H54 L62 -15 V-8 H42 Z" fill="{CREAM}"/>
        <path d="M46 -21 H53 L58 -15 H46 Z" fill="{SKY}"/>
        <rect x="-2" y="-9" width="66" height="3" rx="1.5" fill="#2A2F4A"/>
        <circle cx="11" cy="-4" r="5" fill="#1A1D2E" stroke="{MUTED}" stroke-width="1.5"/>
        <circle cx="29" cy="-4" r="5" fill="#1A1D2E" stroke="{MUTED}" stroke-width="1.5"/>
        <circle cx="53" cy="-4" r="5" fill="#1A1D2E" stroke="{MUTED}" stroke-width="1.5"/>
      </g>"""


def sparkle(x: float, y: float, s: float, delay: float, color: str = PEACH) -> str:
    return f"""
    <path transform="translate({x} {y}) scale({s})" d="M0 -10 Q1.5 -1.5 10 0 Q1.5 1.5 0 10 Q-1.5 1.5 -10 0 Q-1.5 -1.5 0 -10 Z" fill="{color}" opacity="0">
      <animate attributeName="opacity" values="0;1;0" dur="2.8s" begin="{delay}s" repeatCount="indefinite"/>
    </path>"""


# ---------------------------------------------------------------- header
W, H = 1200, 360
PHRASES = [
    "Full-Stack Software Engineer",
    "TypeScript, React, Node.js & Python",
    "Builds open-source LLM tools",
    "Ships code for freight-tech",
    "Personal chef to a Siamese cat",
]
MONO_SIZE = 24
CHAR_W = MONO_SIZE * 0.6  # JetBrains Mono advance = 600/1000 em
TYPE_X = 96
TYPE_Y = 214


def typing_block() -> str:
    """Typewriter effect with discrete SMIL steps: type, hold, delete, next phrase."""
    type_t, hold_t, del_t, gap_t = 0.075, 1.8, 0.03, 0.35
    slots = []
    t = 0.0
    for p in PHRASES:
        n = len(p)
        slots.append((t, n))
        t += n * type_t + hold_t + n * del_t + gap_t
    total = t

    parts = []
    cursor_x_values, cursor_key_times = [], []
    for i, (start, n) in enumerate(slots):
        # discrete timeline of visible character count for this phrase
        times, counts = [0.0], [0]
        for c in range(1, n + 1):
            times.append(start + c * type_t)
            counts.append(c)
        hold_end = start + n * type_t + hold_t
        for c in range(n - 1, -1, -1):
            times.append(hold_end + (n - c) * del_t)
            counts.append(c)
        if start > 0:
            times.insert(1, start)
            counts.insert(1, 0)
        kt = ";".join(f"{x / total:.5f}" for x in times)
        widths = ";".join(f"{c * CHAR_W:.2f}" for c in counts)
        parts.append(
            f"""
    <clipPath id="tc{i}"><rect x="{TYPE_X}" y="{TYPE_Y - 26}" height="36" width="0">
      <animate attributeName="width" dur="{total:.3f}s" repeatCount="indefinite" calcMode="discrete"
        keyTimes="{kt}" values="{widths}"/></rect></clipPath>"""
        )
        for x, c in zip(times, counts):
            cursor_key_times.append(x)
            cursor_x_values.append(TYPE_X + c * CHAR_W)

    # cursor: merge every phrase's timeline into one, sorted, de-duplicated
    merged = sorted(zip(cursor_key_times, cursor_x_values))
    dedup = []
    for k, v in merged:
        if dedup and abs(dedup[-1][0] - k) < 1e-9:
            # prefer the value of the phrase that is active (non-zero width)
            if v > dedup[-1][1]:
                dedup[-1] = (k, v)
            continue
        dedup.append((k, v))
    kt = ";".join(f"{k / total:.5f}" for k, _ in dedup)
    xs = ";".join(f"{v + 2:.2f}" for _, v in dedup)

    texts = "".join(
        f'<text x="{TYPE_X}" y="{TYPE_Y}" clip-path="url(#tc{i})" class="jb" font-size="{MONO_SIZE}" fill="{CREAM}">{p.replace("&", "&amp;")}</text>'
        for i, p in enumerate(PHRASES)
    )
    cursor = f"""
    <rect y="{TYPE_Y - 20}" width="12" height="25" rx="2" fill="{SKY}">
      <animate attributeName="x" dur="{total:.3f}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{xs}"/>
      <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/>
    </rect>"""
    return "<defs>" + "".join(parts) + "</defs>" + texts + cursor


def route_block() -> str:
    """Dashed idea -> build -> ship -> repeat route with a truck driving along it."""
    y = 300
    x0, x1 = 64, 790
    dur = 9.0
    stops = [(110, "idea"), (330, "build"), (550, "ship"), (750, "repeat")]
    out = [
        f'<path d="M{x0} {y} H{x1}" stroke="#2E3560" stroke-width="3" stroke-linecap="round"/>',
        f'<path d="M{x0} {y} H{x1}" stroke="{MUTED}" stroke-width="2" stroke-dasharray="2 10" stroke-linecap="round" opacity=".6"/>',
    ]
    truck_start, truck_end = x0 - 70, x1 + 20
    travel = 0.85  # fraction of the loop spent driving; the rest it is off-stage
    for sx, label in stops:
        # moment the truck's nose reaches the stop
        frac = ((sx - 62) - truck_start) / (truck_end - truck_start) * travel
        frac = max(0.01, min(0.97, frac))
        a, b = frac, min(frac + 0.02, 0.99)
        out.append(
            f"""
    <circle cx="{sx}" cy="{y}" r="7" fill="{NAVY_0}" stroke="{MUTED}" stroke-width="2">
      <animate attributeName="stroke" dur="{dur}s" repeatCount="indefinite" values="{MUTED};{MUTED};{ORANGE};{ORANGE};{MUTED}" keyTimes="0;{a:.3f};{b:.3f};0.95;1"/>
    </circle>
    <circle cx="{sx}" cy="{y}" r="3" fill="{MUTED}">
      <animate attributeName="fill" dur="{dur}s" repeatCount="indefinite" values="{MUTED};{MUTED};{ORANGE};{ORANGE};{MUTED}" keyTimes="0;{a:.3f};{b:.3f};0.95;1"/>
    </circle>
    <text x="{sx}" y="{y + 32}" text-anchor="middle" class="jb" font-size="15" fill="{MUTED}" letter-spacing="1">{label}</text>"""
        )
    out.append(
        f"""
    <g>
      <animateTransform attributeName="transform" type="translate" dur="{dur}s" repeatCount="indefinite"
        values="{truck_start} {y + 2};{truck_end} {y + 2};{truck_end} {y + 2}" keyTimes="0;{travel};1"/>
      <animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" values="0;1;1;0;0" keyTimes="0;0.04;{travel - 0.05};{travel};1"/>
      {truck()}
    </g>"""
    )
    return "".join(out)


def cat_in_box(ox: float, oy: float) -> str:
    """Rumi sitting in an open shipping box. (ox, oy) = top-left of the box front."""
    bw, bh = 250, 132
    cx = bw / 2
    return f"""
  <g transform="translate({ox} {oy})">
    <!-- soft shadow -->
    <ellipse cx="{cx}" cy="{bh + 6}" rx="150" ry="10" fill="#000" opacity=".35"/>
    <!-- back flap + inside of box -->
    <path d="M18 -16 H{bw - 18} L{bw - 8} -62 H8 Z" fill="{KRAFT_DK}"/>
    <path d="M0 0 H{bw} L{bw - 18} -16 H18 Z" fill="#6B4222"/>
    <!-- body peeking above the rim -->
    <ellipse cx="{cx}" cy="-2" rx="62" ry="22" fill="{FUR}"/>
    <!-- tail, swishing out of the right side -->
    <path d="M{bw - 10} 64 C{bw + 38} 66 {bw + 58} 30 {bw + 48} -2 C{bw + 43} -16 {bw + 30} -16 {bw + 30} -4"
          fill="none" stroke="{SEAL}" stroke-width="15" stroke-linecap="round">
      <animateTransform attributeName="transform" type="rotate" dur="2.6s" repeatCount="indefinite"
        values="-7 {bw} 64;9 {bw} 64;-7 {bw} 64" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
    </path>
    {cat_head(cx, -66, "h")}
    <!-- box front -->
    <rect x="0" y="0" width="{bw}" height="{bh}" rx="4" fill="url(#kraft)"/>
    <rect x="0" y="0" width="{bw}" height="8" fill="#000" opacity=".12"/>
    <!-- front flaps -->
    <path d="M0 0 L18 -16 L-34 -50 L-56 -28 Z" fill="{KRAFT_LT}"/>
    <path d="M{bw} 0 L{bw - 18} -16 L{bw + 34} -50 L{bw + 56} -28 Z" fill="{KRAFT_LT}"/>
    <!-- paws over the rim -->
    <g fill="{SEAL}">
      <ellipse cx="{cx - 34}" cy="2" rx="18" ry="11"/>
      <ellipse cx="{cx + 34}" cy="2" rx="18" ry="11"/>
    </g>
    <g stroke="{SEAL_DK}" stroke-width="1.6" stroke-linecap="round">
      <path d="M{cx - 40} 6 v5 M{cx - 33} 7 v5 M{cx - 26} 6 v5"/>
      <path d="M{cx + 26} 6 v5 M{cx + 33} 7 v5 M{cx + 40} 6 v5"/>
    </g>
    <!-- 'this side up' arrows -->
    <g stroke="{SEAL_DK}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity=".55">
      <path d="M22 70 V44 M14 52 L22 44 L30 52"/>
      <path d="M42 70 V44 M34 52 L42 44 L50 52"/>
    </g>
    <!-- FRAGILE stamp -->
    <g transform="translate(20 84) rotate(-6)">
      <rect width="96" height="30" rx="4" fill="none" stroke="#C2410C" stroke-width="2.5"/>
      <text x="48" y="21" text-anchor="middle" class="sg" font-weight="700" font-size="17" fill="#C2410C" letter-spacing="2">FRAGILE</text>
    </g>
    <!-- shipping label -->
    <g transform="translate(136 30)">
      <rect width="98" height="84" rx="5" fill="#FFFBF4"/>
      <rect width="98" height="18" rx="5" fill="{NAVY_1}"/>
      <rect y="12" width="98" height="6" fill="{NAVY_1}"/>
      <text x="8" y="13" class="jb" font-weight="700" font-size="10" fill="{PEACH}">SHIP TO</text>
      <text x="8" y="36" class="sg" font-weight="700" font-size="17" fill="{NAVY_0}">RUMI</text>
      <text x="8" y="50" class="jb" font-size="8.5" fill="#56607F">contents: 1 cat</text>
      <g fill="{NAVY_0}">{''.join(f'<rect x="{8 + i * 3.4:.1f}" y="58" width="{1.2 if i % 3 else 2.2}" height="18"/>' for i in range(24))}</g>
    </g>
  </g>"""


def header_svg() -> str:
    display_text = "Nadeem Ashraf" + "FRAGILE" + "RUMI"
    mono_text = "".join(PHRASES) + "~/nadeem$ whoami>" + "ideabuildshiprepeat" + "NA" + "SHIP TOcontents: 1 cat" + "remote · India"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
  <title id="t">Nadeem Ashraf</title>
  <desc id="d">Full-stack software engineer in freight-tech. Works in TypeScript, React, Node.js and Python, builds open-source tools, and lives with a Siamese cat named Rumi, shown sitting in a shipping box.</desc>
  <style>{fonts_css(display_text, mono_text)}{BASE_CSS}</style>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{NAVY_0}"/><stop offset="1" stop-color="{NAVY_1}"/>
    </linearGradient>
    <radialGradient id="glowR" cx="80%" cy="62%" r="40%">
      <stop offset="0" stop-color="{ORANGE}" stop-opacity=".28"/><stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowL" cx="8%" cy="0%" r="45%">
      <stop offset="0" stop-color="{SKY}" stop-opacity=".18"/><stop offset="1" stop-color="{SKY}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{CREAM}"/><stop offset=".55" stop-color="{CREAM}"/><stop offset="1" stop-color="{PEACH}"/>
    </linearGradient>
    <linearGradient id="kraft" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{KRAFT}"/><stop offset="1" stop-color="#B07640"/>
    </linearGradient>
    <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.2" fill="#fff" opacity=".07"/>
    </pattern>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>
    {cat_defs("h")}
  </defs>

  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#dots)"/>
    <rect width="{W}" height="{H}" fill="url(#glowR)"/>
    <rect width="{W}" height="{H}" fill="url(#glowL)"/>

    <!-- prompt -->
    <text x="64" y="70" class="jb" font-size="19"><tspan fill="{SKY}">~/nadeem</tspan><tspan fill="{MUTED}"> $ </tspan><tspan fill="{CREAM}">whoami</tspan></text>

    <!-- name -->
    <text x="60" y="150" class="sg" font-weight="700" font-size="76" fill="url(#name)" letter-spacing="-1.5">Nadeem Ashraf</text>

    <!-- typing roles -->
    <text x="64" y="{TYPE_Y}" class="jb" font-size="{MONO_SIZE}" font-weight="700" fill="{ORANGE}">&gt;</text>
    {typing_block()}

    <!-- idea -> build -> ship -> repeat -->
    {route_block()}

    <!-- Rumi in a box -->
    {cat_in_box(880, 196)}
    {sparkle(850, 70, 0.9, 0)}
    {sparkle(1150, 96, 0.7, 0.9, SKY)}
    {sparkle(1120, 40, 0.5, 1.7)}
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="28" fill="none" stroke="#fff" stroke-opacity=".08"/>
</svg>
"""


# ---------------------------------------------------------------- Rumi badge
def badge_svg() -> str:
    bw, bh = 300, 470
    display_text = "RUMIChief Morale OfficerSTAFF"
    mono_text = "HOUSE OF NADEEM · ID 0002BREEDAGEPRONOUNSACCESSSiamese2 yearshe/himall keyboards"
    rows = [("BREED", "Siamese"), ("AGE", "2 years"), ("PRONOUNS", "he/him"), ("ACCESS", "all keyboards")]
    rows_svg = "".join(
        f'<text x="34" y="{330 + i * 21}" class="jb" font-size="11" fill="#8A90A8" letter-spacing="1">{k}</text>'
        f'<text x="{bw - 34}" y="{330 + i * 21}" text-anchor="end" class="jb" font-size="12" font-weight="700" fill="{NAVY_0}">{v}</text>'
        for i, (k, v) in enumerate(rows)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-24 0 {bw + 48} {bh + 44}" width="{bw + 48}" height="{bh + 44}" role="img" aria-labelledby="t d">
  <title id="t">Rumi's staff ID</title>
  <desc id="d">A staff ID badge for Rumi, a two-year-old male Siamese cat. Title: Chief Morale Officer. Access: all keyboards.</desc>
  <style>{fonts_css(display_text, mono_text)}{BASE_CSS}</style>
  <defs>
    {cat_defs("b")}
    <linearGradient id="photo" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#22305E"/><stop offset="1" stop-color="{NAVY_1}"/>
    </linearGradient>
    <clipPath id="ph"><rect x="34" y="96" width="{bw - 68}" height="170" rx="14"/></clipPath>
  </defs>
  <g>
    <animateTransform attributeName="transform" type="rotate" dur="4s" repeatCount="indefinite"
      values="-2.2 {bw / 2} 0;2.2 {bw / 2} 0;-2.2 {bw / 2} 0" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
    <!-- lanyard + clip -->
    <path d="M{bw / 2 - 16} 0 V34 M{bw / 2 + 16} 0 V34" stroke="{ORANGE}" stroke-width="10"/>
    <rect x="{bw / 2 - 26}" y="30" width="52" height="22" rx="6" fill="#C9CEDD" stroke="#8D93A8" stroke-width="2"/>
    <rect x="{bw / 2 - 12}" y="38" width="24" height="6" rx="3" fill="#8D93A8"/>
    <!-- card -->
    <g transform="translate(0 40)">
      <rect x="10" y="0" width="{bw - 20}" height="{bh - 10}" rx="20" fill="#FFFBF4" stroke="#E9DCC8" stroke-width="2"/>
      <path d="M10 20 a20 20 0 0 1 20 -20 H{bw - 30} a20 20 0 0 1 20 20 V76 H10 Z" fill="{NAVY_0}"/>
      <text x="{bw / 2}" y="34" text-anchor="middle" class="jb" font-size="10.5" fill="{MUTED}" letter-spacing="2">HOUSE OF NADEEM · ID 0002</text>
      <text x="{bw / 2}" y="60" text-anchor="middle" class="sg" font-weight="700" font-size="20" fill="{PEACH}" letter-spacing="6">STAFF</text>
      <rect x="34" y="96" width="{bw - 68}" height="170" rx="14" fill="url(#photo)"/>
      <g clip-path="url(#ph)">
        <ellipse cx="{bw / 2}" cy="270" rx="78" ry="40" fill="{FUR}"/>
        {cat_head(bw / 2, 196, "b", "1.3s")}
      </g>
      <text x="{bw / 2}" y="304" text-anchor="middle" class="sg" font-weight="700" font-size="34" fill="{NAVY_0}" letter-spacing="3">RUMI</text>
      <text x="{bw / 2}" y="326" text-anchor="middle" class="sg" font-weight="500" font-size="14" fill="{ORANGE}">Chief Morale Officer</text>
      <g transform="translate(0 16)">{rows_svg}</g>
      <g fill="{NAVY_0}" transform="translate(54 {bh - 38})">{''.join(f'<rect x="{i * 4.8:.1f}" y="0" width="{1.4 if i % 3 else 2.8}" height="22"/>' for i in range(40))}</g>
    </g>
  </g>
</svg>
"""


# ---------------------------------------------------------------- footer
def footer_svg() -> str:
    fw, fh = 1200, 136
    display_text = "Thanks for stopping by!"
    mono_text = "more shipments departing soon · Rumi approved NA"
    paws = "".join(
        f"""<g transform="translate({x} {112 + (7 if i % 2 else 0)}) rotate(90) scale(1.25)" fill="{MUTED}" opacity="0">
          <animate attributeName="opacity" values="0;.5;0" dur="6s" begin="{i * 0.35:.2f}s" repeatCount="indefinite"/>
          <ellipse cx="0" cy="3" rx="5" ry="4"/><circle cx="-5" cy="-3" r="2"/><circle cx="0" cy="-5" r="2"/><circle cx="5" cy="-3" r="2"/></g>"""
        for i, x in enumerate(range(80, 1140, 70))
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fw} {fh}" width="{fw}" height="{fh}" role="img" aria-labelledby="t">
  <title id="t">Thanks for stopping by! More shipments departing soon.</title>
  <style>{fonts_css(display_text, mono_text)}{BASE_CSS}</style>
  <defs>
    <linearGradient id="fbg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{NAVY_1}"/><stop offset="1" stop-color="{NAVY_0}"/>
    </linearGradient>
    <clipPath id="fc"><rect width="{fw}" height="{fh}" rx="22"/></clipPath>
  </defs>
  <g clip-path="url(#fc)">
    <rect width="{fw}" height="{fh}" fill="url(#fbg)"/>
    {paws}
    <text x="{fw / 2}" y="52" text-anchor="middle" class="sg" font-weight="700" font-size="34" fill="{CREAM}">Thanks for stopping by!</text>
    <text x="{fw / 2}" y="82" text-anchor="middle" class="jb" font-size="17" fill="{MUTED}">more shipments departing soon · Rumi approved</text>
    <g>
      <animateTransform attributeName="transform" type="translate" dur="11s" repeatCount="indefinite" values="-90 124;{fw + 20} 124"/>
      {truck()}
    </g>
  </g>
  <rect x=".5" y=".5" width="{fw - 1}" height="{fh - 1}" rx="22" fill="none" stroke="#fff" stroke-opacity=".08"/>
</svg>
"""


if __name__ == "__main__":
    for name, fn in [("header.svg", header_svg), ("rumi-badge.svg", badge_svg), ("footer.svg", footer_svg)]:
        svg = fn()
        (OUT / name).write_text(svg)
        print(f"{name}: {len(svg.encode()) / 1024:.1f} KB")

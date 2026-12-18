import base64
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image
from reportlab.graphics.barcode import qr

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR.parent.parent
ASSETS_BOARD = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets"
ASSETS_KIT = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets"

WA_URL = (
    "https://wa.me/918511741151?text="
    "Hi%20Hugs%20and%20Giggles%2C%20I%20would%20like%20to%20enquire%20about%20Admissions."
)

NAVY = "#0D2B6B"
ORANGE = "#F97316"
YELLOW = "#FACC15"
GREEN = "#16A34A"
SKY = "#0EA5E9"
PURPLE = "#8B5CF6"
PINK = "#EC4899"
CREAM = "#FEFCE8"
SLATE = "#334155"

FONT = "Inter, Segoe UI, Arial, sans-serif"


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def build_qr_rects(url: str, x: float, y: float, size: float, color: str = NAVY) -> str:
    widget = qr.QrCodeWidget(url)
    widget.draw()
    modules = widget.qr.modules
    n = len(modules)
    cell = size / n
    rects = []
    for r, row in enumerate(modules):
        for c, val in enumerate(row):
            if val:
                rects.append(
                    f'<rect x="{x + c * cell:.2f}" y="{y + r * cell:.2f}" '
                    f'width="{cell + 0.38:.2f}" height="{cell + 0.38:.2f}" fill="{color}"/>'
                )
    return "\n".join(rects)


def icon(kind: str, accent: str) -> str:
    """Flat vector icon centred on (0, 0), about 56 x 56 units."""
    if kind == "blocks":
        return f"""
          <rect x="-24" y="-4" width="22" height="22" rx="4" fill="{ORANGE}"/>
          <rect x="-2" y="-20" width="22" height="22" rx="4" fill="{SKY}"/>
          <rect x="-2" y="2" width="22" height="18" rx="4" fill="{GREEN}"/>
          <circle cx="9" cy="-9" r="3.4" fill="#FFFFFF" opacity="0.85"/>
          <rect x="-18" y="2" width="10" height="10" rx="2" fill="#FFFFFF" opacity="0.55"/>
        """
    if kind == "chat":
        return f"""
          <path d="M-26,-20 h44 a7,7 0 0 1 7,7 v20 a7,7 0 0 1 -7,7 h-24 l-12,10 v-10 h-8 a7,7 0 0 1 -7,-7 v-20 a7,7 0 0 1 7,-7 z" fill="{accent}"/>
          <circle cx="-14" cy="-4" r="3.6" fill="#FFFFFF"/>
          <circle cx="0" cy="-4" r="3.6" fill="#FFFFFF"/>
          <circle cx="14" cy="-4" r="3.6" fill="#FFFFFF"/>
        """
    if kind == "heart":
        return f"""
          <path d="M0,22 C-30,2 -30,-22 -12,-22 C-3,-22 0,-14 0,-10 C0,-14 3,-22 12,-22 C30,-22 30,2 0,22 Z" fill="{accent}"/>
          <path d="M-13,-8 C-13,-13 -10,-15 -7,-15" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity="0.75"/>
        """
    if kind == "star":
        pts = []
        import math
        for i in range(10):
            ang = math.radians(-90 + i * 36)
            rad = 25 if i % 2 == 0 else 11
            pts.append(f"{math.cos(ang) * rad:.1f},{math.sin(ang) * rad:.1f}")
        return f"""
          <polygon points="{' '.join(pts)}" fill="{YELLOW}" stroke="{accent}" stroke-width="3" stroke-linejoin="round"/>
          <circle cx="-7" cy="-6" r="2.6" fill="{accent}" opacity="0.7"/>
        """
    if kind == "book":
        return f"""
          <path d="M-28,-6 C-18,-12 -6,-12 0,-6 C6,-12 18,-12 28,-6 L28,18 C18,12 6,12 0,18 C-6,12 -18,12 -28,18 Z" fill="#FFFFFF" stroke="{accent}" stroke-width="4" stroke-linejoin="round"/>
          <line x1="0" y1="-6" x2="0" y2="18" stroke="{accent}" stroke-width="4" stroke-linecap="round"/>
          <line x1="-20" y1="1" x2="-8" y2="-1" stroke="{accent}" stroke-width="3" stroke-linecap="round" opacity="0.65"/>
          <line x1="8" y1="-1" x2="20" y2="1" stroke="{accent}" stroke-width="3" stroke-linecap="round" opacity="0.65"/>
          <line x1="-20" y1="9" x2="-8" y2="7" stroke="{accent}" stroke-width="3" stroke-linecap="round" opacity="0.65"/>
          <line x1="8" y1="7" x2="20" y2="9" stroke="{accent}" stroke-width="3" stroke-linecap="round" opacity="0.65"/>
        """
    if kind == "pencil":
        return f"""
          <g transform="rotate(45)">
            <rect x="-11" y="-24" width="22" height="38" rx="4" fill="{YELLOW}" stroke="{accent}" stroke-width="3"/>
            <rect x="-11" y="-24" width="22" height="10" rx="4" fill="{accent}"/>
            <polygon points="-11,14 11,14 0,28" fill="#FDE68A" stroke="{accent}" stroke-width="3" stroke-linejoin="round"/>
            <polygon points="-3.5,23 3.5,23 0,28" fill="{accent}"/>
          </g>
        """
    if kind == "shield":
        return f"""
          <path d="M0,-26 L24,-16 L24,2 C24,16 12,24 0,28 C-12,24 -24,16 -24,2 L-24,-16 Z" fill="{accent}"/>
          <path d="M-11,0 L-3,8 L12,-8" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
        """
    if kind == "palette":
        return f"""
          <path d="M-2,-24 C-18,-24 -28,-12 -28,1 C-28,15 -16,25 -2,25 C5,25 8,21 8,17 C8,13 5,11 5,8 C5,4 9,3 14,3 L20,3 C25,3 28,-1 28,-7 C28,-18 14,-24 -2,-24 Z" fill="{accent}"/>
          <circle cx="-13" cy="-7" r="4" fill="#FACC15"/>
          <circle cx="-5" cy="-16" r="4" fill="#FFFFFF"/>
          <circle cx="8" cy="-13" r="4" fill="#FDE68A"/>
          <circle cx="-15" cy="7" r="4" fill="#FFFFFF"/>
          <circle cx="4" cy="11" r="5" fill="{CREAM}"/>
        """
    if kind == "people":
        return f"""
          <circle cx="-14" cy="-10" r="10" fill="{accent}"/>
          <path d="M-34,22 C-34,4 -22,2 -14,2 C-6,2 6,4 6,22 Z" fill="{accent}"/>
          <circle cx="15" cy="-10" r="10" fill="{ORANGE}"/>
          <path d="M-4,22 C-4,4 6,2 15,2 C24,2 34,4 34,22 Z" fill="{ORANGE}"/>
          <path d="M-4,22 C-4,4 6,2 15,2 C24,2 34,4 34,22 Z" fill="#FFFFFF" opacity="0.16"/>
        """
    raise ValueError(kind)


POSTERS = [
    {
        "file": "Poster_1_Play_Is_How_Children_Learn",
        "headline": [
            [("Play Is How", NAVY)],
            [("Children ", NAVY), ("Learn", ORANGE)],
        ],
        "sub": "Young children learn best by doing, touching, talking and trying.",
        "cards": [
            ("blocks", "Play Builds Thinking", "Blocks, puzzles and pretend play grow focus and problem solving.", ORANGE, "#FFEDD5"),
            ("chat", "Play Builds Words", "Songs, stories and simple chats grow language every day.", SKY, "#E0F2FE"),
            ("heart", "Play Builds Friends", "Sharing, waiting and taking turns teach kindness and care.", PINK, "#FCE7F3"),
            ("star", "Play Builds Confidence", "Every small win tells your child: I can do it!", GREEN, "#DCFCE7"),
        ],
        "tip": "Let your child play. Play is real learning.",
        "tip_accent": ORANGE,
        "tip_soft": "#FFEDD5",
    },
    {
        "file": "Poster_2_Every_Child_Grows_At_Own_Pace",
        "headline": [
            [("Every Child Grows", NAVY)],
            [("at Their ", NAVY), ("Own Pace", GREEN)],
        ],
        "sub": "No two children are the same. See your child's growth with love, not comparison.",
        "cards": [
            ("chat", "Talk About the Day", "Ask: What made you smile today? Listen to the whole story.", SKY, "#E0F2FE"),
            ("book", "Read Together", "One story a day grows words, focus and imagination.", ORANGE, "#FFEDD5"),
            ("star", "Praise the Effort", "Say: You tried so hard! More than just Good job.", GREEN, "#DCFCE7"),
            ("pencil", "Let Them Try", "Dressing, eating and tidying build independence and pride.", PURPLE, "#EDE9FE"),
        ],
        "tip": "Compare your child only with yesterday's self.",
        "tip_accent": GREEN,
        "tip_soft": "#DCFCE7",
    },
    {
        "file": "Poster_3_Our_Promise_To_Your_Child",
        "headline": [
            [("Our ", NAVY), ("Promise", ORANGE), (" to", NAVY)],
            [("Your Child", NAVY)],
        ],
        "sub": "Every day at Hugs and Giggles is safe, warm and full of fun.",
        "cards": [
            ("shield", "Safe & Clean Space", "A secure, sanitised space made for little ones.", SKY, "#E0F2FE"),
            ("heart", "Teachers Who Care", "Trained, warm teachers who listen to every child.", PINK, "#FCE7F3"),
            ("palette", "Learning Through Fun", "Stories, art, music, play and hands-on activities.", ORANGE, "#FFEDD5"),
            ("people", "Partners With You", "We share your child's day and answer your questions.", GREEN, "#DCFCE7"),
        ],
        "tip": "Questions? Talk to us. We are here to help.",
        "tip_accent": ORANGE,
        "tip_soft": "#FFEDD5",
    },
]


def build_background() -> str:
    return f"""
  <rect width="1200" height="1200" fill="{CREAM}"/>
  <!-- Soft pastel corner shapes -->
  <circle cx="40" cy="40" r="210" fill="#FEF3C7" opacity="0.85"/>
  <circle cx="1160" cy="40" r="190" fill="#E0F2FE" opacity="0.9"/>
  <circle cx="1160" cy="1160" r="230" fill="#DCFCE7" opacity="0.55"/>
  <circle cx="30" cy="1180" r="190" fill="#FFEDD5" opacity="0.6"/>
  <!-- Playful floating dots and rings -->
  <circle cx="118" cy="214" r="16" fill="{YELLOW}" opacity="0.85"/>
  <circle cx="1090" cy="236" r="12" fill="#86EFAC"/>
  <circle cx="1088" cy="196" r="7" fill="{YELLOW}"/>
  <circle cx="150" cy="930" r="10" fill="#FDA4AF" opacity="0.8"/>
  <circle cx="1062" cy="962" r="14" fill="#93C5FD" opacity="0.8"/>
  <circle cx="70" cy="700" r="8" fill="{YELLOW}"/>
  <circle cx="1136" cy="640" r="9" fill="#86EFAC"/>
  <path d="M 60,1036 Q 160,1016 260,1036 T 460,1036" fill="none" stroke="#FDBA74" stroke-width="4" stroke-linecap="round" stroke-dasharray="2 12" opacity="0.9"/>
  <path d="M 740,1036 Q 840,1016 940,1036 T 1140,1036" fill="none" stroke="#FDBA74" stroke-width="4" stroke-linecap="round" stroke-dasharray="2 12" opacity="0.9"/>
"""


def build_header(cfg: dict) -> str:
    logo_uri = b64_uri(ASSETS_BOARD / "logo_top_noR.png")
    parts = [
        f'<image href="{logo_uri}" x="396" y="22" width="408" height="86" preserveAspectRatio="xMidYMid meet"/>',
        f"""<g transform="translate(600, 134)">
          <line x1="-235" y1="-6" x2="-150" y2="-6" stroke="{ORANGE}" stroke-width="3" stroke-linecap="round" opacity="0.7"/>
          <line x1="150" y1="-6" x2="235" y2="-6" stroke="{ORANGE}" stroke-width="3" stroke-linecap="round" opacity="0.7"/>
          <text x="0" y="0" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="17" fill="{NAVY}" letter-spacing="0.7">Play <tspan fill="{ORANGE}">•</tspan> Learn <tspan fill="{ORANGE}">•</tspan> Explore <tspan fill="{ORANGE}">•</tspan> Grow</text>
        </g>""",
    ]
    line_y = [214, 280]
    for i, segs in enumerate(cfg["headline"]):
        tspans = "".join(
            f'<tspan fill="{color}">{text}</tspan>' for text, color in segs
        )
        parts.append(
            f'<text x="600" y="{line_y[i]}" text-anchor="middle" font-family="{FONT}" '
            f'font-weight="900" font-size="62" letter-spacing="-1.4">{tspans}</text>'
        )
    parts.append(
        f'<text x="600" y="322" text-anchor="middle" font-family="{FONT}" '
        f'font-weight="600" font-size="22" fill="{SLATE}">{cfg["sub"]}</text>'
    )
    return "\n".join(parts)


def build_cards(cfg: dict) -> str:
    out = []
    x, w, h = 62, 1076, 112
    y0, gap = 352, 14
    for i, (kind, title, desc, accent, soft) in enumerate(cfg["cards"]):
        y = y0 + i * (h + gap)
        cy = y + h / 2
        out.append(f"""
        <g filter="url(#cardShadow)">
          <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="#FFFFFF" stroke="{accent}" stroke-width="3"/>
          <rect x="{x}" y="{y}" width="12" height="{h}" rx="6" fill="{accent}"/>
          <rect x="{x + 6}" y="{y}" width="8" height="{h}" fill="{accent}"/>
          <circle cx="{x + 76}" cy="{cy}" r="42" fill="{soft}"/>
          <g transform="translate({x + 76}, {cy}) scale(1.02)">{icon(kind, accent)}</g>
          <text x="{x + 142}" y="{y + 46}" font-family="{FONT}" font-weight="800" font-size="27" fill="{NAVY}" letter-spacing="-0.4">{title}</text>
          <text x="{x + 142}" y="{y + 81}" font-family="{FONT}" font-weight="600" font-size="19.5" fill="{SLATE}">{desc}</text>
        </g>""")
    return "\n".join(out)


def build_mascots_and_tip(cfg: dict) -> str:
    boy_uri = b64_uri(ASSETS_KIT / "orig_boy_clean.png")
    girl_uri = b64_uri(ASSETS_KIT / "orig_girl_clean.png")
    accent = cfg["tip_accent"]
    soft = cfg["tip_soft"]
    tip_fs = 24 if len(cfg["tip"]) <= 50 else 20.5
    return f"""
  <!-- Small official Boy & Girl mascots -->
  <ellipse cx="116" cy="1012" rx="74" ry="11" fill="{NAVY}" opacity="0.12"/>
  <ellipse cx="1086" cy="1012" rx="74" ry="11" fill="{NAVY}" opacity="0.12"/>
  <image href="{boy_uri}" x="40" y="856" width="150" height="158" preserveAspectRatio="xMidYMax meet"/>
  <image href="{girl_uri}" x="1014" y="856" width="156" height="158" preserveAspectRatio="xMidYMax meet"/>

  <!-- Parent tip bubble between mascots -->
  <g filter="url(#cardShadow)">
    <rect x="222" y="898" width="756" height="80" rx="40" fill="#FFFFFF" stroke="{accent}" stroke-width="4" stroke-dasharray="10 7"/>
    <circle cx="268" cy="938" r="24" fill="{soft}"/>
    <g transform="translate(268, 939) scale(1.05)">
      <path d="M0,11 C-15,-1 -15,-12 -8,-12 C-3,-12 0,-9 0,-6 C0,-9 3,-12 8,-12 C15,-12 15,-1 0,11 Z" fill="{accent}"/>
    </g>
    <text x="614" y="947" text-anchor="middle" font-family="{FONT}" font-weight="800" font-size="{tip_fs}" fill="{NAVY}">{cfg["tip"]}</text>
  </g>
"""


def build_footer() -> str:
    qr_rects = build_qr_rects(WA_URL, 1042, 1080, 98, NAVY)
    return f"""
  <!-- Navy contact footer -->
  <path d="M 0,1052 Q 600,1038 1200,1052 L 1200,1200 L 0,1200 Z" fill="{NAVY}"/>
  <path d="M 0,1044 Q 600,1030 1200,1044" fill="none" stroke="{YELLOW}" stroke-width="5"/>

  <!-- Phone -->
  <circle cx="94" cy="1120" r="26" fill="{ORANGE}"/>
  <path d="M 84,1109 C 81,1112 81,1118 85,1125 C 90,1132 97,1136 104,1135 C 107,1134 110,1131 111,1129 L 103,1124 C 102,1126 100,1127 98,1127 C 94,1126 89,1121 88,1117 C 88,1115 90,1113 92,1112 L 86,1107 C 85,1107 84,1108 84,1109 Z" fill="#FFFFFF"/>
  <text x="134" y="1112" font-family="{FONT}" font-weight="700" font-size="14" fill="#BAE6FD" letter-spacing="0.8">CALL OR WHATSAPP</text>
  <text x="134" y="1150" font-family="{FONT}" font-weight="900" font-size="34" fill="{YELLOW}" letter-spacing="0.2">+91 85117 41151</text>

  <!-- Address -->
  <text x="510" y="1102" font-family="{FONT}" font-weight="800" font-size="19" fill="#FFFFFF">Hall 2, 2nd Floor, Parthvi Prime,</text>
  <text x="510" y="1129" font-family="{FONT}" font-weight="600" font-size="17" fill="#BAE6FD">Opp. Kasindra Gate, Kasindra,</text>
  <text x="510" y="1155" font-family="{FONT}" font-weight="600" font-size="17" fill="#BAE6FD">Ahmedabad – 382210</text>

  <!-- WhatsApp QR -->
  <text x="1016" y="1116" text-anchor="end" font-family="{FONT}" font-weight="700" font-size="15" fill="#BAE6FD">Scan to chat</text>
  <text x="1016" y="1138" text-anchor="end" font-family="{FONT}" font-weight="800" font-size="15.5" fill="{YELLOW}">on WhatsApp</text>
  <rect x="1030" y="1068" width="126" height="122" rx="14" fill="#FFFFFF"/>
  {qr_rects}
"""


def build_svg(cfg: dict) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1200" width="1200" height="1200">
  <defs>
    <filter id="cardShadow" x="-10%" y="-20%" width="120%" height="150%">
      <feDropShadow dx="0" dy="5" stdDeviation="6" flood-color="#0D2B6B" flood-opacity="0.10"/>
    </filter>
  </defs>
  {build_background()}
  {build_header(cfg)}
  {build_cards(cfg)}
  {build_mascots_and_tip(cfg)}
  {build_footer()}
</svg>
"""


def build_html(svg_text: str, width_css: str, height_css: str, is_pdf: bool = False) -> str:
    page_css = "@page { size: 3.6in 3.6in; margin: 0; }" if is_pdf else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles Waiting Area Poster 3x3 ft</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<style>
  {page_css}
  * {{ margin: 0; padding: 0; box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  html, body {{ width: {width_css}; height: {height_css}; overflow: hidden; background: #ffffff; }}
  svg {{ display: block; width: {width_css}; height: {height_css}; }}
</style>
</head>
<body>
{svg_text}
</body>
</html>
"""


def find_browser() -> str:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise FileNotFoundError("Chrome or Edge not found for headless rendering.")


def run_chrome(browser: str, extra_args: list, out_file: Path, timeout_s: int = 90) -> None:
    """Run headless Chrome with a fresh temp profile and a timeout, retry once if it hangs."""
    for attempt in range(2):
        profile = tempfile.mkdtemp(prefix="hg_poster_chrome_")
        try:
            if out_file.exists():
                out_file.unlink()
            subprocess.run(
                [
                    browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                    f"--user-data-dir={profile}",
                ] + extra_args,
                check=True, timeout=timeout_s,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            if out_file.exists():
                return
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError):
            pass
        finally:
            shutil.rmtree(profile, ignore_errors=True)
    raise RuntimeError(f"Chrome render failed for {out_file.name}")


def main():
    browser = find_browser()
    only = [int(a) - 1 for a in sys.argv[1:]] if len(sys.argv) > 1 else None
    for idx, cfg in enumerate(POSTERS):
        if only is not None and idx not in only:
            continue
        name = cfg["file"]
        svg_text = build_svg(cfg)
        svg_out = BASE_DIR / f"{name}.svg"
        svg_out.write_text(svg_text, encoding="utf-8")

        tmp_preview = BASE_DIR / f"_tmp_{name}_preview.html"
        tmp_pdf = BASE_DIR / f"_tmp_{name}_pdf.html"
        tmp_full = BASE_DIR / f"_tmp_{name}_full.html"
        tmp_full_png = BASE_DIR / f"_tmp_{name}_full.png"

        tmp_preview.write_text(build_html(svg_text, "1200px", "1200px"), encoding="utf-8")
        tmp_pdf.write_text(build_html(svg_text, "3.6in", "3.6in", True), encoding="utf-8")
        tmp_full.write_text(build_html(svg_text, "1800px", "1800px"), encoding="utf-8")

        preview_png = BASE_DIR / f"{name}_PREVIEW.png"
        pdf_out = BASE_DIR / f"{name}_PRINT_1to10.pdf"
        jpg_out = BASE_DIR / f"{name}_PRINT_150DPI_FullSize.jpg"

        run_chrome(browser, [
            "--force-device-scale-factor=1", "--window-size=1200,1200",
            "--virtual-time-budget=6000", f"--screenshot={preview_png}", tmp_preview.as_uri(),
        ], preview_png)

        run_chrome(browser, [
            "--no-pdf-header-footer",
            "--virtual-time-budget=6000", f"--print-to-pdf={pdf_out}", tmp_pdf.as_uri(),
        ], pdf_out)

        run_chrome(browser, [
            "--force-device-scale-factor=3", "--window-size=1800,1800",
            "--virtual-time-budget=12000", f"--screenshot={tmp_full_png}", tmp_full.as_uri(),
        ], tmp_full_png, timeout_s=150)
        im = Image.open(tmp_full_png).convert("RGB")
        im.save(jpg_out, "JPEG", quality=92, dpi=(150, 150))

        for tmp in (tmp_preview, tmp_pdf, tmp_full, tmp_full_png):
            if tmp.exists():
                tmp.unlink()

        print("Saved:", name, "| PNG preview 1200px | PDF 1:10 | JPG", im.size)


if __name__ == "__main__":
    main()

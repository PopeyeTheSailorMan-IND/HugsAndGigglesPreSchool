import base64
import os
import subprocess
from pathlib import Path
from PIL import Image
from reportlab.graphics.barcode import qr

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"

SVG_OUT = BASE_DIR / "Hugs_and_Giggles_Banner_55x9ft.svg"
HTML_OUT = BASE_DIR / "banner_preview.html"
HTML_PRINT_OUT = BASE_DIR / "_tmp_print.html"
HTML_300_OUT = BASE_DIR / "_tmp_300dpi.html"
PDF_OUT = BASE_DIR / "Hugs_and_Giggles_Banner_55x9ft_PRINT_1to10.pdf"
PNG_TMP = BASE_DIR / "_tmp_render.png"
PNG_300_TMP = BASE_DIR / "_tmp_render_300.png"
JPG_OUT = BASE_DIR / "Hugs_and_Giggles_Banner_55x9ft_PREVIEW.jpg"
JPG_300_OUT = BASE_DIR / "Hugs_and_Giggles_Banner_55x9ft_PRINT_300DPI.jpg"


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")


def build_qr_svg(url: str, x: float, y: float, size: float) -> str:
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
                    f'width="{cell + 0.40:.2f}" height="{cell + 0.40:.2f}" fill="#000000"/>'
                )
    return "\n".join(rects)


def build_side_badges(badges: list, x: float) -> str:
    bw, bh = 556, 180
    ys = [34, 236, 438]
    out = []
    for b, by in zip(badges, ys):
        fs = b["fs"]
        lines = b["lines"]
        text_y0 = by + (82 if len(lines) == 2 else 98)
        text_svg = "".join(
            f'<text x="{x + 170}" y="{text_y0 + i * (fs + 9)}" text-anchor="start" '
            f'font-family="Inter, Segoe UI, Arial, sans-serif" '
            f'font-weight="800" font-size="{fs}" fill="#0D2B6B" letter-spacing="-0.3">{line}</text>'
            for i, line in enumerate(lines)
        )
        out.append(
            f"""
            <g filter="url(#softShadow)">
              <rect x="{x}" y="{by}" width="{bw}" height="{bh}" rx="90" fill="{b['fill']}" stroke="#FFFFFF" stroke-width="8"/>
              <rect x="{x + 5}" y="{by + 5}" width="{bw - 10}" height="{bh - 10}" rx="85" fill="none" stroke="{b['stroke']}" stroke-width="4" opacity="0.75"/>
              <circle cx="{x + 90}" cy="{by + 90}" r="64" fill="#FFFFFF" stroke="{b['stroke']}" stroke-width="3" opacity="0.9"/>
              <g transform="translate({x + 90}, {by + 92}) scale(1.08)">{b['icon']}</g>
              {text_svg}
            </g>
            """
        )
    return "\n".join(out)


def build_svg() -> str:
    boy_uri = b64_uri(ASSETS_DIR / "orig_boy.png")
    girl_uri = b64_uri(ASSETS_DIR / "orig_girl.png")
    tree_l_uri = b64_uri(ASSETS_DIR / "tree_left.png")
    tree_r_uri = b64_uri(ASSETS_DIR / "tree_right.png")
    logo_top_uri = b64_uri(ASSETS_DIR / "logo_top.png")

    wa_url = (
        "https://wa.me/918511741151?text="
        "Hi%20Hugs%20and%20Giggles%2C%20I%20would%20like%20to%20enquire%20about%20Admissions."
    )
    qr_rects = build_qr_svg(wa_url, x=5188, y=640, size=198)

    left_badges = [
        {
            "fill": "#FEFCE8",
            "stroke": "#FACC15",
            "fs": 38,
            "lines": ["Activity Based", "Learning"],
            "icon": """
              <ellipse cx="0" cy="30" rx="34" ry="11" fill="#92400E"/>
              <path d="M-2,28 Q-2,-2 0,-18" stroke="#15803D" stroke-width="7" stroke-linecap="round" fill="none"/>
              <path d="M0,4 C-26,-16 -46,-2 -34,16 C-22,26 -4,16 0,4 Z" fill="#22C55E" stroke="#15803D" stroke-width="2.5"/>
              <path d="M0,-6 C26,-26 48,-12 36,6 C24,18 4,8 0,-6 Z" fill="#4ADE80" stroke="#15803D" stroke-width="2.5"/>
            """,
        },
        {
            "fill": "#E0F2FE",
            "stroke": "#38BDF8",
            "fs": 36,
            "lines": ["Early Literacy &", "Numeracy"],
            "icon": """
              <g transform="translate(0,10)">
                <g transform="translate(-26,-8)">
                  <rect x="-22" y="-12" width="42" height="42" rx="7" fill="#3B82F6" stroke="#1D4ED8" stroke-width="2.5"/>
                  <text x="-1" y="18" text-anchor="middle" font-family="Fredoka, Arial, sans-serif" font-weight="700" font-size="28" fill="#FFFFFF">B</text>
                </g>
                <g transform="translate(24,-8)">
                  <rect x="-20" y="-12" width="42" height="42" rx="7" fill="#FACC15" stroke="#CA8A04" stroke-width="2.5"/>
                  <text x="1" y="18" text-anchor="middle" font-family="Fredoka, Arial, sans-serif" font-weight="700" font-size="28" fill="#0D2B6B">C</text>
                </g>
                <g transform="translate(0,-42)">
                  <rect x="-21" y="-14" width="42" height="42" rx="7" fill="#EF4444" stroke="#B91C1C" stroke-width="2.5"/>
                  <text x="0" y="16" text-anchor="middle" font-family="Fredoka, Arial, sans-serif" font-weight="700" font-size="28" fill="#FFFFFF">A</text>
                </g>
              </g>
            """,
        },
        {
            "fill": "#FDF2F8",
            "stroke": "#F472B6",
            "fs": 39,
            "lines": ["Creative", "Expression"],
            "icon": """
              <path d="M-38,2 C-42,-26 -14,-44 16,-38 C42,-32 48,-8 36,12 C26,28 8,16 6,28 C4,38 -12,42 -24,34 C-36,26 -36,14 -38,2 Z"
                    fill="#FDE68A" stroke="#D97706" stroke-width="3"/>
              <circle cx="-18" cy="-14" r="7.5" fill="#EF4444"/>
              <circle cx="4" cy="-22" r="7.5" fill="#3B82F6"/>
              <circle cx="24" cy="-10" r="7.5" fill="#22C55E"/>
              <circle cx="-16" cy="12" r="7.5" fill="#A855F7"/>
              <circle cx="14" cy="12" r="6" fill="#FDF2F8" stroke="#D97706" stroke-width="2"/>
              <g transform="rotate(32, 22, -4)">
                <rect x="20" y="-44" width="9" height="58" rx="4" fill="#92400E"/>
                <path d="M19,14 L30,14 L26,28 C25,32 22,32 21,28 Z" fill="#F97316"/>
              </g>
            """,
        },
    ]

    right_badges = [
        {
            "fill": "#ECFDF5",
            "stroke": "#34D399",
            "fs": 39,
            "lines": ["Physical", "Development"],
            "icon": """
              <circle cx="4" cy="-34" r="13" fill="#0EA5E9"/>
              <path d="M-2,-18 L12,-4 L32,-12 M12,-4 L-12,6 L-26,-4 M4,-16 L-4,8 L18,22 L12,40 M-4,8 L-24,26 L-34,20"
                    stroke="#0284C7" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
            """,
        },
        {
            "fill": "#FEF9C3",
            "stroke": "#F59E0B",
            "fs": 35,
            "lines": ["Individual", "Attention & Care"],
            "icon": """
              <path d="M0,-6 C-12,-28 -36,-22 -36,-2 C-36,16 -10,28 0,36 C10,28 36,16 36,-2 C36,-22 12,-28 0,-6 Z"
                    transform="translate(0,-14) scale(0.82)" fill="#EC4899" stroke="#BE185D" stroke-width="2.5"/>
              <path d="M-40,12 C-42,26 -24,38 -6,38 L-6,26 C-18,24 -26,16 -28,4 Z" fill="#F59E0B" stroke="#B45309" stroke-width="2.5"/>
              <path d="M40,12 C42,26 24,38 6,38 L6,26 C18,24 26,16 28,4 Z" fill="#F59E0B" stroke="#B45309" stroke-width="2.5"/>
            """,
        },
        {
            "fill": "#F5F3FF",
            "stroke": "#A78BFA",
            "fs": 35,
            "lines": ["School Readiness", "Programme"],
            "icon": """
              <polygon points="0,-38 46,-16 0,6 -46,-16" fill="#7C3AED" stroke="#5B21B6" stroke-width="2.5"/>
              <path d="M-26,-4 L-26,18 C-14,28 14,28 26,18 L26,-4 L0,9 Z" fill="#8B5CF6" stroke="#5B21B6" stroke-width="2.5"/>
              <path d="M36,-11 L36,18" stroke="#FACC15" stroke-width="4.5" stroke-linecap="round"/>
              <circle cx="36" cy="22" r="5.5" fill="#FACC15"/>
            """,
        },
    ]

    left_badges_svg = build_side_badges(left_badges, x=1165)
    right_badges_svg = build_side_badges(right_badges, x=3645)

    flowers = [
        (165, 682, 1.0), (295, 712, 0.85), (1140, 705, 0.85),
        (4230, 712, 0.9), (4410, 682, 0.85), (4890, 704, 1.0), (5040, 680, 0.8),
    ]
    flowers_svg = []
    for fx, fy, sc in flowers:
        flowers_svg.append(
            f"""
            <g transform="translate({fx},{fy}) scale({sc})">
              <circle cx="0" cy="-9" r="6" fill="#FFFFFF"/>
              <circle cx="9" cy="-2" r="6" fill="#FFFFFF"/>
              <circle cx="5" cy="8" r="6" fill="#FFFFFF"/>
              <circle cx="-5" cy="8" r="6" fill="#FFFFFF"/>
              <circle cx="-9" cy="-2" r="6" fill="#FFFFFF"/>
              <circle cx="0" cy="0" r="5" fill="#FACC15"/>
            </g>
            """
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 5500 900" width="66in" height="10.8in">
  <defs>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#BAE6FD"/>
      <stop offset="28%" stop-color="#E0F2FE"/>
      <stop offset="50%" stop-color="#FEFCE8"/>
      <stop offset="72%" stop-color="#E0F2FE"/>
      <stop offset="100%" stop-color="#BAE6FD"/>
    </linearGradient>
    <linearGradient id="skyVert" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#7DD3FC" stop-opacity="0.45"/>
      <stop offset="55%" stop-color="#FFFFFF" stop-opacity="0.15"/>
      <stop offset="100%" stop-color="#FEF9C3" stop-opacity="0.35"/>
    </linearGradient>
    <radialGradient id="sunGlow" cx="50%" cy="38%" r="42%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.96"/>
      <stop offset="35%" stop-color="#FEFCE8" stop-opacity="0.88"/>
      <stop offset="68%" stop-color="#E0F2FE" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#E0F2FE" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="hillBack" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#A3E635"/>
      <stop offset="100%" stop-color="#65A30D"/>
    </linearGradient>
    <linearGradient id="hillMid" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#4ADE80"/>
      <stop offset="100%" stop-color="#16A34A"/>
    </linearGradient>
    <linearGradient id="hillFront" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#22C55E"/>
      <stop offset="100%" stop-color="#15803D"/>
    </linearGradient>
    <filter id="softShadow" x="-15%" y="-15%" width="130%" height="135%">
      <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#0D2B6B" flood-opacity="0.16"/>
    </filter>
    <filter id="heroShadow" x="-10%" y="-10%" width="120%" height="130%">
      <feDropShadow dx="0" dy="10" stdDeviation="16" flood-color="#0D2B6B" flood-opacity="0.24"/>
    </filter>
  </defs>

  <!-- 1. SKY BACKGROUND -->
  <rect x="0" y="0" width="5500" height="820" fill="url(#skyGrad)"/>
  <rect x="0" y="0" width="5500" height="820" fill="url(#skyVert)"/>
  <ellipse cx="2680" cy="310" rx="1650" ry="430" fill="url(#sunGlow)"/>

  <!-- Soft sunlit beams radiating behind center logo -->
  <g opacity="0.22" fill="#FEF08A">
    <polygon points="2680,290 1550,0 1920,0"/>
    <polygon points="2680,290 2180,0 2480,0"/>
    <polygon points="2680,290 2880,0 3180,0"/>
    <polygon points="2680,290 3440,0 3810,0"/>
  </g>

  <!-- Soft Puffy Clouds -->
  <g fill="#FFFFFF" opacity="0.92">
    <path d="M1060,92 Q1062,64 1094,64 Q1112,42 1146,50 Q1176,36 1206,58 Q1234,60 1238,84 Q1254,92 1248,112 Q1240,122 1076,122 Q1054,116 1060,92 Z"/>
    <path d="M4660,104 Q4662,70 4700,70 Q4722,42 4764,52 Q4802,36 4840,64 Q4874,66 4878,96 Q4898,104 4892,130 Q4882,140 4680,140 Q4654,134 4660,104 Z"/>
    <path d="M4230,94 Q4232,68 4262,68 Q4280,46 4312,54 Q4342,40 4372,62 Q4398,64 4402,88 Q4418,95 4412,115 Q4404,124 4246,124 Q4224,118 4230,94 Z"/>
  </g>

  <!-- 2. ROLLING GREEN HILLS -->
  <path d="M0,585 Q520,515 1100,595 T2300,615 T3500,585 T4650,555 T5500,565 L5500,820 L0,820 Z" fill="url(#hillBack)"/>
  <path d="M0,620 Q650,575 1350,645 T2750,655 T4150,625 T5500,610 L5500,820 L0,820 Z" fill="url(#hillMid)"/>
  <path d="M0,675 Q850,638 1750,690 T3650,685 T5500,660 L5500,820 L0,820 Z" fill="url(#hillFront)"/>

  <!-- Foreground Side Bushes -->
  <g fill="#22C55E">
    <circle cx="50" cy="675" r="78"/><circle cx="145" cy="692" r="68"/><circle cx="240" cy="705" r="56"/>
    <circle cx="5450" cy="665" r="82"/><circle cx="5345" cy="685" r="70"/><circle cx="5240" cy="702" r="58"/>
  </g>
  <g fill="#4ADE80" opacity="0.65">
    <circle cx="42" cy="662" r="52"/><circle cx="138" cy="680" r="44"/>
    <circle cx="5455" cy="655" r="54"/><circle cx="5352" cy="674" r="46"/>
  </g>

  {''.join(flowers_svg)}

  <!-- 3. FRAMING TREES -->
  <image href="{tree_l_uri}" x="-28" y="-12" width="510" height="638" preserveAspectRatio="xMidYMid meet"/>
  <image href="{tree_r_uri}" x="5018" y="-12" width="510" height="638" preserveAspectRatio="xMidYMid meet"/>

  <!-- 4. MOTTO + DECORATIONS + ORIGINAL BOY & GIRL MASCOTS (LEFT) -->
  <!-- Paper Plane & Dotted Trail -->
  <path d="M390,330 C412,248 468,262 515,236" stroke="#0EA5E9" stroke-width="5" stroke-dasharray="12 10" fill="none" stroke-linecap="round"/>
  <g transform="translate(538, 224) rotate(-18)">
    <polygon points="-24,6 28,-10 -4,16" fill="#FFFFFF" stroke="#0284C7" stroke-width="3.5" stroke-linejoin="round"/>
    <polygon points="-4,16 28,-10 4,22" fill="#BAE6FD" stroke="#0284C7" stroke-width="3" stroke-linejoin="round"/>
  </g>

  <!-- Orange Butterfly -->
  <g transform="translate(1070, 236) rotate(14)">
    <ellipse cx="-12" cy="-8" rx="15" ry="11" fill="#F97316" stroke="#9A3412" stroke-width="2.5"/>
    <ellipse cx="12" cy="-8" rx="15" ry="11" fill="#F97316" stroke="#9A3412" stroke-width="2.5"/>
    <ellipse cx="-9" cy="8" rx="10" ry="8" fill="#FACC15" stroke="#9A3412" stroke-width="2.5"/>
    <ellipse cx="9" cy="8" rx="10" ry="8" fill="#FACC15" stroke="#9A3412" stroke-width="2.5"/>
    <rect x="-2.5" y="-12" width="5" height="26" rx="2.5" fill="#451A03"/>
  </g>

  <!-- Official Motto Top-Left -->
  <g transform="translate(760, 102) rotate(-3)">
    <text x="0" y="-16" text-anchor="middle"
          font-family="Fredoka, Nunito, Arial, sans-serif"
          font-weight="700" font-size="74" fill="#0D2B6B"
          stroke="#FFFFFF" stroke-width="11" paint-order="stroke" letter-spacing="1">Play • Learn •</text>
    <text x="12" y="56" text-anchor="middle"
          font-family="Fredoka, Nunito, Arial, sans-serif"
          font-weight="700" font-size="78" fill="#F97316"
          stroke="#FFFFFF" stroke-width="11" paint-order="stroke" letter-spacing="1">Explore • Grow</text>
    <path d="M-270,80 Q15,62 295,82" stroke="#FACC15" stroke-width="10" stroke-linecap="round" fill="none"/>
  </g>

  <!-- Ground Shadows under Original Kids -->
  <ellipse cx="555" cy="705" rx="125" ry="16" fill="#14532D" opacity="0.28"/>
  <ellipse cx="920" cy="705" rx="125" ry="16" fill="#14532D" opacity="0.28"/>
  <!-- Original Boy & Girl from Main Poster -->
  <image href="{boy_uri}" x="368" y="294" width="370" height="417" preserveAspectRatio="xMidYMid meet"/>
  <image href="{girl_uri}" x="735" y="298" width="385" height="413" preserveAspectRatio="xMidYMid meet"/>

  <!-- 5. LEFT 3 FEATURE BADGES -->
  {left_badges_svg}

  <!-- 6. GIANT TRANSPARENT OFFICIAL LOGO DIRECTLY ON SKY BACKGROUND (NO BOX / NO BORDER!) -->
  <g filter="url(#heroShadow)">
    <!-- MASSIVE Official H&G | Hugs and Giggles® Graphic directly on bright sunlit sky -->
    <image href="{logo_top_uri}" x="1864" y="10" width="1632" height="512" preserveAspectRatio="xMidYMid meet"/>

    <!-- Cheerful yellow sparkle dashes beside PRE-PRIMARY SCHOOL pill (matching logo style) -->
    <g stroke="#FACC15" stroke-width="11" stroke-linecap="round">
      <line x1="1895" y1="532" x2="1838" y2="510"/>
      <line x1="1885" y1="564" x2="1825" y2="564"/>
      <line x1="1895" y1="596" x2="1838" y2="618"/>
      <line x1="3465" y1="532" x2="3522" y2="510"/>
      <line x1="3475" y1="564" x2="3535" y2="564"/>
      <line x1="3465" y1="596" x2="3522" y2="618"/>
    </g>

    <!-- Clean Official Navy Subtitle Pill (EXTRA BIG PRE-PRIMARY SCHOOL!) -->
    <rect x="1920" y="516" width="1520" height="94" rx="47" fill="#0D2B6B"/>
    <text x="2680" y="586" text-anchor="middle"
          font-family="Fredoka, Nunito, Arial, sans-serif"
          font-weight="700" font-size="73" fill="#FFFFFF" letter-spacing="4.5">PRE-PRIMARY SCHOOL</text>
  </g>

  <!-- 7. RIGHT 3 FEATURE BADGES -->
  {right_badges_svg}

  <!-- 8. DAY CARE HOUSE BADGE (RIGHT — CLEAN WITHOUT TIMINGS BOX) -->
  <g filter="url(#heroShadow)">
    <g stroke="#0D2B6B" stroke-width="8" stroke-linecap="round">
      <line x1="4255" y1="275" x2="4226" y2="262"/>
      <line x1="4250" y1="352" x2="4220" y2="352"/>
      <line x1="4255" y1="430" x2="4226" y2="443"/>
      <line x1="5045" y1="275" x2="5074" y2="262"/>
      <line x1="5050" y1="352" x2="5080" y2="352"/>
      <line x1="5045" y1="430" x2="5074" y2="443"/>
    </g>
    <path d="M4650,118 L5030,272 L5030,536 Q5030,574 4992,574 L4308,574 Q4270,574 4270,536 L4270,272 Z"
          fill="#FACC15"/>
    <path d="M4650,142 L5006,286 L5006,528 Q5006,552 4982,552 L4318,552 Q4294,552 4294,528 L4294,286 Z"
          fill="#0D2B6B"/>
    <rect x="4614" y="206" width="72" height="62" rx="7" fill="#FACC15"/>
    <line x1="4650" y1="206" x2="4650" y2="268" stroke="#0D2B6B" stroke-width="5"/>
    <line x1="4614" y1="237" x2="4686" y2="237" stroke="#0D2B6B" stroke-width="5"/>
    <text x="4650" y="346" text-anchor="middle"
          font-family="Fredoka, Nunito, Arial, sans-serif" font-weight="700" font-size="86" fill="#FFFFFF">Day Care</text>
    <text x="4650" y="434" text-anchor="middle"
          font-family="Fredoka, Nunito, Arial, sans-serif" font-weight="700" font-size="94" fill="#FACC15">Facility</text>
    <rect x="4450" y="460" width="400" height="68" rx="34" fill="#FACC15"/>
    <text x="4650" y="508" text-anchor="middle"
          font-family="Fredoka, Nunito, Arial, sans-serif" font-weight="700" font-size="50" fill="#0D2B6B">Available</text>
  </g>

  <!-- 9. OUR PROGRAMMES PILL BAR (BIGGER + EVENLY SPACED + INTER FONT) -->
  <g filter="url(#softShadow)">
    <rect x="1165" y="640" width="3036" height="96" rx="48" fill="#FFFFFF" stroke="#BAE6FD" stroke-width="4.5"/>
    <rect x="1173" y="647" width="660" height="82" rx="41" fill="#FACC15"/>
    <text x="1503" y="704" text-anchor="middle"
          font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="46" fill="#0D2B6B" letter-spacing="0.5">OUR PROGRAMMES</text>

    <g transform="translate(1930, 688)">
      <g transform="scale(1.55)">
        <circle cx="-12" cy="-12" r="7" fill="#F59E0B"/><circle cx="12" cy="-12" r="7" fill="#F59E0B"/>
        <circle cx="0" cy="0" r="15" fill="#FBBF24" stroke="#B45309" stroke-width="2"/>
        <circle cx="-5" cy="-3" r="2.2" fill="#451A03"/><circle cx="5" cy="-3" r="2.2" fill="#451A03"/>
        <ellipse cx="0" cy="4" rx="6" ry="4.5" fill="#FEF3C7"/><circle cx="0" cy="2.5" r="2" fill="#451A03"/>
      </g>
      <text x="42" y="18" font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="54" fill="#0D2B6B" letter-spacing="-0.5">Playgroup</text>
    </g>
    <line x1="2420" y1="660" x2="2420" y2="716" stroke="#CBD5E1" stroke-width="3.5"/>

    <g transform="translate(2525, 688)">
      <g transform="scale(1.55)">
        <ellipse cx="-8" cy="-4" rx="10" ry="7" fill="#F97316"/><ellipse cx="8" cy="-4" rx="10" ry="7" fill="#F97316"/>
        <ellipse cx="-6" cy="7" rx="7" ry="5" fill="#FACC15"/><ellipse cx="6" cy="7" rx="7" ry="5" fill="#FACC15"/>
        <rect x="-2" y="-10" width="4" height="22" rx="2" fill="#451A03"/>
      </g>
      <text x="42" y="18" font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="54" fill="#0D2B6B" letter-spacing="-0.5">Nursery</text>
    </g>
    <line x1="2950" y1="660" x2="2950" y2="716" stroke="#CBD5E1" stroke-width="3.5"/>

    <g transform="translate(3060, 688)">
      <g transform="scale(1.55)">
        <path d="M0,14 L0,-6" stroke="#15803D" stroke-width="4" stroke-linecap="round"/>
        <path d="M0,2 C-16,-12 -22,2 -12,10 C-6,14 0,8 0,2 Z" fill="#22C55E"/>
        <path d="M0,-2 C16,-16 22,-2 12,6 C6,10 0,4 0,-2 Z" fill="#4ADE80"/>
      </g>
      <text x="42" y="18" font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="54" fill="#0D2B6B" letter-spacing="-0.5">Junior KG</text>
    </g>
    <line x1="3555" y1="660" x2="3555" y2="716" stroke="#CBD5E1" stroke-width="3.5"/>

    <g transform="translate(3670, 688)">
      <g transform="scale(1.55)">
        <polygon points="0,-16 5,-5 17,-4 8,4 11,16 0,10 -11,16 -8,4 -17,-4 -5,-5" fill="#FACC15" stroke="#D97706" stroke-width="2"/>
      </g>
      <text x="42" y="18" font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="54" fill="#0D2B6B" letter-spacing="-0.5">Senior KG</text>
    </g>
  </g>

  <!-- 10. BOTTOM NAVY FOOTER BAR WITH YELLOW WAVE (BIGGER + INTER FONT) -->
  <path d="M0,748 Q1375,726 2750,748 T5500,744 L5500,900 L0,900 Z" fill="#FACC15"/>
  <path d="M0,762 Q1375,742 2750,762 T5500,758 L5500,900 L0,900 Z" fill="#0D2B6B"/>

  <!-- Phone -->
  <g transform="translate(150, 833)">
    <circle cx="0" cy="0" r="46" fill="#FACC15"/>
    <path d="M-16,-19 C-19,-15 -19,-6 -14,4 C-7,15 3,21 13,20 C18,19 21,15 22,11 L13,4 C11,6 9,8 7,8 C1,7 -5,0 -7,-6 C-7,-8 -4,-10 -2,-12 L-10,-21 C-12,-21 -14,-20 -16,-19 Z"
          fill="#0D2B6B"/>
    <text x="68" y="28" font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="84" fill="#FFFFFF" letter-spacing="0.5">+91 85117 41151</text>
  </g>

  <line x1="1180" y1="780" x2="1180" y2="886" stroke="#FACC15" stroke-width="4.5" opacity="0.7"/>

  <!-- Email -->
  <g transform="translate(1320, 833)">
    <circle cx="0" cy="0" r="44" fill="#FACC15"/>
    <rect x="-22" y="-15" width="44" height="30" rx="5" fill="none" stroke="#0D2B6B" stroke-width="4.5"/>
    <polyline points="-21,-12 0,5 21,-12" fill="none" stroke="#0D2B6B" stroke-width="4.5" stroke-linejoin="round"/>
    <text x="66" y="22" font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="700" font-size="68" fill="#FFFFFF" letter-spacing="-0.5">hugsandgigglesahmd@gmail.com</text>
  </g>

  <line x1="2740" y1="780" x2="2740" y2="886" stroke="#FACC15" stroke-width="4.5" opacity="0.7"/>

  <!-- Full Official Address -->
  <g transform="translate(2910, 833)">
    <circle cx="0" cy="0" r="48" fill="#FACC15"/>
    <path d="M0,-25 C-14,-25 -23,-15 -23,-2 C-23,14 0,29 0,29 C0,29 23,14 23,-2 C23,-15 14,-25 0,-25 Z" fill="#0D2B6B"/>
    <circle cx="0" cy="-3" r="8.5" fill="#FACC15"/>
    <text x="72" y="-10" font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="62" fill="#FACC15" letter-spacing="-0.5">
      Hall 2, 2nd Floor, Parthvi Prime,
    </text>
    <text x="72" y="48" font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="700" font-size="56" fill="#FFFFFF" letter-spacing="-0.5">
      Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210
    </text>
  </g>

  <!-- 11. WHATSAPP SCANNABLE QR CODE (BOTTOM-RIGHT) -->
  <g filter="url(#softShadow)">
    <rect x="5156" y="616" width="262" height="274" rx="22" fill="#FFFFFF" stroke="#FACC15" stroke-width="6"/>
    {qr_rects}
    <rect x="5174" y="842" width="226" height="40" rx="12" fill="#16A34A"/>
    <text x="5287" y="869" text-anchor="middle"
          font-family="Fredoka, Nunito, Arial, sans-serif" font-weight="700" font-size="20" fill="#FFFFFF" letter-spacing="0.5">
      WHATSAPP ENQUIRY
    </text>
  </g>
</svg>
"""


def build_html(svg_text: str, width_css: str = "5500px", height_css: str = "900px", is_pdf: bool = False) -> str:
    page_css = "@page { size: 66in 10.8in; margin: 0; }" if is_pdf else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles 55x9 ft Banner</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Inter:wght@600;700;800&family=Nunito:wght@600;700;800&display=swap" rel="stylesheet">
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


def main():
    svg_text = build_svg()
    SVG_OUT.write_text(svg_text, encoding="utf-8")
    HTML_OUT.write_text(build_html(svg_text, "5500px", "900px", False), encoding="utf-8")
    HTML_PRINT_OUT.write_text(build_html(svg_text, "66in", "10.8in", True), encoding="utf-8")
    HTML_300_OUT.write_text(build_html(svg_text, "6600px", "1080px", False), encoding="utf-8")

    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome):
        chrome = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

    # 1. Fast 5500x900 Preview JPEG
    subprocess.run([
        chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=1", "--window-size=5500,900",
        "--virtual-time-budget=6000", f"--screenshot={PNG_TMP}", HTML_OUT.as_uri(),
    ], check=True)
    im = Image.open(PNG_TMP).convert("RGB")
    im.save(JPG_OUT, "JPEG", quality=95, dpi=(100, 100))

    # 2. Vector Print PDF (1:10 scale -> 66 in x 10.8 in)
    if PDF_OUT.exists():
        PDF_OUT.unlink()
    subprocess.run([
        chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
        "--virtual-time-budget=6000", f"--print-to-pdf={PDF_OUT}", HTML_PRINT_OUT.as_uri(),
    ], check=True)

    # 3. Ultra-High-Res 300 DPI Print JPEG at 1:10 scale (19800 x 3240 px = 66x10.8 in @ 300 DPI)
    subprocess.run([
        chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=3", "--window-size=6600,1080",
        "--virtual-time-budget=6000", f"--screenshot={PNG_300_TMP}", HTML_300_OUT.as_uri(),
    ], check=True)
    im300 = Image.open(PNG_300_TMP).convert("RGB")
    im300.save(JPG_300_OUT, "JPEG", quality=96, dpi=(300, 300))

    for tmp in (PNG_TMP, PNG_300_TMP, HTML_PRINT_OUT, HTML_300_OUT):
        if tmp.exists():
            tmp.unlink()

    print("Saved SVG:", SVG_OUT)
    print("Saved Preview JPG:", JPG_OUT, im.size)
    print("Saved Vector PDF (66x10.8 in):", PDF_OUT, PDF_OUT.stat().st_size, "bytes")
    print("Saved 300 DPI Print JPG:", JPG_300_OUT, im300.size)


if __name__ == "__main__":
    main()

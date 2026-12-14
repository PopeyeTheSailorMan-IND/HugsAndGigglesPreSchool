import argparse
import base64
import os
import subprocess
from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"

SVG_OUT = BASE_DIR / "Hugs_and_Giggles_Glass_14x9ft.svg"
HTML_OUT = BASE_DIR / "glass_preview.html"
HTML_PRINT_OUT = BASE_DIR / "_tmp_print.html"
HTML_300_OUT = BASE_DIR / "_tmp_300dpi.html"
PDF_OUT = BASE_DIR / "Hugs_and_Giggles_Glass_14x9ft_PRINT_1to10.pdf"
PNG_TMP = BASE_DIR / "_tmp_render.png"
PNG_300_TMP = BASE_DIR / "_tmp_render_300.png"
JPG_OUT = BASE_DIR / "Hugs_and_Giggles_Glass_14x9ft_PREVIEW.jpg"
JPG_300_OUT = BASE_DIR / "Hugs_and_Giggles_Glass_14x9ft_PRINT_300DPI.jpg"


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")


def build_side_badges(badges: list, x: float) -> str:
    bw, bh = 575, 174
    ys = [108, 306, 504]
    out = []
    for b, by in zip(badges, ys):
        fs = b["fs"]
        lines = b["lines"]
        text_y0 = by + (79 if len(lines) == 2 else 96)
        text_svg = "".join(
            f'<text x="{x + 162}" y="{text_y0 + i * (fs + 8)}" text-anchor="start" '
            f'font-family="Inter, Segoe UI, Arial, sans-serif" '
            f'font-weight="800" font-size="{fs}" fill="#0D2B6B" letter-spacing="-0.3">{line}</text>'
            for i, line in enumerate(lines)
        )
        out.append(
            f"""
            <g filter="url(#softShadow)">
              <rect x="{x}" y="{by}" width="{bw}" height="{bh}" rx="87" fill="{b['fill']}" stroke="#FFFFFF" stroke-width="8"/>
              <rect x="{x + 5}" y="{by + 5}" width="{bw - 10}" height="{bh - 10}" rx="82" fill="none" stroke="{b['stroke']}" stroke-width="4" opacity="0.75"/>
              <circle cx="{x + 84}" cy="{by + 87}" r="60" fill="#FFFFFF" stroke="{b['stroke']}" stroke-width="3" opacity="0.92"/>
              <g transform="translate({x + 84}, {by + 89}) scale(1.03)">{b['icon']}</g>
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

    hg_uri = b64_uri(ASSETS_DIR / "logo_hg.png")
    hugs_uri = b64_uri(ASSETS_DIR / "logo_hugs.png")
    and_uri = b64_uri(ASSETS_DIR / "logo_and.png")
    giggles_uri = b64_uri(ASSETS_DIR / "logo_giggles_noR.png")

    left_badges = [
        {
            "fill": "#FEFCE8",
            "stroke": "#FACC15",
            "fs": 37,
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
            "fs": 38,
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
            "fs": 38,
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

    left_badges_svg = build_side_badges(left_badges, x=55)
    right_badges_svg = build_side_badges(right_badges, x=2170)

    flowers = [
        (170, 1360, 1.0), (765, 1345, 0.95), (2035, 1345, 0.95), (2630, 1360, 1.0),
        (330, 1738, 1.0), (880, 1745, 0.95), (1400, 1735, 1.05),
        (1950, 1745, 0.9), (2490, 1738, 1.0),
    ]
    flowers_svg = []
    for fx, fy, sc in flowers:
        flowers_svg.append(
            f"""
            <g transform="translate({fx},{fy}) scale({sc})">
              <circle cx="0" cy="-10" r="6.5" fill="#FFFFFF"/>
              <circle cx="9.5" cy="-2.5" r="6.5" fill="#FFFFFF"/>
              <circle cx="5.5" cy="9" r="6.5" fill="#FFFFFF"/>
              <circle cx="-5.5" cy="9" r="6.5" fill="#FFFFFF"/>
              <circle cx="-9.5" cy="-2.5" r="6.5" fill="#FFFFFF"/>
              <circle cx="0" cy="0" r="5.5" fill="#FACC15"/>
            </g>
            """
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 2800 1800" width="16.8in" height="10.8in">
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
      <stop offset="55%" stop-color="#FFFFFF" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#FEF9C3" stop-opacity="0.35"/>
    </linearGradient>
    <radialGradient id="sunGlow" cx="50%" cy="42%" r="48%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.98"/>
      <stop offset="42%" stop-color="#FEFCE8" stop-opacity="0.90"/>
      <stop offset="74%" stop-color="#E0F2FE" stop-opacity="0.42"/>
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
      <feDropShadow dx="0" dy="7" stdDeviation="10" flood-color="#0D2B6B" flood-opacity="0.16"/>
    </filter>
    <filter id="heroShadow" x="-12%" y="-12%" width="124%" height="128%">
      <feDropShadow dx="0" dy="10" stdDeviation="16" flood-color="#0D2B6B" flood-opacity="0.22"/>
    </filter>
    <filter id="whiteSticker" x="-8%" y="-12%" width="116%" height="128%">
      <feMorphology in="SourceAlpha" result="DILATED" operator="dilate" radius="11"/>
      <feFlood flood-color="#FFFFFF" flood-opacity="1" result="WHITE"/>
      <feComposite in="WHITE" in2="DILATED" operator="in" result="OUTLINE"/>
      <feDropShadow in="OUTLINE" dx="0" dy="8" stdDeviation="11" flood-color="#0D2B6B" flood-opacity="0.24" result="SHADOW"/>
      <feMerge>
        <feMergeNode in="SHADOW"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <!-- 1. SKY BACKGROUND (FULL 14x9 COVERAGE) -->
  <rect x="0" y="0" width="2800" height="1800" fill="url(#skyGrad)"/>
  <rect x="0" y="0" width="2800" height="1800" fill="url(#skyVert)"/>
  <ellipse cx="1400" cy="700" rx="1050" ry="680" fill="url(#sunGlow)"/>

  <!-- Soft sunlit beams radiating behind stacked center logo -->
  <g opacity="0.22" fill="#FEF08A">
    <polygon points="1400,560 440,0 740,0"/>
    <polygon points="1400,560 940,0 1210,0"/>
    <polygon points="1400,560 1590,0 1860,0"/>
    <polygon points="1400,560 2060,0 2360,0"/>
  </g>

  <!-- Soft Puffy Clouds -->
  <g fill="#FFFFFF" opacity="0.92">
    <path d="M180,58 Q182,32 212,32 Q230,10 264,18 Q294,4 324,26 Q352,28 356,52 Q372,58 366,78 Q358,86 196,86 Q174,80 180,58 Z"/>
    <path d="M2380,62 Q2382,36 2412,36 Q2430,14 2464,22 Q2494,8 2524,30 Q2552,32 2556,56 Q2572,62 2566,82 Q2558,90 2396,90 Q2374,84 2380,62 Z"/>
    <path d="M710,745 Q712,724 736,724 Q750,706 774,712 Q798,700 820,718 Q842,720 844,740 Q858,746 852,762 Q844,770 722,770 Q704,764 710,745 Z" opacity="0.72"/>
    <path d="M1930,735 Q1932,714 1956,714 Q1970,696 1994,702 Q2018,690 2040,708 Q2062,710 2064,730 Q2078,736 2072,752 Q2064,760 1942,760 Q1924,754 1930,735 Z" opacity="0.72"/>
  </g>

  <!-- 2. ROLLING GREEN HILLS (LOW IN CENTER SO ORANGE 'Giggles' STAYS ON BRIGHT SKY/GLOW) -->
  <path d="M0,1085 Q430,1010 850,1150 Q1400,1290 1950,1150 Q2370,1010 2800,1085 L2800,1800 L0,1800 Z" fill="url(#hillBack)"/>
  <path d="M0,1190 Q520,1130 1050,1265 Q1400,1340 1750,1265 Q2280,1130 2800,1190 L2800,1800 L0,1800 Z" fill="url(#hillMid)"/>
  <path d="M0,1310 Q700,1275 1400,1350 T2800,1310 L2800,1800 L0,1800 Z" fill="url(#hillFront)"/>

  <!-- 3. FRAMING TREES (OUTER LEFT & OUTER RIGHT EDGES) -->
  <image href="{tree_l_uri}" x="-130" y="695" width="375" height="469" preserveAspectRatio="xMidYMid meet"/>
  <image href="{tree_r_uri}" x="2555" y="695" width="375" height="469" preserveAspectRatio="xMidYMid meet"/>

  <!-- Foreground Side Bushes -->
  <g fill="#22C55E">
    <circle cx="32" cy="1365" r="72"/><circle cx="122" cy="1385" r="62"/><circle cx="205" cy="1402" r="48"/>
    <circle cx="2768" cy="1360" r="74"/><circle cx="2676" cy="1382" r="62"/><circle cx="2590" cy="1400" r="48"/>
  </g>
  <g fill="#4ADE80" opacity="0.65">
    <circle cx="26" cy="1352" r="48"/><circle cx="116" cy="1372" r="40"/>
    <circle cx="2772" cy="1348" r="50"/><circle cx="2682" cy="1370" r="42"/>
  </g>

  {''.join(flowers_svg)}

  <!-- Subtle Playful Paper Plane & Butterfly framing the side sky -->
  <path d="M625,880 C685,825 765,830 825,795" stroke="#0EA5E9" stroke-width="5" stroke-dasharray="12 10" fill="none" stroke-linecap="round"/>
  <g transform="translate(848, 784) rotate(-18)">
    <polygon points="-22,5 25,-9 -4,14" fill="#FFFFFF" stroke="#0284C7" stroke-width="3.5" stroke-linejoin="round"/>
    <polygon points="-4,14 25,-9 4,20" fill="#BAE6FD" stroke="#0284C7" stroke-width="3" stroke-linejoin="round"/>
  </g>
  <g transform="translate(2010, 825) rotate(14)">
    <ellipse cx="-13" cy="-8" rx="16" ry="11.5" fill="#F97316" stroke="#9A3412" stroke-width="2.5"/>
    <ellipse cx="13" cy="-8" rx="16" ry="11.5" fill="#F97316" stroke="#9A3412" stroke-width="2.5"/>
    <ellipse cx="-10" cy="8" rx="11" ry="8.5" fill="#FACC15" stroke="#9A3412" stroke-width="2.5"/>
    <ellipse cx="10" cy="8" rx="11" ry="8.5" fill="#FACC15" stroke="#9A3412" stroke-width="2.5"/>
    <rect x="-2.5" y="-12" width="5" height="27" rx="2.5" fill="#451A03"/>
  </g>

  <!-- 4. BOTH SIDES: 3 + 3 FEATURE BADGES -->
  {left_badges_svg}
  {right_badges_svg}

  <!-- 5. CENTER HUGE STACKED LOGO (100% UNIFORM 2.16x SCALE + GLASS-BOARD WHITE STICKER THEME) -->
  <image href="{hg_uri}" x="1021" y="16" width="758" height="605" preserveAspectRatio="xMidYMid meet" filter="url(#whiteSticker)"/>
  <image href="{hugs_uri}" x="1104" y="626" width="592" height="270" preserveAspectRatio="xMidYMid meet" filter="url(#whiteSticker)"/>
  <image href="{and_uri}" x="1196" y="906" width="408" height="179" preserveAspectRatio="xMidYMid meet" filter="url(#whiteSticker)"/>
  <image href="{giggles_uri}" x="913" y="1092" width="974" height="287" preserveAspectRatio="xMidYMid meet" filter="url(#whiteSticker)"/>

  <!-- Official Navy Subtitle Pill: PRE-PRIMARY SCHOOL (BIGGER FONT!) -->
  <g filter="url(#softShadow)">
    <rect x="780" y="1398" width="1240" height="114" rx="57" fill="#0D2B6B"/>
    <text x="1400" y="1481" text-anchor="middle"
          font-family="Fredoka, Nunito, Arial, sans-serif"
          font-weight="700" font-size="78" fill="#FFFFFF" letter-spacing="2.2">PRE-PRIMARY SCHOOL</text>
  </g>

  <!-- 6. LOWER GRASS ZONE: BOY ON LEFT + Mo. BELOW BOY, GIRL ON RIGHT + Email BELOW GIRL -->
  <ellipse cx="395" cy="1366" rx="158" ry="20" fill="#14532D" opacity="0.28"/>
  <ellipse cx="2405" cy="1366" rx="158" ry="20" fill="#14532D" opacity="0.28"/>
  <image href="{boy_uri}" x="155" y="828" width="480" height="541" preserveAspectRatio="xMidYMid meet"/>
  <image href="{girl_uri}" x="2155" y="834" width="500" height="535" preserveAspectRatio="xMidYMid meet"/>

  <!-- Mo. 8511741151 below Boy (BIGGER FONT!) -->
  <g filter="url(#softShadow)">
    <rect x="45" y="1398" width="700" height="114" rx="38" fill="#FFFFFF" stroke="#F97316" stroke-width="5.5"/>
    <text x="395" y="1477" text-anchor="middle"
          font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="66" fill="#0D2B6B" letter-spacing="0.2">
      Mo. <tspan fill="#EA580C">8511741151</tspan>
    </text>
  </g>

  <!-- Email : hugsandgigglesahmd@gmail.com below Girl (2-LINE BIGGER FONT!) -->
  <g filter="url(#softShadow)">
    <rect x="2055" y="1398" width="700" height="114" rx="38" fill="#FFFFFF" stroke="#F97316" stroke-width="5.5"/>
    <text x="2405" y="1442" text-anchor="middle"
          font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="35" fill="#0D2B6B" letter-spacing="0.5">Email :</text>
    <text x="2405" y="1491" text-anchor="middle"
          font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="40" fill="#0284C7" letter-spacing="-0.4">hugsandgigglesahmd@gmail.com</text>
  </g>

  <!-- 7. BOTTOM: OUR PROGRAMMES PILL BAR -->
  <g filter="url(#softShadow)">
    <rect x="100" y="1546" width="2600" height="126" rx="63" fill="#FFFFFF" stroke="#BAE6FD" stroke-width="5"/>
    <rect x="110" y="1555" width="530" height="108" rx="54" fill="#FACC15"/>
    <text x="375" y="1624" text-anchor="middle"
          font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="40" fill="#0D2B6B" letter-spacing="0.4">OUR PROGRAMMES</text>

    <!-- Playgroup -->
    <g transform="translate(745, 1609)">
      <g transform="scale(1.5)">
        <circle cx="-12" cy="-12" r="7" fill="#F59E0B"/><circle cx="12" cy="-12" r="7" fill="#F59E0B"/>
        <circle cx="0" cy="0" r="15" fill="#FBBF24" stroke="#B45309" stroke-width="2"/>
        <circle cx="-5" cy="-3" r="2.2" fill="#451A03"/><circle cx="5" cy="-3" r="2.2" fill="#451A03"/>
        <ellipse cx="0" cy="4" rx="6" ry="4.5" fill="#FEF3C7"/><circle cx="0" cy="2.5" r="2" fill="#451A03"/>
      </g>
      <text x="44" y="17" font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="48" fill="#0D2B6B" letter-spacing="-0.5">Playgroup</text>
    </g>
    <line x1="1140" y1="1574" x2="1140" y2="1644" stroke="#CBD5E1" stroke-width="4"/>

    <!-- Nursery -->
    <g transform="translate(1245, 1609)">
      <g transform="scale(1.5)">
        <ellipse cx="-8" cy="-4" rx="10" ry="7" fill="#F97316"/><ellipse cx="8" cy="-4" rx="10" ry="7" fill="#F97316"/>
        <ellipse cx="-6" cy="7" rx="7" ry="5" fill="#FACC15"/><ellipse cx="6" cy="7" rx="7" ry="5" fill="#FACC15"/>
        <rect x="-2" y="-10" width="4" height="22" rx="2" fill="#451A03"/>
      </g>
      <text x="44" y="17" font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="48" fill="#0D2B6B" letter-spacing="-0.5">Nursery</text>
    </g>
    <line x1="1585" y1="1574" x2="1585" y2="1644" stroke="#CBD5E1" stroke-width="4"/>

    <!-- Junior KG -->
    <g transform="translate(1690, 1609)">
      <g transform="scale(1.5)">
        <path d="M0,14 L0,-6" stroke="#15803D" stroke-width="4" stroke-linecap="round"/>
        <path d="M0,2 C-16,-12 -22,2 -12,10 C-6,14 0,8 0,2 Z" fill="#22C55E"/>
        <path d="M0,-2 C16,-16 22,-2 12,6 C6,10 0,4 0,-2 Z" fill="#4ADE80"/>
      </g>
      <text x="44" y="17" font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="48" fill="#0D2B6B" letter-spacing="-0.5">Junior KG</text>
    </g>
    <line x1="2105" y1="1574" x2="2105" y2="1644" stroke="#CBD5E1" stroke-width="4"/>

    <!-- Senior KG -->
    <g transform="translate(2215, 1609)">
      <g transform="scale(1.5)">
        <polygon points="0,-16 5,-5 17,-4 8,4 11,16 0,10 -11,16 -8,4 -17,-4 -5,-5" fill="#FACC15" stroke="#D97706" stroke-width="2"/>
      </g>
      <text x="44" y="17" font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" font-size="48" fill="#0D2B6B" letter-spacing="-0.5">Senior KG</text>
    </g>
  </g>
</svg>
"""


def build_html(svg_text: str, width_css: str = "2800px", height_css: str = "1800px", is_pdf: bool = False) -> str:
    page_css = "@page { size: 16.8in 10.8in; margin: 0; }" if is_pdf else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles 14x9 ft Glass Poster</title>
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
    parser = argparse.ArgumentParser(description="Generate 14x9 ft Glass Poster assets")
    parser.add_argument("--print", dest="make_print", action="store_true",
                        help="Also generate 1:10 Vector PDF and 300 DPI Print JPEG")
    args = parser.parse_args()

    svg_text = build_svg()
    SVG_OUT.write_text(svg_text, encoding="utf-8")
    HTML_OUT.write_text(build_html(svg_text, "2800px", "1800px", False), encoding="utf-8")

    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome):
        chrome = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

    # Fast 2800x1800 Preview JPEG
    subprocess.run([
        chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=1", "--window-size=2800,1800",
        "--virtual-time-budget=6000", f"--screenshot={PNG_TMP}", HTML_OUT.as_uri(),
    ], check=True)
    im = Image.open(PNG_TMP).convert("RGB")
    im.save(JPG_OUT, "JPEG", quality=95, dpi=(100, 100))
    if PNG_TMP.exists():
        PNG_TMP.unlink()

    print("Saved SVG:", SVG_OUT)
    print("Saved Preview JPG:", JPG_OUT, im.size)

    if args.make_print:
        HTML_PRINT_OUT.write_text(build_html(svg_text, "16.8in", "10.8in", True), encoding="utf-8")
        HTML_300_OUT.write_text(build_html(svg_text, "1680px", "1080px", False), encoding="utf-8")

        if PDF_OUT.exists():
            PDF_OUT.unlink()
        subprocess.run([
            chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
            "--virtual-time-budget=6000", f"--print-to-pdf={PDF_OUT}", HTML_PRINT_OUT.as_uri(),
        ], check=True)

        # 300 DPI Print JPEG at 1:10 scale (5040 x 3240 px = 16.8 x 10.8 in @ 300 DPI)
        subprocess.run([
            chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--force-device-scale-factor=3", "--window-size=1680,1080",
            "--virtual-time-budget=6000", f"--screenshot={PNG_300_TMP}", HTML_300_OUT.as_uri(),
        ], check=True)
        im300 = Image.open(PNG_300_TMP).convert("RGB")
        im300.save(JPG_300_OUT, "JPEG", quality=96, dpi=(300, 300))

        for tmp in (PNG_300_TMP, HTML_PRINT_OUT, HTML_300_OUT):
            if tmp.exists():
                tmp.unlink()

        print("Saved Vector PDF (16.8x10.8 in):", PDF_OUT, PDF_OUT.stat().st_size, "bytes")
        print("Saved 300 DPI Print JPG:", JPG_300_OUT, im300.size)


if __name__ == "__main__":
    main()

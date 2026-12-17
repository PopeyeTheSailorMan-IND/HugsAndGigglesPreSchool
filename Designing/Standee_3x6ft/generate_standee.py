import base64
import os
import subprocess
from pathlib import Path
from PIL import Image
from reportlab.graphics.barcode import qr

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR.parent.parent

ASSETS_BOARD = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets"
ASSETS_BANNER = WORKSPACE_DIR / "Designing" / "Fascia_Banner_55x9ft" / "assets"
ASSETS_KIT = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets"

SVG_OUT = BASE_DIR / "Hugs_and_Giggles_Standee_3x6ft.svg"
HTML_PREVIEW_OUT = BASE_DIR / "_tmp_preview.html"
HTML_PRINT_PDF_OUT = BASE_DIR / "_tmp_print_pdf.html"
HTML_FULLSIZE_OUT = BASE_DIR / "_tmp_fullsize.html"

PREVIEW_PNG_OUT = BASE_DIR / "Hugs_and_Giggles_Standee_3x6ft_PREVIEW.png"
PDF_OUT = BASE_DIR / "Hugs_and_Giggles_Standee_3x6ft_PRINT_1to10.pdf"
FULLSIZE_TMP_PNG = BASE_DIR / "_tmp_fullsize.png"
FULLSIZE_JPG_OUT = BASE_DIR / "Hugs_and_Giggles_Standee_3x6ft_PRINT_150DPI_FullSize.jpg"
NOTE_OUT = BASE_DIR / "HOW_TO_PRINT_STANDEE_3x6ft.txt"

WA_URL = (
    "https://wa.me/918511741151?text="
    "Hi%20Hugs%20and%20Giggles%2C%20I%20would%20like%20to%20enquire%20about%20Admissions."
)
MAPS_URL = (
    "https://www.google.com/maps/search/?api=1&query="
    "Parthvi+Prime+Opp+Kasindra+Gate+Kasindra+Ahmedabad+382210"
)
IG_URL = "https://www.instagram.com/hugsandgiggleskasindra/"


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def build_qr_rects(url: str, x: float, y: float, size: float, color: str = "#0D2B6B") -> str:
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


def build_cloud_badge(
    cx: float,
    cy: float,
    w: float,
    h: float,
    lines: list[str],
    dot_color: str,
    tilt: float = 0.0,
    font_size: int = 21,
) -> str:
    # Scalloped playful cloud shape centered at (cx, cy)
    hw = w / 2.0
    hh = h / 2.0
    # Build smooth multi-lobe cloud path around bounding box
    cloud_path = (
        f"M {-hw + 28:.1f},{-hh + 14:.1f} "
        f"C {-hw + 8:.1f},{-hh - 14:.1f} {-hw * 0.38:.1f},{-hh - 16:.1f} {-hw * 0.22:.1f},{-hh + 4:.1f} "
        f"C {-hw * 0.05:.1f},{-hh - 18:.1f} {hw * 0.22:.1f},{-hh - 18:.1f} {hw * 0.34:.1f},{-hh + 4:.1f} "
        f"C {hw * 0.56:.1f},{-hh - 14:.1f} {hw - 6:.1f},{-hh - 8:.1f} {hw - 16:.1f},{-hh + 18:.1f} "
        f"C {hw + 12:.1f},{-hh * 0.25:.1f} {hw + 12:.1f},{hh * 0.38:.1f} {hw - 18:.1f},{hh - 10:.1f} "
        f"C {hw - 6:.1f},{hh + 14:.1f} {hw * 0.42:.1f},{hh + 14:.1f} {hw * 0.24:.1f},{hh - 2:.1f} "
        f"C {hw * 0.06:.1f},{hh + 16:.1f} {-hw * 0.20:.1f},{hh + 16:.1f} {-hw * 0.34:.1f},{hh - 2:.1f} "
        f"C {-hw * 0.56:.1f},{hh + 14:.1f} {-hw + 8:.1f},{hh + 12:.1f} {-hw + 18:.1f},{hh - 12:.1f} "
        f"C {-hw - 12:.1f},{hh * 0.35:.1f} {-hw - 12:.1f},{-hh * 0.30:.1f} {-hw + 28:.1f},{-hh + 14:.1f} Z"
    )
    line_h = font_size + 5
    start_y = -((len(lines) - 1) * line_h) / 2.0 + font_size * 0.34
    texts = "".join(
        f'<text x="14" y="{start_y + i * line_h:.1f}" text-anchor="middle" '
        f'font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="800" '
        f'font-size="{font_size}" fill="#0D2B6B" letter-spacing="-0.3">{line}</text>'
        for i, line in enumerate(lines)
    )
    return f"""
    <g transform="translate({cx:.1f}, {cy:.1f}) rotate({tilt:.1f})" filter="url(#softShadow)">
      <path d="{cloud_path}" fill="#FEF08A" stroke="#FFFFFF" stroke-width="5"/>
      <path d="{cloud_path}" fill="none" stroke="#F59E0B" stroke-width="2.2" opacity="0.85"/>
      <circle cx="{-hw + 22:.1f}" cy="0" r="9.5" fill="{dot_color}" stroke="#FFFFFF" stroke-width="2.5"/>
      {texts}
    </g>
    """


def build_program_bars() -> str:
    programs = [
        {"name": "Playgroup", "age": "2 – 3 Years", "bg": "#FACC15", "fg": "#0D2B6B", "sub": "#1E3A8A", "check": "#0D2B6B"},
        {"name": "Nursery", "age": "3 – 4 Years", "bg": "#0D2B6B", "fg": "#FFFFFF", "sub": "#FDE047", "check": "#0D2B6B"},
        {"name": "Junior KG", "age": "4 – 5 Years", "bg": "#FACC15", "fg": "#0D2B6B", "sub": "#1E3A8A", "check": "#0D2B6B"},
        {"name": "Senior KG", "age": "5 – 6 Years", "bg": "#0D2B6B", "fg": "#FFFFFF", "sub": "#FDE047", "check": "#0D2B6B"},
        {"name": "Day Care", "age": "2+ Yrs • Full Day", "bg": "#F97316", "fg": "#FFFFFF", "sub": "#FEF9C3", "check": "#EA580C"},
    ]
    out = []
    # Section Pill Header
    out.append("""
    <g filter="url(#softShadow)">
      <rect x="654" y="556" width="386" height="50" rx="25" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="3.5"/>
      <text x="847" y="589" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
            font-weight="900" font-size="24" fill="#0D2B6B" letter-spacing="1.4">OUR PROGRAMMES</text>
    </g>
    """)
    y0 = 630
    bar_h = 104
    gap = 20
    for i, p in enumerate(programs):
        y = y0 + i * (bar_h + gap)
        x_start = 620
        bar_w = 480  # extends past 1080 edge so rounded right stays flush cleanly
        out.append(f"""
        <g filter="url(#softShadow)">
          <rect x="{x_start}" y="{y}" width="{bar_w}" height="{bar_h}" rx="52"
                fill="{p['bg']}" stroke="#FFFFFF" stroke-width="4.5"/>
          <circle cx="{x_start + 54}" cy="{y + bar_h/2:.1f}" r="22" fill="#FFFFFF"/>
          <path d="M {x_start + 45},{y + bar_h/2:.1f} l 6,7 l 12,-14" fill="none"
                stroke="{p['check']}" stroke-width="4.5"
                stroke-linecap="round" stroke-linejoin="round"/>
          <text x="{x_start + 94}" y="{y + 52}" font-family="Inter, Segoe UI, Arial, sans-serif"
                font-weight="900" font-size="38" fill="{p['fg']}" letter-spacing="-0.6">{p['name']}</text>
          <text x="{x_start + 96}" y="{y + 84}" font-family="Inter, Segoe UI, Arial, sans-serif"
                font-weight="700" font-size="20" fill="{p['sub']}" letter-spacing="0.2">{p['age']}</text>
        </g>
        """)
    return "\n".join(out)


def build_feature_pills_row() -> str:
    pills = [
        ("Safe 2nd Floor Campus", "#DBEAFE", "#1D4ED8"),
        ("CCTV Surveillance", "#DCFCE7", "#15803D"),
        ("NEP 2020 Play-Way", "#FEF3C7", "#B45309"),
        ("AC Classrooms", "#E0F2FE", "#0369A1"),
        ("Caring Educators", "#FCE7F3", "#BE185D"),
    ]
    # Single balanced row across x=44..1036 (992 px)
    widths = [230, 194, 200, 174, 186]
    gap = 8
    total_w = sum(widths) + gap * (len(widths) - 1)
    x = (1080 - total_w) / 2.0
    y = 1468
    h = 54
    out = []
    for (label, bg, dot), w in zip(pills, widths):
        out.append(f"""
        <g filter="url(#pillShadow)">
          <rect x="{x:.1f}" y="{y}" width="{w}" height="{h}" rx="27" fill="#FFFFFF" stroke="{dot}" stroke-width="2.5"/>
          <circle cx="{x + 20:.1f}" cy="{y + h/2:.1f}" r="7" fill="{dot}"/>
          <text x="{x + 33:.1f}" y="{y + 34}" font-family="Inter, Segoe UI, Arial, sans-serif"
                font-weight="800" font-size="16" fill="#0D2B6B" letter-spacing="-0.25">{label}</text>
        </g>
        """)
        x += w + gap
    return "\n".join(out)


def build_qr_cards() -> str:
    cards = [
        {
            "x": 54,
            "url": WA_URL,
            "qr_color": "#0D2B6B",
            "badge_bg": "#16A34A",
            "title": "WHATSAPP ENQUIRY",
            "sub": "Scan to Chat Instantly",
        },
        {
            "x": 394,
            "url": MAPS_URL,
            "qr_color": "#0D2B6B",
            "badge_bg": "#0EA5E9",
            "title": "GOOGLE MAPS",
            "sub": "Scan for Directions",
        },
        {
            "x": 734,
            "url": IG_URL,
            "qr_color": "#0D2B6B",
            "badge_bg": "#F97316",
            "title": "INSTAGRAM",
            "sub": "@hugsandgiggleskasindra",
        },
    ]
    out = []
    card_w = 292
    card_h = 248
    card_y = 1830
    qr_size = 152
    for c in cards:
        cx = c["x"]
        qx = cx + (card_w - qr_size) / 2.0
        qy = card_y + 14
        qr_rects = build_qr_rects(c["url"], qx, qy, qr_size, c["qr_color"])
        out.append(f"""
        <g filter="url(#softShadow)">
          <rect x="{cx}" y="{card_y}" width="{card_w}" height="{card_h}" rx="24"
                fill="#FFFFFF" stroke="#FACC15" stroke-width="4"/>
          <rect x="{qx - 6:.1f}" y="{qy - 6:.1f}" width="{qr_size + 12}" height="{qr_size + 12}" rx="12" fill="#FFFFFF"/>
          {qr_rects}
          <rect x="{cx + 18}" y="{card_y + 176}" width="{card_w - 36}" height="36" rx="18" fill="{c['badge_bg']}"/>
          <text x="{cx + card_w/2:.1f}" y="{card_y + 200}" text-anchor="middle"
                font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="900"
                font-size="17" fill="#FFFFFF" letter-spacing="0.4">{c['title']}</text>
          <text x="{cx + card_w/2:.1f}" y="{card_y + 234}" text-anchor="middle"
                font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="700"
                font-size="14.5" fill="#0D2B6B" letter-spacing="-0.1">{c['sub']}</text>
        </g>
        """)
    return "\n".join(out)


def build_svg() -> str:
    logo_top_uri = b64_uri(ASSETS_BOARD / "logo_top_noR.png")
    sub1_uri = b64_uri(ASSETS_BANNER / "logo_sub1.png")
    sub2_uri = b64_uri(ASSETS_BANNER / "logo_sub2.png")
    boy_uri = b64_uri(ASSETS_KIT / "orig_boy_clean.png")
    girl_uri = b64_uri(ASSETS_KIT / "orig_girl_clean.png")

    clouds = "\n".join([
        build_cloud_badge(188, 616, 280, 96, ["Personal", "Attention"], "#F97316", tilt=-1.8, font_size=22),
        build_cloud_badge(478, 608, 290, 98, ["Holistic Development", "Approach"], "#16A34A", tilt=1.4, font_size=18.5),
        build_cloud_badge(186, 734, 282, 98, ["Safe & Hygienic", "Atmosphere"], "#0EA5E9", tilt=1.2, font_size=20.5),
        build_cloud_badge(478, 728, 286, 98, ["Expert Educators", "Teaching"], "#EC4899", tilt=-1.3, font_size=20.5),
        build_cloud_badge(190, 854, 296, 104, ["Child-Based Kiducation", "Philosophy"], "#8B5CF6", tilt=-1.0, font_size=17.5),
        build_cloud_badge(480, 848, 282, 98, ["Activity-Rich", "Curriculum"], "#EF4444", tilt=1.5, font_size=21),
    ])

    program_bars = build_program_bars()
    feature_pills = build_feature_pills_row()
    qr_cards = build_qr_cards()

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 1080 2160" width="1080" height="2160">
  <defs>
    <linearGradient id="skyGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0EA5E9"/>
      <stop offset="28%" stop-color="#29B6F6"/>
      <stop offset="68%" stop-color="#7DD3FC"/>
      <stop offset="100%" stop-color="#E0F2FE"/>
    </linearGradient>

    <linearGradient id="boardGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#14532D"/>
      <stop offset="55%" stop-color="#0F5132"/>
      <stop offset="100%" stop-color="#064E3B"/>
    </linearGradient>

    <linearGradient id="grassGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#4ADE80"/>
      <stop offset="45%" stop-color="#22C55E"/>
      <stop offset="100%" stop-color="#15803D"/>
    </linearGradient>

    <filter id="softShadow" x="-12%" y="-12%" width="124%" height="128%">
      <feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#0D2B6B" flood-opacity="0.22"/>
    </filter>

    <filter id="pillShadow" x="-10%" y="-10%" width="120%" height="125%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0D2B6B" flood-opacity="0.16"/>
    </filter>

    <filter id="mascotShadow" x="-12%" y="-12%" width="124%" height="128%">
      <feDropShadow dx="0" dy="10" stdDeviation="8" flood-color="#064E3B" flood-opacity="0.28"/>
    </filter>
  </defs>

  <!-- 1. FULL-BLEED BRIGHT SKY BACKGROUND -->
  <rect x="0" y="0" width="1080" height="1620" fill="url(#skyGrad)"/>

  <!-- Subtle Sun Glow & Ambient Sky Clouds -->
  <circle cx="960" cy="180" r="190" fill="#FEF08A" opacity="0.24"/>
  <circle cx="960" cy="180" r="120" fill="#FDE047" opacity="0.22"/>
  <g fill="#FFFFFF" opacity="0.34">
    <ellipse cx="140" cy="240" rx="115" ry="42"/>
    <ellipse cx="215" cy="232" rx="78" ry="34"/>
    <ellipse cx="920" cy="520" rx="135" ry="44"/>
    <ellipse cx="835" cy="528" rx="82" ry="32"/>
    <ellipse cx="160" cy="1080" rx="125" ry="42"/>
  </g>

  <!-- Subtle Festive Confetti Dots in Upper Sky -->
  <g opacity="0.7">
    <circle cx="62" cy="532" r="7" fill="#FACC15"/>
    <circle cx="620" cy="536" r="8" fill="#FFFFFF"/>
    <circle cx="1032" cy="252" r="7" fill="#FACC15"/>
    <circle cx="585" cy="942" r="7" fill="#F97316"/>
    <circle cx="48" cy="968" r="8" fill="#FFFFFF"/>
  </g>

  <!-- 2. TOP HEADER BAR (LOGO LEFT + MOTTO/CURRICULUM BADGE RIGHT) -->
  <!-- Logo Card (Left) -->
  <g filter="url(#softShadow)">
    <rect x="42" y="34" width="602" height="196" rx="30" fill="#FFFFFF" stroke="#FACC15" stroke-width="5"/>
    <image href="{logo_top_uri}" x="88" y="44" width="510" height="126" preserveAspectRatio="xMidYMid meet"/>
    <image href="{sub1_uri}" x="66" y="173" width="248" height="44" preserveAspectRatio="xMidYMid meet"/>
    <image href="{sub2_uri}" x="322" y="173" width="298" height="44" preserveAspectRatio="xMidYMid meet"/>
  </g>

  <!-- Motto & Play-Way Badge (Right) -->
  <g filter="url(#softShadow)">
    <rect x="664" y="34" width="374" height="196" rx="30" fill="#FEFCE8" stroke="#0D2B6B" stroke-width="4.5"/>
    <rect x="688" y="52" width="326" height="42" rx="21" fill="#0D2B6B"/>
    <text x="851" y="79" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="800" font-size="18.5" fill="#FACC15" letter-spacing="1.0">NEP 2020 PLAY-WAY</text>
    <text x="851" y="138" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="31" fill="#0D2B6B" letter-spacing="-0.4">Play • Learn</text>
    <text x="851" y="178" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="31" fill="#F97316" letter-spacing="-0.4">Explore • Grow</text>
    <text x="851" y="210" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="700" font-size="15.5" fill="#475569">Strong Foundation • Joyful Childhood</text>
  </g>

  <!-- 3. CHALKBOARD HERO BANNER ("Hugs and Giggles" + "ADMISSION OPEN" — No Year, No Offer) -->
  <g filter="url(#softShadow)">
    <!-- Yellow/Gold Outer Frame -->
    <rect x="42" y="256" width="996" height="270" rx="32" fill="#FACC15" stroke="#FFFFFF" stroke-width="5"/>
    <rect x="52" y="266" width="976" height="250" rx="26" fill="#D97706" opacity="0.22"/>
    <!-- Green Chalkboard Surface -->
    <rect x="60" y="274" width="960" height="234" rx="20" fill="url(#boardGrad)" stroke="#FEF08A" stroke-width="3"/>

    <!-- Subtle Chalk Doodles (Star, ABC, Pencil) -->
    <g stroke="#FFFFFF" stroke-width="2.5" fill="none" opacity="0.35" stroke-linecap="round">
      <polygon points="108,308 114,322 129,322 117,331 122,345 108,337 94,345 99,331 87,322 102,322"/>
      <polygon points="972,308 978,322 993,322 981,331 986,345 972,337 958,345 963,331 951,322 966,322"/>
      <rect x="86" y="438" width="32" height="32" rx="5"/>
      <text x="102" y="461" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-weight="800" font-size="18" fill="#FFFFFF" stroke="none">A</text>
      <rect x="962" y="438" width="32" height="32" rx="5"/>
      <text x="978" y="461" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-weight="800" font-size="18" fill="#FFFFFF" stroke="none">B</text>
    </g>

    <!-- Chalkboard Typography -->
    <text x="540" y="332" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="38" fill="#FACC15" letter-spacing="1.5">Hugs and Giggles</text>
    <text x="540" y="432" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="94" fill="#FFFFFF" letter-spacing="-1.5">ADMISSION OPEN</text>
    <rect x="260" y="454" width="560" height="36" rx="18" fill="#FFFFFF" opacity="0.16"/>
    <text x="540" y="479" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="800" font-size="21" fill="#FEF08A" letter-spacing="1.8">PRE-PRIMARY SCHOOL &amp; DAY CARE FACILITY</text>

    <!-- Tiny Colorful Chalk Sticks on Bottom Ledge -->
    <rect x="170" y="502" width="36" height="8" rx="4" fill="#FFFFFF"/>
    <rect x="216" y="502" width="34" height="8" rx="4" fill="#F97316"/>
    <rect x="830" y="502" width="38" height="8" rx="4" fill="#38BDF8"/>
  </g>

  <!-- 4. MIDDLE HERO: 6 YELLOW FEATURE CLOUDS + BOY & GIRL MASCOTS + STACKED PROGRAM BARS -->
  {clouds}

  {program_bars}

  <!-- 5. LUSH GREEN MEADOW HILLS (Supporting Mascots & Timings) -->
  <path d="M 0,1310 Q 270,1245 580,1305 T 1080,1278 L 1080,1620 L 0,1620 Z" fill="#86EFAC" opacity="0.65"/>
  <path d="M 0,1335 Q 290,1275 610,1335 T 1080,1312 L 1080,1620 L 0,1620 Z" fill="url(#grassGrad)"/>

  <!-- Standard Official Boy & Girl Mascots (Standing Joyfully on Meadow) -->
  <ellipse cx="164" cy="1312" rx="118" ry="16" fill="#15803D" opacity="0.28"/>
  <ellipse cx="456" cy="1312" rx="118" ry="16" fill="#15803D" opacity="0.28"/>
  <g filter="url(#mascotShadow)">
    <image href="{boy_uri}" x="16" y="932" width="294" height="390" preserveAspectRatio="xMidYMid meet"/>
    <image href="{girl_uri}" x="310" y="932" width="294" height="390" preserveAspectRatio="xMidYMid meet"/>
  </g>

  <!-- 6. TIMINGS TWIN CARDS + EXTRA CAMPUS FEATURE PILLS -->
  <g filter="url(#softShadow)">
    <!-- School Timings Card -->
    <rect x="44" y="1352" width="484" height="96" rx="22" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="4"/>
    <circle cx="96" cy="1400" r="28" fill="#FEF3C7"/>
    <circle cx="96" cy="1400" r="14" fill="none" stroke="#F97316" stroke-width="3.5"/>
    <polyline points="96,1392 96,1400 103,1404" fill="none" stroke="#F97316" stroke-width="3.2" stroke-linecap="round"/>
    <text x="140" y="1389" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="800" font-size="19" fill="#F97316" letter-spacing="0.8">SCHOOL TIMINGS</text>
    <text x="140" y="1426" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="31" fill="#0D2B6B" letter-spacing="-0.5">8:30 AM – 12:30 PM</text>

    <!-- Day Care Timings Card -->
    <rect x="552" y="1352" width="484" height="96" rx="22" fill="#FFFFFF" stroke="#16A34A" stroke-width="4"/>
    <circle cx="604" cy="1400" r="28" fill="#DCFCE7"/>
    <path d="M 590,1401 L 604,1388 L 618,1401 L 618,1414 L 590,1414 Z" fill="none" stroke="#16A34A" stroke-width="3.2" stroke-linejoin="round"/>
    <text x="648" y="1389" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="800" font-size="19" fill="#16A34A" letter-spacing="0.8">DAY CARE TIMINGS</text>
    <text x="648" y="1426" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="31" fill="#0D2B6B" letter-spacing="-0.5">8:30 AM – 6:30 PM</text>
  </g>

  {feature_pills}

  <!-- 7. ROYAL NAVY BOTTOM FOOTER (Wave + Address + Phone Box + 3 QR Codes) -->
  <path d="M 0,1546 Q 270,1516 540,1546 T 1080,1542 L 1080,2160 L 0,2160 Z" fill="#FACC15"/>
  <path d="M 0,1558 Q 270,1528 540,1558 T 1080,1554 L 1080,2160 L 0,2160 Z" fill="#F97316"/>
  <path d="M 0,1567 Q 270,1538 540,1567 T 1080,1563 L 1080,2160 L 0,2160 Z" fill="#0D2B6B"/>

  <!-- Campus Address Block -->
  <g transform="translate(540, 1612)">
    <g transform="translate(-394, 16)">
      <circle cx="0" cy="0" r="24" fill="#FACC15"/>
      <path d="M 0,-13 C -8,-13 -13,-7 -13,0 C -13,8 0,16 0,16 C 0,16 13,8 13,0 C 13,-7 8,-13 0,-13 Z" fill="#0D2B6B"/>
      <circle cx="0" cy="-1" r="4.5" fill="#FACC15"/>
    </g>
    <text x="24" y="8" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="33" fill="#FACC15" letter-spacing="-0.3">
      Hall 2, 2nd Floor, Parthvi Prime,
    </text>
    <text x="24" y="48" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="700" font-size="28" fill="#FFFFFF" letter-spacing="-0.2">
      Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210
    </text>
  </g>

  <!-- Bold High-Contrast White Phone Pill (Inspired by reference bottom phone box) -->
  <g filter="url(#softShadow)">
    <rect x="170" y="1692" width="740" height="96" rx="48" fill="#FFFFFF" stroke="#FACC15" stroke-width="5"/>
    <circle cx="236" cy="1740" r="31" fill="#F97316"/>
    <path d="M 225,1727 C 223,1730 223,1736 226,1743 C 231,1751 238,1755 245,1754 C 249,1753 251,1751 252,1748 L 245,1743 C 244,1745 242,1746 241,1746 C 237,1745 232,1740 231,1736 C 231,1735 233,1733 235,1732 L 229,1726 C 228,1726 226,1727 225,1727 Z"
          fill="#FFFFFF"/>
    <text x="572" y="1759" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="56" fill="#0D2B6B" letter-spacing="0.5">+91 85117 41151</text>
  </g>

  <!-- 3 Scannable QR Cards: WhatsApp + Google Maps + Instagram -->
  {qr_cards}

  <!-- Bottom Email & Social Strip -->
  <line x1="60" y1="2096" x2="1020" y2="2096" stroke="#FACC15" stroke-width="2" opacity="0.45"/>
  <text x="540" y="2132" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
        font-weight="700" font-size="22" fill="#E0F2FE" letter-spacing="0.2">
    hugsandgigglesahmd@gmail.com   •   @hugsandgiggleskasindra
  </text>
</svg>
"""


def build_html(svg_text: str, width_css: str, height_css: str, is_pdf: bool = False) -> str:
    page_css = "@page { size: 3.6in 7.2in; margin: 0; }" if is_pdf else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles 3x6 ft Standee</title>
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


def main():
    svg_text = build_svg()
    SVG_OUT.write_text(svg_text, encoding="utf-8")

    HTML_PREVIEW_OUT.write_text(build_html(svg_text, "1080px", "2160px", False), encoding="utf-8")
    HTML_PRINT_PDF_OUT.write_text(build_html(svg_text, "3.6in", "7.2in", True), encoding="utf-8")
    HTML_FULLSIZE_OUT.write_text(build_html(svg_text, "1800px", "3600px", False), encoding="utf-8")

    browser = find_browser()

    # 1. Crisp 1080 x 2160 Preview PNG
    subprocess.run([
        browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=1", "--window-size=1080,2160",
        "--virtual-time-budget=6000", f"--screenshot={PREVIEW_PNG_OUT}", HTML_PREVIEW_OUT.as_uri(),
    ], check=True)

    # 2. Vector Print PDF (1:10 scale -> 3.6 in x 7.2 in for 3 x 6 ft)
    if PDF_OUT.exists():
        PDF_OUT.unlink()
    subprocess.run([
        browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
        "--virtual-time-budget=6000", f"--print-to-pdf={PDF_OUT}", HTML_PRINT_PDF_OUT.as_uri(),
    ], check=True)

    # 3. Full-Size 150 DPI Print JPEG (5400 x 10800 px = 36 x 72 in @ 150 DPI)
    subprocess.run([
        browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=3", "--window-size=1800,3600",
        "--virtual-time-budget=8000", f"--screenshot={FULLSIZE_TMP_PNG}", HTML_FULLSIZE_OUT.as_uri(),
    ], check=True)
    im = Image.open(FULLSIZE_TMP_PNG).convert("RGB")
    im.save(FULLSIZE_JPG_OUT, "JPEG", quality=95, dpi=(150, 150))

    NOTE_OUT.write_text(
        "HUGS AND GIGGLES — 3 x 6 FT IRON FRAME / FLEX STANDEE PRINT GUIDE\n"
        "=====================================================================\n"
        "Exact Visible Size : 3 ft Horizontal (36 in) x 6 ft Vertical (72 in)\n"
        "Standee Type       : Iron Frame / Flex Standee (full edge-to-edge visible)\n\n"
        "FILES IN THIS FOLDER:\n"
        "1. Hugs_and_Giggles_Standee_3x6ft_PRINT_150DPI_FullSize.jpg\n"
        "   -> 5400 x 10800 px (36 x 72 in @ 150 DPI) — Direct 1:1 Flex Print File!\n"
        "2. Hugs_and_Giggles_Standee_3x6ft_PRINT_1to10.pdf\n"
        "   -> 3.6 x 7.2 in Vector PDF (1:10 Scale) — Import into CorelDRAW & scale 1000% (10x) to 36 x 72 in.\n"
        "3. Hugs_and_Giggles_Standee_3x6ft.svg\n"
        "   -> Editable Vector SVG file.\n"
        "4. Hugs_and_Giggles_Standee_3x6ft_PREVIEW.png\n"
        "   -> Screen / WhatsApp preview image.\n\n"
        "PRINTER INSTRUCTIONS:\n"
        "- Print on Star Flex / Matte Vinyl pasted on Iron Standee Frame (3 x 6 ft).\n"
        "- Safe content margin is already kept inside so frame edges/wrap will not cut text.\n"
        "- If importing PDF into CorelDRAW, choose 'Curves' for text if 'Inter' font is not installed on the printer PC.\n",
        encoding="utf-8",
    )

    for tmp in (HTML_PREVIEW_OUT, HTML_PRINT_PDF_OUT, HTML_FULLSIZE_OUT, FULLSIZE_TMP_PNG):
        if tmp.exists():
            tmp.unlink()

    print("Saved SVG:", SVG_OUT)
    print("Saved Preview PNG:", PREVIEW_PNG_OUT)
    print("Saved 1:10 Vector PDF:", PDF_OUT, PDF_OUT.stat().st_size, "bytes")
    print("Saved Full-Size 150 DPI Print JPG:", FULLSIZE_JPG_OUT, im.size)


if __name__ == "__main__":
    main()

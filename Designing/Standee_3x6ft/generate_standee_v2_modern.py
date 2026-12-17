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

SVG_OUT = BASE_DIR / "Hugs_and_Giggles_Standee_3x6ft_V2_Modern.svg"
HTML_PREVIEW_OUT = BASE_DIR / "_tmp_v2_preview.html"
HTML_PRINT_PDF_OUT = BASE_DIR / "_tmp_v2_print_pdf.html"
HTML_FULLSIZE_OUT = BASE_DIR / "_tmp_v2_fullsize.html"

PREVIEW_PNG_OUT = BASE_DIR / "Hugs_and_Giggles_Standee_3x6ft_V2_Modern_PREVIEW.png"
PDF_OUT = BASE_DIR / "Hugs_and_Giggles_Standee_3x6ft_V2_Modern_PRINT_1to10.pdf"
FULLSIZE_TMP_PNG = BASE_DIR / "_tmp_v2_fullsize.png"
FULLSIZE_JPG_OUT = BASE_DIR / "Hugs_and_Giggles_Standee_3x6ft_V2_Modern_PRINT_150DPI_FullSize.jpg"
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


def build_programme_stepper() -> str:
    items = [
        {
            "name": "Playgroup",
            "age": "2 – 3 Yrs",
            "tag": "Sensory Play",
            "bg": "#FACC15",
            "fg": "#0D2B6B",
            "pill_bg": "#0D2B6B",
            "pill_fg": "#FACC15",
            "icon": """
              <rect x="-12" y="-10" width="14" height="14" rx="3" fill="#F97316"/>
              <rect x="2" y="-4" width="14" height="14" rx="3" fill="#0D2B6B"/>
              <circle cx="-4" cy="10" r="6" fill="#16A34A"/>
            """,
        },
        {
            "name": "Nursery",
            "age": "3 – 4 Yrs",
            "tag": "ABC & Joy",
            "bg": "#0EA5E9",
            "fg": "#FFFFFF",
            "pill_bg": "#FFFFFF",
            "pill_fg": "#0369A1",
            "icon": """
              <rect x="-14" y="-12" width="28" height="22" rx="4" fill="#FFFFFF"/>
              <line x1="0" y1="-10" x2="0" y2="8" stroke="#0EA5E9" stroke-width="2.5"/>
              <line x1="-10" y1="-4" x2="-4" y2="-4" stroke="#F97316" stroke-width="2.5" stroke-linecap="round"/>
              <line x1="4" y1="-4" x2="10" y2="-4" stroke="#16A34A" stroke-width="2.5" stroke-linecap="round"/>
            """,
        },
        {
            "name": "Junior KG",
            "age": "4 – 5 Yrs",
            "tag": "Explore & Create",
            "bg": "#16A34A",
            "fg": "#FFFFFF",
            "pill_bg": "#FEF08A",
            "pill_fg": "#14532D",
            "icon": """
              <polygon points="0,-14 4,-4 15,-4 6,2 9,13 0,7 -9,13 -6,2 -15,-4 -4,-4" fill="#FACC15"/>
            """,
        },
        {
            "name": "Senior KG",
            "age": "5 – 6 Yrs",
            "tag": "School Ready",
            "bg": "#0D2B6B",
            "fg": "#FFFFFF",
            "pill_bg": "#FACC15",
            "pill_fg": "#0D2B6B",
            "icon": """
              <polygon points="0,-12 16,-4 0,4 -16,-4" fill="#FACC15"/>
              <path d="M-9,0 L-9,9 Q0,14 9,9 L9,0" fill="none" stroke="#FFFFFF" stroke-width="2.5"/>
            """,
        },
        {
            "name": "Day Care",
            "age": "2+ Yrs",
            "tag": "Full Day Care",
            "bg": "#F97316",
            "fg": "#FFFFFF",
            "pill_bg": "#FFFFFF",
            "pill_fg": "#C2410C",
            "icon": """
              <path d="M-13,2 L0,-11 L13,2 L13,12 L-13,12 Z" fill="#FFFFFF"/>
              <path d="M0,1 C-4,-3 -8,1 0,8 C8,1 4,-3 0,1 Z" fill="#F97316"/>
            """,
        },
    ]
    out = []
    # Dotted connector behind the 5 interactive milestone cards
    out.append(
        '<line x1="120" y1="1125" x2="960" y2="1125" stroke="#FFFFFF" '
        'stroke-width="6" stroke-dasharray="10 12" opacity="0.65"/>'
    )
    card_w = 190
    card_h = 160
    gap = 14
    x0 = (1080 - (5 * card_w + 4 * gap)) / 2.0
    y0 = 1044
    for i, item in enumerate(items):
        x = x0 + i * (card_w + gap)
        cx = x + card_w / 2.0
        out.append(f"""
        <g filter="url(#cardShadow)">
          <rect x="{x:.1f}" y="{y0}" width="{card_w}" height="{card_h}" rx="26"
                fill="{item['bg']}" stroke="#FFFFFF" stroke-width="4"/>
          <circle cx="{cx:.1f}" cy="{y0 + 34}" r="22" fill="#FFFFFF" opacity="0.24"/>
          <g transform="translate({cx:.1f}, {y0 + 34})">{item['icon']}</g>
          <text x="{cx:.1f}" y="{y0 + 82}" text-anchor="middle"
                font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="900"
                font-size="25" fill="{item['fg']}" letter-spacing="-0.4">{item['name']}</text>
          <rect x="{x + 26:.1f}" y="{y0 + 96}" width="{card_w - 52}" height="30" rx="15"
                fill="{item['pill_bg']}"/>
          <text x="{cx:.1f}" y="{y0 + 117}" text-anchor="middle"
                font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="900"
                font-size="16" fill="{item['pill_fg']}">{item['age']}</text>
          <text x="{cx:.1f}" y="{y0 + 145}" text-anchor="middle"
                font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="700"
                font-size="13.5" fill="{item['fg']}" opacity="0.92">{item['tag']}</text>
        </g>
        """)
    return "\n".join(out)


def build_bento_features() -> str:
    features = [
        {
            "title": ["Personal", "Attention"],
            "sub": "Small batch care for every child",
            "accent": "#F97316",
            "soft": "#FFEDD5",
            "icon": """
              <path d="M0,11 C-15,-1 -15,-13 -6,-13 C-2,-13 0,-9 0,-7 C0,-9 2,-13 6,-13 C15,-13 15,-1 0,11 Z" fill="#F97316"/>
            """,
        },
        {
            "title": ["Holistic Development", "Approach"],
            "sub": "Cognitive, social & motor growth",
            "accent": "#16A34A",
            "soft": "#DCFCE7",
            "icon": """
              <path d="M0,13 L0,-6" stroke="#15803D" stroke-width="3.5" stroke-linecap="round"/>
              <path d="M0,2 C-12,-4 -15,-13 -4,-13 C0,-13 0,-4 0,2 Z" fill="#22C55E"/>
              <path d="M0,-2 C12,-8 15,-17 4,-17 C0,-17 0,-8 0,-2 Z" fill="#16A34A"/>
            """,
        },
        {
            "title": ["Safe & Hygienic", "Atmosphere"],
            "sub": "Sanitized, secure & child-friendly",
            "accent": "#0EA5E9",
            "soft": "#E0F2FE",
            "icon": """
              <path d="M0,-14 L12,-9 L12,1 C12,9 0,15 0,15 C0,15 -12,9 -12,1 L-12,-9 Z" fill="#0EA5E9"/>
              <path d="M-5,0 L-1,4 L6,-4" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
            """,
        },
        {
            "title": ["Expert Educators", "Teaching"],
            "sub": "Trained, warm & certified mentors",
            "accent": "#EC4899",
            "soft": "#FCE7F3",
            "icon": """
              <polygon points="0,-14 16,-6 0,2 -16,-6" fill="#EC4899"/>
              <path d="M-9,-1 L-9,8 Q0,14 9,8 L9,-1" fill="none" stroke="#BE185D" stroke-width="2.8"/>
              <line x1="14" y1="-5" x2="14" y2="7" stroke="#F59E0B" stroke-width="2.5" stroke-linecap="round"/>
            """,
        },
        {
            "title": ["Child-Based Kiducation", "Philosophy"],
            "sub": "Joyful pace led by curiosity",
            "accent": "#8B5CF6",
            "soft": "#EDE9FE",
            "icon": """
              <circle cx="0" cy="-3" r="10" fill="#8B5CF6"/>
              <rect x="-5" y="7" width="10" height="6" rx="2" fill="#FACC15"/>
              <path d="M-4,-4 L4,-4 M0,-8 L0,0" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round"/>
            """,
        },
        {
            "title": ["Activity-Rich", "Curriculum"],
            "sub": "Art, music, stories & hands-on fun",
            "accent": "#EAB308",
            "soft": "#FEF9C3",
            "icon": """
              <circle cx="0" cy="0" r="13" fill="#FACC15"/>
              <circle cx="-5" cy="-4" r="2.6" fill="#EF4444"/>
              <circle cx="5" cy="-4" r="2.6" fill="#0EA5E9"/>
              <circle cx="-4" cy="5" r="2.6" fill="#16A34A"/>
              <circle cx="5" cy="5" r="2.6" fill="#8B5CF6"/>
            """,
        },
    ]

    out = []
    col_w = 486
    row_h = 104
    col_gap = 24
    row_gap = 14
    x0 = (1080 - (2 * col_w + col_gap)) / 2.0
    y0 = 1280

    for idx, f in enumerate(features):
        col = idx % 2
        row = idx // 2
        x = x0 + col * (col_w + col_gap)
        y = y0 + row * (row_h + row_gap)
        title_str = " ".join(f["title"])
        fs = 21 if len(title_str) < 28 else 18.5
        out.append(f"""
        <g filter="url(#pillShadow)">
          <rect x="{x:.1f}" y="{y:.1f}" width="{col_w}" height="{row_h}" rx="22"
                fill="#FFFFFF" stroke="{f['accent']}" stroke-width="3"/>
          <rect x="{x:.1f}" y="{y:.1f}" width="14" height="{row_h}" rx="7" fill="{f['accent']}"/>
          <rect x="{x + 7:.1f}" y="{y:.1f}" width="9" height="{row_h}" fill="{f['accent']}"/>
          <circle cx="{x + 56:.1f}" cy="{y + row_h/2:.1f}" r="30" fill="{f['soft']}"/>
          <g transform="translate({x + 56:.1f}, {y + row_h/2:.1f}) scale(1.15)">{f['icon']}</g>
          <text x="{x + 102:.1f}" y="{y + 46:.1f}" font-family="Inter, Segoe UI, Arial, sans-serif"
                font-weight="900" font-size="{fs}" fill="#0D2B6B" letter-spacing="-0.3">{title_str}</text>
          <text x="{x + 102:.1f}" y="{y + 76:.1f}" font-family="Inter, Segoe UI, Arial, sans-serif"
                font-weight="600" font-size="16" fill="#475569">{f['sub']}</text>
        </g>
        """)
    return "\n".join(out)


def build_trust_chips() -> str:
    chips = [
        ("Safe 2nd Floor Campus", "#1D4ED8"),
        ("CCTV Surveillance", "#15803D"),
        ("NEP 2020 Play-Way", "#B45309"),
        ("AC Classrooms", "#0369A1"),
        ("Caring Educators", "#BE185D"),
    ]
    widths = [230, 194, 200, 174, 186]
    gap = 8
    total_w = sum(widths) + gap * (len(widths) - 1)
    x = (1080 - total_w) / 2.0
    y = 1632
    h = 48
    out = []
    for (label, dot), w in zip(chips, widths):
        out.append(f"""
        <g filter="url(#pillShadow)">
          <rect x="{x:.1f}" y="{y}" width="{w}" height="{h}" rx="24" fill="#FFFFFF" stroke="{dot}" stroke-width="2.2"/>
          <circle cx="{x + 20:.1f}" cy="{y + h/2:.1f}" r="6.5" fill="{dot}"/>
          <text x="{x + 33:.1f}" y="{y + 30}" font-family="Inter, Segoe UI, Arial, sans-serif"
                font-weight="800" font-size="15.5" fill="#0D2B6B" letter-spacing="-0.2">{label}</text>
        </g>
        """)
        x += w + gap
    return "\n".join(out)


def build_qr_cards() -> str:
    cards = [
        {
            "x": 46,
            "url": WA_URL,
            "badge_bg": "#16A34A",
            "title": "WHATSAPP ENQUIRY",
            "sub": "Scan to Chat Now",
        },
        {
            "x": 394,
            "url": MAPS_URL,
            "badge_bg": "#0EA5E9",
            "title": "GOOGLE MAPS",
            "sub": "Scan for Directions",
        },
        {
            "x": 742,
            "url": IG_URL,
            "badge_bg": "#F97316",
            "title": "INSTAGRAM",
            "sub": "@hugsandgiggleskasindra",
        },
    ]
    out = []
    card_w = 292
    card_h = 200
    card_y = 1924
    qr_size = 118
    for c in cards:
        cx = c["x"]
        qx = cx + (card_w - qr_size) / 2.0
        qy = card_y + 10
        qr_rects = build_qr_rects(c["url"], qx, qy, qr_size, "#0D2B6B")
        out.append(f"""
        <g filter="url(#cardShadow)">
          <rect x="{cx}" y="{card_y}" width="{card_w}" height="{card_h}" rx="22"
                fill="#FFFFFF" stroke="#FACC15" stroke-width="3.5"/>
          <rect x="{qx - 5:.1f}" y="{qy - 5:.1f}" width="{qr_size + 10}" height="{qr_size + 10}" rx="10" fill="#FFFFFF"/>
          {qr_rects}
          <rect x="{cx + 16}" y="{card_y + 138}" width="{card_w - 32}" height="30" rx="15" fill="{c['badge_bg']}"/>
          <text x="{cx + card_w/2:.1f}" y="{card_y + 158}" text-anchor="middle"
                font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="900"
                font-size="15" fill="#FFFFFF" letter-spacing="0.4">{c['title']}</text>
          <text x="{cx + card_w/2:.1f}" y="{card_y + 187}" text-anchor="middle"
                font-family="Inter, Segoe UI, Arial, sans-serif" font-weight="700"
                font-size="13.5" fill="#0D2B6B">{c['sub']}</text>
        </g>
        """)
    return "\n".join(out)


def build_svg() -> str:
    logo_top_uri = b64_uri(ASSETS_BOARD / "logo_top_noR.png")
    sub1_uri = b64_uri(ASSETS_BANNER / "logo_sub1.png")
    sub2_uri = b64_uri(ASSETS_BANNER / "logo_sub2.png")
    boy_uri = b64_uri(ASSETS_KIT / "orig_boy_clean.png")
    girl_uri = b64_uri(ASSETS_KIT / "orig_girl_clean.png")
    playhouse_uri = b64_uri(ASSETS_BOARD / "playhouse_slide.png")

    stepper = build_programme_stepper()
    bento = build_bento_features()
    trust_chips = build_trust_chips()
    qr_cards = build_qr_cards()

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 1080 2160" width="1080" height="2160">
  <defs>
    <!-- Modern Airy Editorial Sky-to-Cream-to-Sky Backdrop -->
    <linearGradient id="topBackdrop" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FEFCE8"/>
      <stop offset="22%" stop-color="#E0F2FE"/>
      <stop offset="68%" stop-color="#7DD3FC"/>
      <stop offset="100%" stop-color="#38BDF8"/>
    </linearGradient>

    <radialGradient id="logoAura" cx="50%" cy="45%" r="52%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.98"/>
      <stop offset="65%" stop-color="#FEFCE8" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#E0F2FE" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="bentoSurface" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#F0F9FF"/>
      <stop offset="100%" stop-color="#E0F2FE"/>
    </linearGradient>

    <linearGradient id="meadowGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#4ADE80"/>
      <stop offset="48%" stop-color="#22C55E"/>
      <stop offset="100%" stop-color="#15803D"/>
    </linearGradient>

    <filter id="cardShadow" x="-12%" y="-12%" width="124%" height="128%">
      <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#0D2B6B" flood-opacity="0.18"/>
    </filter>

    <filter id="pillShadow" x="-10%" y="-10%" width="120%" height="126%">
      <feDropShadow dx="0" dy="3" stdDeviation="4.5" flood-color="#0D2B6B" flood-opacity="0.12"/>
    </filter>

    <filter id="heroShadow" x="-12%" y="-12%" width="124%" height="128%">
      <feDropShadow dx="0" dy="10" stdDeviation="9" flood-color="#064E3B" flood-opacity="0.24"/>
    </filter>

    <filter id="logoGlow" x="-8%" y="-8%" width="116%" height="116%">
      <feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="#FFFFFF" flood-opacity="0.9"/>
    </filter>
  </defs>

  <!-- 1. TOP HALF BACKDROP (Light Cream-to-Sky Editorial Sweep) -->
  <rect x="0" y="0" width="1080" height="1260" fill="url(#topBackdrop)"/>
  <!-- Bottom Bento Backdrop (Clean Light Sky) -->
  <rect x="0" y="1200" width="1080" height="580" fill="url(#bentoSurface)"/>

  <!-- Playful Subtle Geometric Sunburst & Floating Shapes -->
  <ellipse cx="540" cy="145" rx="520" ry="175" fill="url(#logoAura)"/>
  <circle cx="96" cy="94" r="24" fill="#FACC15" opacity="0.35"/>
  <circle cx="984" cy="108" r="28" fill="#F97316" opacity="0.20"/>
  <circle cx="110" cy="368" r="14" fill="#0EA5E9" opacity="0.28"/>
  <circle cx="965" cy="346" r="16" fill="#16A34A" opacity="0.25"/>
  <polygon points="84,230 90,244 105,244 93,253 97,267 84,259 71,267 75,253 63,244 78,244" fill="#FACC15" opacity="0.7"/>
  <polygon points="996,220 1002,234 1017,234 1005,243 1009,257 996,249 983,257 987,243 975,234 990,234" fill="#F97316" opacity="0.55"/>

  <!-- Soft Fluffy Background Clouds -->
  <g fill="#FFFFFF" opacity="0.48">
    <ellipse cx="145" cy="490" rx="130" ry="42"/>
    <ellipse cx="220" cy="482" rx="82" ry="34"/>
    <ellipse cx="920" cy="475" rx="135" ry="44"/>
    <ellipse cx="838" cy="486" rx="85" ry="34"/>
  </g>

  <!-- 2. TRANSPARENT OFFICIAL LOGO (NO BORDER / NO BOX!) -->
  <g filter="url(#logoGlow)">
    <image href="{logo_top_uri}" x="150" y="28" width="780" height="172" preserveAspectRatio="xMidYMid meet"/>
  </g>
  <image href="{sub1_uri}" x="206" y="208" width="302" height="50" preserveAspectRatio="xMidYMid meet"/>
  <image href="{sub2_uri}" x="520" y="208" width="362" height="50" preserveAspectRatio="xMidYMid meet"/>

  <!-- Motto Strip cleanly centered below transparent logo -->
  <g transform="translate(540, 286)">
    <line x1="-355" y1="-6" x2="-225" y2="-6" stroke="#F97316" stroke-width="3.5" stroke-linecap="round" opacity="0.75"/>
    <line x1="225" y1="-6" x2="355" y2="-6" stroke="#F97316" stroke-width="3.5" stroke-linecap="round" opacity="0.75"/>
    <text x="0" y="2" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="27" fill="#0D2B6B" letter-spacing="0.8">
      Play <tspan fill="#F97316">•</tspan> Learn <tspan fill="#F97316">•</tspan> Explore <tspan fill="#F97316">•</tspan> Grow
    </text>
  </g>

  <!-- 3. OVERSIZED MODERN 3D DISPLAY HEADLINE ("ADMISSION OPEN" — No Year, No Offer) -->
  <!-- Angled Playful Sticker Badges -->
  <g transform="translate(215, 344) rotate(-3.5)" filter="url(#pillShadow)">
    <rect x="-148" y="-22" width="296" height="44" rx="22" fill="#F97316" stroke="#FFFFFF" stroke-width="3"/>
    <text x="0" y="7" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="18.5" fill="#FFFFFF" letter-spacing="1.0">COME VISIT &amp; EXPLORE!</text>
  </g>
  <g transform="translate(865, 344) rotate(3)" filter="url(#pillShadow)">
    <rect x="-148" y="-22" width="296" height="44" rx="22" fill="#16A34A" stroke="#FFFFFF" stroke-width="3"/>
    <text x="0" y="7" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="18.5" fill="#FFFFFF" letter-spacing="1.0">NEP 2020 PLAY-WAY</text>
  </g>

  <!-- Giant Layered "ADMISSION OPEN" Display Title -->
  <text x="540" y="472" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
        font-weight="900" font-size="108" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="16"
        stroke-linejoin="round" letter-spacing="-2.5">ADMISSION OPEN</text>
  <text x="540" y="472" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
        font-weight="900" font-size="108" fill="#0D2B6B" letter-spacing="-2.5">ADMISSION OPEN</text>
  <!-- Energetic Orange Accent Swoosh Underline -->
  <path d="M 160,494 Q 540,478 920,494" fill="none" stroke="#F97316" stroke-width="9" stroke-linecap="round"/>

  <!-- 4. INTERACTIVE HERO SCENE: 3D PLAYHOUSE + BOY & GIRL + SPEECH BUBBLES -->
  <!-- Rolling Green Meadow Hills -->
  <path d="M 0,886 Q 270,818 560,882 T 1080,858 L 1080,1225 L 0,1225 Z" fill="#86EFAC" opacity="0.72"/>
  <path d="M 0,916 Q 300,846 600,906 T 1080,882 L 1080,1225 L 0,1225 Z" fill="url(#meadowGrad)"/>

  <!-- Dotted Paper-Plane Trail in Sky -->
  <path d="M 278,560 Q 340,510 412,534" fill="none" stroke="#FFFFFF" stroke-width="3.5" stroke-dasharray="6 7" stroke-linecap="round"/>
  <polygon points="418,534 402,526 406,536 401,543" fill="#FFFFFF"/>

  <!-- 3D Playhouse & Slide Centerpiece -->
  <ellipse cx="540" cy="918" rx="205" ry="22" fill="#15803D" opacity="0.28"/>
  <g filter="url(#heroShadow)">
    <image href="{playhouse_uri}" x="310" y="514" width="460" height="414" preserveAspectRatio="xMidYMid meet"/>
  </g>

  <!-- Interactive Speech Bubbles above Boy & Girl -->
  <g transform="translate(178, 542) rotate(-3)" filter="url(#pillShadow)">
    <rect x="-132" y="-26" width="264" height="50" rx="25" fill="#FFFFFF" stroke="#0EA5E9" stroke-width="3.5"/>
    <polygon points="18,22 36,38 42,22" fill="#FFFFFF" stroke="#0EA5E9" stroke-width="3" stroke-linejoin="round"/>
    <rect x="14" y="16" width="32" height="10" fill="#FFFFFF"/>
    <text x="0" y="6" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="19" fill="#0D2B6B">Come Play &amp; Learn!</text>
  </g>

  <g transform="translate(900, 540) rotate(3)" filter="url(#pillShadow)">
    <rect x="-130" y="-26" width="260" height="50" rx="25" fill="#FEF08A" stroke="#F97316" stroke-width="3.5"/>
    <polygon points="-38,22 -32,38 -14,22" fill="#FEF08A" stroke="#F97316" stroke-width="3" stroke-linejoin="round"/>
    <rect x="-42" y="16" width="32" height="10" fill="#FEF08A"/>
    <text x="0" y="6" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="19" fill="#0D2B6B">Ages 2 – 6 Years!</text>
  </g>

  <!-- Official Standard Boy & Girl Mascots Flanking the Playhouse -->
  <ellipse cx="182" cy="942" rx="112" ry="15" fill="#14532D" opacity="0.28"/>
  <ellipse cx="904" cy="940" rx="112" ry="15" fill="#14532D" opacity="0.28"/>
  <g filter="url(#heroShadow)">
    <image href="{boy_uri}" x="30" y="582" width="295" height="372" preserveAspectRatio="xMidYMid meet"/>
    <image href="{girl_uri}" x="755" y="578" width="295" height="372" preserveAspectRatio="xMidYMid meet"/>
  </g>

  <!-- 5. INTERACTIVE MILESTONE PATH: "FIND YOUR CHILD'S CLASS" -->
  <g filter="url(#pillShadow)">
    <rect x="215" y="968" width="650" height="52" rx="26" fill="#0D2B6B" stroke="#FACC15" stroke-width="3.5"/>
    <text x="540" y="1001" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="22" fill="#FFFFFF" letter-spacing="1.0">
      FIND YOUR CHILD'S CLASS  <tspan fill="#FACC15">•</tspan>  OUR PROGRAMMES
    </text>
  </g>

  {stepper}

  <!-- Curve Transition from Green Meadow into Clean Light Bento Surface -->
  <path d="M 0,1218 Q 540,1248 1080,1218 L 1080,1260 L 0,1260 Z" fill="url(#bentoSurface)"/>

  <!-- 6. MODERN BENTO FEATURE GRID (6 CORE PILLARS) -->
  <text x="540" y="1262" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
        font-weight="900" font-size="23" fill="#0D2B6B" letter-spacing="1.4">
    WHY PARENTS LOVE HUGS AND GIGGLES
  </text>

  {bento}

  <!-- 5 Campus Trust Micro-Chips -->
  {trust_chips}

  <!-- 7. SPLIT TIMINGS BAR (SCHOOL & DAY CARE) -->
  <g filter="url(#pillShadow)">
    <rect x="42" y="1696" width="486" height="72" rx="20" fill="#FFFFFF" stroke="#F97316" stroke-width="3.5"/>
    <circle cx="86" cy="1732" r="22" fill="#FFEDD5"/>
    <circle cx="86" cy="1732" r="11" fill="none" stroke="#F97316" stroke-width="3"/>
    <polyline points="86,1725 86,1732 91,1735" fill="none" stroke="#F97316" stroke-width="2.6" stroke-linecap="round"/>
    <text x="122" y="1723" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="800" font-size="15.5" fill="#F97316" letter-spacing="0.8">SCHOOL TIMINGS</text>
    <text x="122" y="1754" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="26" fill="#0D2B6B" letter-spacing="-0.4">8:30 AM – 12:30 PM</text>

    <rect x="552" y="1696" width="486" height="72" rx="20" fill="#FFFFFF" stroke="#16A34A" stroke-width="3.5"/>
    <circle cx="596" cy="1732" r="22" fill="#DCFCE7"/>
    <path d="M 585,1733 L 596,1722 L 607,1733 L 607,1743 L 585,1743 Z" fill="none" stroke="#16A34A" stroke-width="2.8" stroke-linejoin="round"/>
    <text x="632" y="1723" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="800" font-size="15.5" fill="#16A34A" letter-spacing="0.8">DAY CARE TIMINGS</text>
    <text x="632" y="1754" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="26" fill="#0D2B6B" letter-spacing="-0.4">8:30 AM – 6:30 PM</text>
  </g>

  <!-- 8. INTERACTIVE ROYAL NAVY "SCAN & CONNECT" ACTION HUB -->
  <path d="M 0,1784 Q 540,1758 1080,1784 L 1080,2160 L 0,2160 Z" fill="#FACC15"/>
  <path d="M 0,1794 Q 540,1768 1080,1794 L 1080,2160 L 0,2160 Z" fill="#F97316"/>
  <path d="M 0,1802 Q 540,1776 1080,1802 L 1080,2160 L 0,2160 Z" fill="#0D2B6B"/>

  <!-- Phone Pill (Left) + Campus Address (Right) -->
  <g filter="url(#cardShadow)">
    <rect x="44" y="1814" width="430" height="72" rx="36" fill="#FFFFFF" stroke="#FACC15" stroke-width="4"/>
    <circle cx="84" cy="1850" r="24" fill="#F97316"/>
    <path d="M 75,1840 C 73,1842 73,1847 76,1853 C 80,1859 85,1862 91,1861 C 94,1860 96,1858 97,1856 L 91,1852 C 90,1854 88,1855 87,1855 C 84,1854 80,1850 79,1847 C 79,1846 81,1844 83,1843 L 78,1839 C 77,1839 76,1840 75,1840 Z"
          fill="#FFFFFF"/>
    <text x="275" y="1863" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="37" fill="#0D2B6B" letter-spacing="0.2">+91 85117 41151</text>
  </g>

  <g transform="translate(502, 1838)">
    <circle cx="14" cy="12" r="18" fill="#FACC15"/>
    <path d="M 14,2 C 8,2 4,7 4,12 C 4,18 14,24 14,24 C 14,24 24,18 24,12 C 24,7 20,2 14,2 Z" fill="#0D2B6B"/>
    <circle cx="14" cy="11" r="3.5" fill="#FACC15"/>
    <text x="44" y="8" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="900" font-size="23" fill="#FACC15">Hall 2, 2nd Floor, Parthvi Prime,</text>
    <text x="44" y="37" font-family="Inter, Segoe UI, Arial, sans-serif"
          font-weight="700" font-size="20" fill="#FFFFFF">Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</text>
  </g>

  <!-- Interactive Scan Prompt Pill -->
  <rect x="275" y="1890" width="530" height="28" rx="14" fill="#1E40AF" stroke="#FACC15" stroke-width="1.5"/>
  <text x="540" y="1909" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
        font-weight="800" font-size="14" fill="#FEF08A" letter-spacing="1.2">
    SCAN ANY QR CODE WITH YOUR CAMERA TO CONNECT
  </text>

  <!-- 3 Interactive QR Cards -->
  {qr_cards}

  <!-- Bottom Email & Social Strip -->
  <text x="540" y="2146" text-anchor="middle" font-family="Inter, Segoe UI, Arial, sans-serif"
        font-weight="700" font-size="18.5" fill="#BAE6FD" letter-spacing="0.3">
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
<title>Hugs and Giggles 3x6 ft Standee V2 Modern</title>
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

    for tmp in (HTML_PREVIEW_OUT, HTML_PRINT_PDF_OUT, HTML_FULLSIZE_OUT, FULLSIZE_TMP_PNG):
        if tmp.exists():
            tmp.unlink()

    print("Saved V2 SVG:", SVG_OUT)
    print("Saved V2 Preview PNG:", PREVIEW_PNG_OUT)
    print("Saved V2 1:10 Vector PDF:", PDF_OUT, PDF_OUT.stat().st_size, "bytes")
    print("Saved V2 Full-Size 150 DPI Print JPG:", FULLSIZE_JPG_OUT, im.size)


if __name__ == "__main__":
    main()

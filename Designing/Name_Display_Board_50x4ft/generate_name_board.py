import base64
import os
import re
import subprocess
from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
FASCIA_ASSETS = BASE_DIR.parent / "Fascia_Banner_55x9ft" / "assets"

SVG_OUT = BASE_DIR / "Hugs_and_Giggles_Name_Board_50x4ft.svg"
SVG_COREL_OUT = BASE_DIR / "Hugs_and_Giggles_Name_Board_50x4ft_COREL_SAFE.svg"
HTML_OUT = BASE_DIR / "preview.html"
HTML_PRINT_OUT = BASE_DIR / "_tmp_print.html"
HTML_300_OUT = BASE_DIR / "_tmp_300dpi.html"
PDF_OUT = BASE_DIR / "Hugs_and_Giggles_Name_Board_50x4ft_PRINT_1to10.pdf"
PNG_TMP = BASE_DIR / "_tmp_preview.png"
PNG_300_TMP = BASE_DIR / "_tmp_300dpi.png"
JPG_OUT = BASE_DIR / "Hugs_and_Giggles_Name_Board_50x4ft_PREVIEW.jpg"
JPG_300_OUT = BASE_DIR / "Hugs_and_Giggles_Name_Board_50x4ft_PRINT_300DPI.jpg"


def b64_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_picket_fence(x_start: int, count: int, y_base: int = 344) -> str:
    posts = []
    for i in range(count):
        px = x_start + i * 28
        posts.append(
            f'<path d="M{px},{y_base} L{px},{y_base-46} L{px+9},{y_base-58} L{px+18},{y_base-46} L{px+18},{y_base} Z" '
            f'fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>'
        )
    rail_w = count * 28
    rails = (
        f'<rect x="{x_start - 6}" y="{y_base - 38}" width="{rail_w}" height="8" rx="3" fill="#E2E8F0"/>'
        f'<rect x="{x_start - 6}" y="{y_base - 16}" width="{rail_w}" height="8" rx="3" fill="#E2E8F0"/>'
    )
    return rails + "".join(posts)


def build_svg() -> str:
    playhouse_uri = b64_uri(ASSETS_DIR / "playhouse_slide.png")
    hg_uri = b64_uri(ASSETS_DIR / "logo_hg.png")
    hugsand_uri = b64_uri(ASSETS_DIR / "logo_hugsand_straight.png")
    giggles_uri = b64_uri(ASSETS_DIR / "logo_giggles_noR.png")
    boy_uri = b64_uri(FASCIA_ASSETS / "orig_boy.png")
    girl_uri = b64_uri(FASCIA_ASSETS / "orig_girl.png")

    fence_left = build_picket_fence(415, 23, y_base=344)
    fence_right = build_picket_fence(3760, 18, y_base=344)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 5000 400" width="60in" height="4.8in">
  <defs>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#60A5FA" stop-opacity="0.65"/>
      <stop offset="55%" stop-color="#BAE6FD" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#FFFFFF"/>
    </linearGradient>
    <radialGradient id="centerGlow" cx="44%" cy="46%" r="42%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.98"/>
      <stop offset="68%" stop-color="#FEFCE8" stop-opacity="0.76"/>
      <stop offset="100%" stop-color="#E0F2FE" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="grassBack" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#A3E635"/>
      <stop offset="100%" stop-color="#4ADE80"/>
    </linearGradient>
    <linearGradient id="grassFront" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#4ADE80"/>
      <stop offset="45%" stop-color="#22C55E"/>
      <stop offset="100%" stop-color="#15803D"/>
    </linearGradient>
    <linearGradient id="orangeBarGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FB923C"/>
      <stop offset="100%" stop-color="#EA580C"/>
    </linearGradient>
    <linearGradient id="navyTextGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1E3A8A"/>
      <stop offset="55%" stop-color="#0D2B6B"/>
      <stop offset="100%" stop-color="#06163D"/>
    </linearGradient>
    <linearGradient id="orangeTextGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FB923C"/>
      <stop offset="55%" stop-color="#F97316"/>
      <stop offset="100%" stop-color="#C2410C"/>
    </linearGradient>
    <filter id="softShadow" x="-10%" y="-10%" width="120%" height="130%">
      <feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="#0D2B6B" flood-opacity="0.18"/>
    </filter>
    <filter id="whiteSticker" x="-8%" y="-12%" width="116%" height="128%">
      <feMorphology in="SourceAlpha" result="DILATED" operator="dilate" radius="8"/>
      <feFlood flood-color="#FFFFFF" flood-opacity="1" result="WHITE"/>
      <feComposite in="WHITE" in2="DILATED" operator="in" result="OUTLINE"/>
      <feDropShadow in="OUTLINE" dx="0" dy="4" stdDeviation="6" flood-color="#0D2B6B" flood-opacity="0.22" result="SHADOW"/>
      <feMerge>
        <feMergeNode in="SHADOW"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <!-- 1. SKY BACKGROUND -->
  <rect x="0" y="0" width="5000" height="360" fill="#E0F2FE"/>
  <rect x="0" y="0" width="5000" height="360" fill="url(#skyGrad)"/>
  <ellipse cx="2150" cy="185" rx="1850" ry="185" fill="url(#centerGlow)"/>

  <!-- Puffy Clouds -->
  <g fill="#FFFFFF" opacity="0.94">
    <path d="M515,58 Q517,36 541,36 Q555,18 581,24 Q605,14 627,30 Q649,32 651,52 Q665,58 661,74 Q653,82 527,82 Q509,76 515,58 Z"/>
    <path d="M1850,42 Q1852,22 1874,22 Q1886,8 1910,14 Q1932,4 1952,20 Q1972,22 1974,40 Q1986,46 1982,60 Q1974,68 1860,68 Q1844,62 1850,42 Z"/>
  </g>

  <!-- 2. PICKET FENCE & GREEN MEADOW (NO ADDRESS) -->
  {fence_left}
  {fence_right}
  <path d="M0,322 Q620,304 1250,324 T2500,326 T3750,320 T5000,318 L5000,400 L0,400 Z" fill="url(#grassBack)"/>
  <path d="M0,336 Q900,324 1850,338 T3700,334 T5000,332 L5000,400 L0,400 Z" fill="url(#grassFront)"/>

  <!-- 3. LEFT PLAYHOUSE + SLIDE WITH ORIGINAL BOY PLAYING -->
  <ellipse cx="230" cy="366" rx="205" ry="18" fill="#14532D" opacity="0.25"/>
  <image href="{playhouse_uri}" x="22" y="8" width="394" height="382" preserveAspectRatio="xMidYMid meet"/>
  <g transform="translate(328, 250) rotate(12)">
    <image href="{boy_uri}" x="-84" y="-95" width="168" height="190" preserveAspectRatio="xMidYMid meet"/>
  </g>

  <!-- Foreground Green Bushes (Corners) -->
  <g fill="#16A34A">
    <circle cx="22" cy="382" r="42"/><circle cx="72" cy="390" r="34"/><circle cx="118" cy="395" r="24"/>
    <circle cx="4978" cy="380" r="44"/><circle cx="4924" cy="390" r="34"/><circle cx="4875" cy="395" r="24"/>
  </g>
  <g fill="#4ADE80" opacity="0.7">
    <circle cx="16" cy="374" r="26"/><circle cx="66" cy="384" r="20"/>
    <circle cx="4982" cy="372" r="28"/><circle cx="4930" cy="384" r="22"/>
  </g>

  <!-- 4. MOTTO ON LEFT-CENTER SKY (Play • Learn • Explore • Grow) -->
  <g transform="translate(805, 134) rotate(-2.5)">
    <text x="0" y="-12" text-anchor="middle"
          font-family="Fredoka, Inter, Arial, sans-serif"
          font-weight="700" font-size="60" fill="#0D2B6B"
          stroke="#FFFFFF" stroke-width="10" paint-order="stroke" letter-spacing="0.5">Play • Learn •</text>
    <text x="8" y="50" text-anchor="middle"
          font-family="Fredoka, Inter, Arial, sans-serif"
          font-weight="700" font-size="64" fill="#F97316"
          stroke="#FFFFFF" stroke-width="10" paint-order="stroke" letter-spacing="0.5">Explore • Grow</text>
    <path d="M-230,72 Q8,56 245,74" stroke="#FACC15" stroke-width="9" stroke-linecap="round" fill="none"/>
  </g>

  <!-- 5. GIANT SINGLE-LINE OFFICIAL LOGO: H&G | Hugs and Giggles (EXACT OFFICIAL FONT, STRAIGHT, NO ®) -->
  <g filter="url(#whiteSticker)">
    <!-- Official H&G -->
    <image href="{hg_uri}" x="1180" y="16" width="280" height="224" preserveAspectRatio="xMidYMid meet"/>

    <!-- Navy Vertical Divider | -->
    <rect x="1484" y="42" width="13" height="166" rx="6.5" fill="#0D2B6B"/>

    <!-- Cheerful sparkles above Hugs & Giggles -->
    <g stroke-linecap="round" stroke-width="8">
      <line x1="1645" y1="36" x2="1628" y2="16" stroke="#F97316"/>
      <line x1="1675" y1="30" x2="1675" y2="8" stroke="#FACC15"/>
      <line x1="1705" y1="36" x2="1722" y2="16" stroke="#F97316"/>
      <line x1="2965" y1="38" x2="2948" y2="18" stroke="#16A34A"/>
      <line x1="2995" y1="32" x2="2995" y2="10" stroke="#FACC15"/>
      <line x1="3025" y1="38" x2="3042" y2="18" stroke="#16A34A"/>
    </g>

    <!-- Exact Official Glossy 3D "Hugs and" + "Giggles" aligned on ONE level horizontal line -->
    <image href="{hugsand_uri}" x="1522" y="26" width="800" height="197" preserveAspectRatio="xMidYMid meet"/>
    <image href="{giggles_uri}" x="2355" y="18" width="745" height="220" preserveAspectRatio="xMidYMid meet"/>
  </g>

  <!-- PRE-PRIMARY SCHOOL Wide White Pill (BIGGER FONT) -->
  <g filter="url(#softShadow)">
    <line x1="1165" y1="286" x2="1285" y2="286" stroke="#16A34A" stroke-width="10" stroke-linecap="round"/>
    <line x1="2995" y1="286" x2="3115" y2="286" stroke="#16A34A" stroke-width="10" stroke-linecap="round"/>
    <rect x="1305" y="248" width="1670" height="76" rx="38" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="5.5"/>
    <text x="2140" y="309" text-anchor="middle"
          font-family="Fredoka, Inter, Arial, sans-serif" font-weight="700" font-size="68" fill="#0D2B6B" letter-spacing="8">PRE-PRIMARY SCHOOL</text>
  </g>

  <!-- PLAYGROUP • NURSERY • JUNIOR KG • SENIOR KG Wide Orange Pill -->
  <g filter="url(#softShadow)">
    <rect x="1115" y="334" width="2050" height="56" rx="28" fill="url(#orangeBarGrad)" stroke="#FFFFFF" stroke-width="4.5"/>
    <text x="2140" y="376" text-anchor="middle"
          font-family="Inter, Fredoka, Arial, sans-serif" font-weight="800" font-size="41" fill="#FFFFFF" letter-spacing="2.5">
      PLAYGROUP   <tspan fill="#FACC15">•</tspan>   NURSERY   <tspan fill="#FACC15">•</tspan>   JUNIOR KG   <tspan fill="#FACC15">•</tspan>   SENIOR KG
    </text>
  </g>

  <!-- 6. RAINBOW + DAY CARE FACILITY DIRECTLY BELOW RAINBOW -->
  <g transform="translate(3560, 118)">
    <path d="M-205,0 A205,116 0 0,1 205,0" fill="none" stroke="#EF4444" stroke-width="14" stroke-linecap="round"/>
    <path d="M-191,0 A191,104 0 0,1 191,0" fill="none" stroke="#F97316" stroke-width="14" stroke-linecap="round"/>
    <path d="M-177,0 A177,92 0 0,1 177,0" fill="none" stroke="#FACC15" stroke-width="14" stroke-linecap="round"/>
    <path d="M-163,0 A163,80 0 0,1 163,0" fill="none" stroke="#22C55E" stroke-width="14" stroke-linecap="round"/>
    <path d="M-149,0 A149,68 0 0,1 149,0" fill="none" stroke="#0EA5E9" stroke-width="14" stroke-linecap="round"/>
    <path d="M-135,0 A135,56 0 0,1 135,0" fill="none" stroke="#8B5CF6" stroke-width="14" stroke-linecap="round"/>
    <g fill="#FFFFFF" filter="url(#softShadow)">
      <path d="M-245,6 Q-245,-16 -222,-16 Q-208,-32 -184,-26 Q-164,-36 -146,-20 Q-126,-18 -124,0 Q-112,6 -116,20 Q-124,28 -235,28 Q-252,22 -245,6 Z"/>
      <path d="M122,6 Q124,-16 148,-16 Q162,-32 186,-26 Q208,-36 226,-20 Q246,-18 248,0 Q260,6 256,20 Q248,28 134,28 Q116,22 122,6 Z"/>
    </g>
  </g>

  <!-- DAY CARE FACILITY Directly Below Rainbow -->
  <g filter="url(#softShadow)">
    <rect x="3230" y="156" width="660" height="170" rx="42" fill="#FFFFFF" stroke="#F97316" stroke-width="8"/>
    <rect x="3245" y="171" width="630" height="140" rx="30" fill="#0D2B6B"/>
    <text x="3560" y="234" text-anchor="middle"
          font-family="Fredoka, Inter, Arial, sans-serif" font-weight="700" font-size="60" fill="#FFFFFF" letter-spacing="2">DAY CARE</text>
    <text x="3560" y="294" text-anchor="middle"
          font-family="Fredoka, Inter, Arial, sans-serif" font-weight="700" font-size="60" fill="#FACC15" letter-spacing="2">FACILITY</text>
  </g>

  <!-- 7. TOP-RIGHT CONTACT PILL (Mo. 8511741151 BIGGER + EMAIL SAME TOTAL WIDTH) -->
  <g filter="url(#softShadow)">
    <g stroke="#F97316" stroke-width="5.5" stroke-linecap="round">
      <line x1="3980" y1="28" x2="3952" y2="16"/>
      <line x1="3972" y1="68" x2="3942" y2="68"/>
      <line x1="3980" y1="108" x2="3952" y2="120"/>
    </g>
    <rect x="3995" y="10" width="978" height="148" rx="44" fill="#FFFFFF" stroke="#F97316" stroke-width="6.5"/>
    <text x="4484" y="88" text-anchor="middle"
          font-family="Inter, Fredoka, Arial, sans-serif" font-weight="800" font-size="88" fill="#0D2B6B" letter-spacing="1.5">
      Mo. <tspan fill="#EA580C">8511741151</tspan>
    </text>
    <text x="4484" y="140" text-anchor="middle"
          font-family="Inter, Fredoka, Arial, sans-serif" font-weight="700" font-size="37" fill="#0D2B6B" letter-spacing="0.2">
      Email id : <tspan fill="#0284C7">hugsandgigglesahmd@gmail.com</tspan>
    </text>
  </g>

  <!-- 8. ORIGINAL BOY & GIRL MASCOTS ON RIGHT MEADOW -->
  <ellipse cx="4300" cy="378" rx="88" ry="11" fill="#14532D" opacity="0.28"/>
  <ellipse cx="4585" cy="378" rx="88" ry="11" fill="#14532D" opacity="0.28"/>
  <image href="{boy_uri}" x="4180" y="168" width="212" height="222" preserveAspectRatio="xMidYMid meet"/>
  <image href="{girl_uri}" x="4465" y="170" width="222" height="220" preserveAspectRatio="xMidYMid meet"/>
</svg>
"""


def build_html(svg_text: str, width_css: str = "5000px", height_css: str = "400px", is_pdf: bool = False) -> str:
    page_css = "@page { size: 60in 4.8in; margin: 0; }" if is_pdf else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles 50x4 ft Name Display Board</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@600;700&family=Inter:wght@600;700;800&display=swap" rel="stylesheet">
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

    clean = re.sub(r'\s*filter="url\(#[^"]+\)"', "", svg_text)
    clean = clean.replace('<image href="', '<image xlink:href="')
    SVG_COREL_OUT.write_text(clean, encoding="utf-8")

    HTML_OUT.write_text(build_html(svg_text, "5000px", "400px", False), encoding="utf-8")
    HTML_PRINT_OUT.write_text(build_html(svg_text, "60in", "4.8in", True), encoding="utf-8")
    HTML_300_OUT.write_text(build_html(svg_text, "6000px", "480px", False), encoding="utf-8")

    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome):
        chrome = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

    # 1. 5000x400 Preview JPEG
    subprocess.run([
        chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=1", "--window-size=5000,400",
        "--virtual-time-budget=6000", f"--screenshot={PNG_TMP}", HTML_OUT.as_uri(),
    ], check=True)
    im = Image.open(PNG_TMP).convert("RGB")
    im.save(JPG_OUT, "JPEG", quality=95, dpi=(100, 100))

    # 2. Vector Print PDF (1:10 scale -> 60 in x 4.8 in)
    if PDF_OUT.exists():
        PDF_OUT.unlink()
    subprocess.run([
        chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
        "--virtual-time-budget=6000", f"--print-to-pdf={PDF_OUT}", HTML_PRINT_OUT.as_uri(),
    ], check=True)

    # 3. 300 DPI Print JPEG at 1:10 scale (18000 x 1440 px = 60x4.8 in @ 300 DPI)
    subprocess.run([
        chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=3", "--window-size=6000,480",
        "--virtual-time-budget=6000", f"--screenshot={PNG_300_TMP}", HTML_300_OUT.as_uri(),
    ], check=True)
    im300 = Image.open(PNG_300_TMP).convert("RGB")
    im300.save(JPG_300_OUT, "JPEG", quality=96, dpi=(300, 300))

    for tmp in (PNG_TMP, PNG_300_TMP, HTML_PRINT_OUT, HTML_300_OUT):
        if tmp.exists():
            tmp.unlink()

    print("Saved Preview JPG:", JPG_OUT, im.size)
    print("Saved Vector PDF:", PDF_OUT, PDF_OUT.stat().st_size, "bytes")
    print("Saved 300 DPI Print JPG:", JPG_300_OUT, im300.size)


if __name__ == "__main__":
    main()

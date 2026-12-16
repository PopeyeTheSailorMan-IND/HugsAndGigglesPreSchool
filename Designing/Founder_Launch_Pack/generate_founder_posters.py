import base64
import threading
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from PIL import Image
from reportlab.graphics.barcode import qr
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR.parent.parent
ASSETS_BOARD = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets"
ASSETS_BANNER = WORKSPACE_DIR / "Designing" / "Fascia_Banner_55x9ft" / "assets"
HERO_CUTOUT_PATH = BASE_DIR / "assets" / "founder_harsha_hero.png"

WA_URL = (
    "https://wa.me/918511741151?text="
    "Hi%20Hugs%20and%20Giggles%2C%20I%20would%20like%20to%20enquire%20about%20Admissions."
)


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def build_qr_svg(url: str, size: int = 84) -> str:
    widget = qr.QrCodeWidget(url)
    widget.draw()
    modules = widget.qr.modules
    n = len(modules)
    cell = size / n
    rects = []
    for r, row in enumerate(modules):
        for c, val in enumerate(row):
            if val:
                x = c * cell
                y = r * cell
                rects.append(
                    f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell + 0.25:.2f}" height="{cell + 0.25:.2f}" fill="#000000"/>'
                )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="{size}" height="{size}" shape-rendering="crispEdges">'
        f'<rect width="{size}" height="{size}" fill="#FFFFFF"/>'
        f'{"".join(rects)}</svg>'
    )


def build_logo_pill(logo_top_uri: str, sub1_uri: str, sub2_uri: str, width_top: int = 166) -> str:
    w_sub1 = int(width_top * 0.77)
    w_sub2 = int(width_top * 0.83)
    return f"""
    <div class="brand-pill">
      <img src="{logo_top_uri}" alt="Hugs and Giggles" style="width:{width_top}px;height:auto;display:block;"/>
      <img src="{sub1_uri}" alt="Pre-Primary School" style="width:{w_sub1}px;height:auto;display:block;margin-top:2px;"/>
      <img src="{sub2_uri}" alt="Day Care Facility" style="width:{w_sub2}px;height:auto;display:block;margin-top:1px;"/>
    </div>
    """


SVG_GRAD = """<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/></svg>"""
SVG_TROPHY = """<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg>"""
SVG_SPARK = """<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.912 5.813a2 2 0 0 0 1.275 1.275L21 12l-5.813 1.912a2 2 0 0 0-1.275 1.275L12 21l-1.912-5.813a2 2 0 0 0-1.275-1.275L3 12l5.813-1.912a2 2 0 0 0 1.275-1.275L12 3Z"/></svg>"""


def build_ig_html(hero_uri: str, logo_top_uri: str, sub1_uri: str, sub2_uri: str, qr_svg: str) -> str:
    logo_pill = build_logo_pill(logo_top_uri, sub1_uri, sub2_uri, width_top=168)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Harsha Lakhani — Founder | Hugs and Giggles (Social IG 1080x1350)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
    background: #071947;
  }}

  .stage {{
    position: relative;
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    background:
      radial-gradient(circle at 80% 38%, rgba(254, 240, 138, 0.46) 0%, rgba(251, 146, 60, 0.30) 24%, rgba(56, 189, 248, 0.16) 44%, rgba(13, 43, 107, 0) 64%),
      radial-gradient(circle at 16% 18%, rgba(14, 165, 233, 0.36) 0%, rgba(14, 165, 233, 0) 46%),
      radial-gradient(circle at 86% 88%, rgba(249, 115, 22, 0.22) 0%, rgba(249, 115, 22, 0) 42%),
      linear-gradient(148deg, #071742 0%, #0D2B6B 48%, #16409E 100%);
  }}

  /* Playful subtle social bokeh & editorial watermark */
  .watermark {{
    position: absolute;
    top: 155px;
    left: -26px;
    font-size: 205px;
    font-weight: 900;
    letter-spacing: -8px;
    line-height: 0.88;
    color: rgba(255, 255, 255, 0.045);
    user-select: none;
    pointer-events: none;
    white-space: nowrap;
  }}

  .ring-deco {{
    position: absolute;
    top: 118px;
    right: -85px;
    width: 600px;
    height: 600px;
    border-radius: 50%;
    border: 2.5px dashed rgba(250, 204, 21, 0.36);
    pointer-events: none;
  }}
  .ring-deco-2 {{
    position: absolute;
    top: 168px;
    right: -35px;
    width: 500px;
    height: 500px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(254, 240, 138, 0.22) 0%, rgba(254, 240, 138, 0) 70%);
    pointer-events: none;
  }}

  /* Confetti dots */
  .dot {{ position: absolute; border-radius: 50%; pointer-events: none; }}
  .d1 {{ width: 16px; height: 16px; background: #FACC15; top: 215px; left: 530px; opacity: 0.9; }}
  .d2 {{ width: 12px; height: 12px; background: #F97316; top: 345px; right: 48px; opacity: 0.9; }}
  .d3 {{ width: 18px; height: 18px; background: #38BDF8; top: 700px; left: 490px; opacity: 0.75; }}
  .d4 {{ width: 10px; height: 10px; background: #4ADE80; top: 155px; left: 460px; opacity: 0.85; }}

  /* Floating Top Corners (Zero Header Bar!) */
  .brand-pill {{
    position: absolute;
    top: 28px;
    left: 32px;
    z-index: 20;
    background: rgba(255, 255, 255, 0.96);
    border-radius: 20px;
    padding: 10px 16px 9px 16px;
    display: flex;
    flex-direction: column;
    align-items: center;
    box-shadow: 0 14px 32px rgba(4, 14, 42, 0.34);
  }}

  .adm-sticker {{
    position: absolute;
    top: 34px;
    right: 32px;
    z-index: 20;
    background: linear-gradient(135deg, #FACC15 0%, #F59E0B 100%);
    color: #091B4C;
    padding: 12px 22px;
    border-radius: 18px;
    border: 3.5px solid #FFFFFF;
    box-shadow: 0 14px 28px rgba(4, 14, 42, 0.38);
    transform: rotate(3.2deg);
    text-align: center;
  }}
  .adm-sticker .big {{
    font-size: 24px;
    font-weight: 900;
    letter-spacing: -0.4px;
    line-height: 1;
  }}
  .adm-sticker .sm {{
    font-size: 11.5px;
    font-weight: 800;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-top: 3px;
    color: #0D2B6B;
  }}

  /* Dominant Full-Bleed Founder Hero (Right / Center-Right) */
  .hero-photo {{
    position: absolute;
    bottom: 92px;
    right: -12px;
    height: 1130px;
    width: auto;
    z-index: 5;
    object-fit: contain;
    filter: drop-shadow(-14px 10px 28px rgba(4, 14, 42, 0.48));
    pointer-events: none;
  }}

  /* Seamless dark-navy gradient fade over bottom of photo */
  .bottom-scrim {{
    position: absolute;
    left: 0; right: 0; bottom: 0;
    height: 540px;
    z-index: 8;
    background: linear-gradient(
      180deg,
      rgba(7, 25, 71, 0) 0%,
      rgba(7, 25, 71, 0.62) 38%,
      rgba(6, 20, 58, 0.94) 72%,
      rgba(5, 16, 48, 1) 100%
    );
    pointer-events: none;
  }}

  /* Left/Foreground Giant Typography */
  .typo-col {{
    position: absolute;
    top: 188px;
    left: 38px;
    width: 600px;
    z-index: 12;
  }}

  .eyebrow {{
    display: inline-block;
    background: #F97316;
    color: #FFFFFF;
    font-size: 13.5px;
    font-weight: 800;
    letter-spacing: 1.8px;
    text-transform: uppercase;
    padding: 7px 16px;
    border-radius: 999px;
    box-shadow: 0 8px 18px rgba(249, 115, 22, 0.36);
  }}

  .meet-word {{
    font-size: 32px;
    font-weight: 700;
    color: #BAE6FD;
    letter-spacing: -0.5px;
    margin-top: 14px;
    line-height: 1;
  }}

  .hero-name {{
    font-size: 86px;
    font-weight: 900;
    line-height: 0.94;
    letter-spacing: -3px;
    color: #FFFFFF;
    margin-top: 10px;
    text-shadow: 0 8px 24px rgba(4, 14, 42, 0.45);
  }}
  .hero-name .ln {{
    color: #FACC15;
    display: block;
  }}

  .role-line {{
    margin-top: 14px;
    font-size: 21px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -0.2px;
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  .role-line .dot-sep {{
    color: #F97316;
  }}
  .motto-sub {{
    margin-top: 5px;
    font-size: 15px;
    font-weight: 700;
    color: #FDBA74;
    letter-spacing: 0.8px;
  }}

  /* Playful Angled Floating Achievement Stickers (NO boxed grid!) */
  .stickers {{
    margin-top: 30px;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 14px;
  }}
  .stk {{
    display: inline-flex;
    align-items: center;
    gap: 12px;
    padding: 13px 20px;
    border-radius: 18px;
    border: 3px solid #FFFFFF;
    box-shadow: 0 14px 28px rgba(4, 14, 42, 0.42);
    max-width: 515px;
  }}
  .stk-ico {{
    width: 38px;
    height: 38px;
    border-radius: 11px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .stk-txt .t1 {{
    font-size: 20px;
    font-weight: 900;
    letter-spacing: -0.4px;
    line-height: 1.1;
  }}
  .stk-txt .t2 {{
    font-size: 13px;
    font-weight: 700;
    margin-top: 2px;
    opacity: 0.92;
  }}

  .s1 {{
    background: linear-gradient(135deg, #F97316 0%, #EA580C 100%);
    color: #FFFFFF;
    transform: rotate(-2.2deg);
  }}
  .s1 .stk-ico {{ background: rgba(255, 255, 255, 0.22); color: #FFFFFF; }}

  .s2 {{
    background: #FFFFFF;
    color: #0D2B6B;
    transform: rotate(1.8deg);
    margin-left: 16px;
  }}
  .s2 .stk-ico {{ background: #DBEAFE; color: #0D2B6B; }}
  .s2 .stk-txt .t2 {{ color: #475569; }}

  .s3 {{
    background: linear-gradient(135deg, #FACC15 0%, #FDE047 100%);
    color: #091B4C;
    transform: rotate(-1.6deg);
  }}
  .s3 .stk-ico {{ background: rgba(13, 43, 107, 0.12); color: #0D2B6B; }}
  .s3 .stk-txt .t2 {{ color: #1E3A8A; }}

  /* Clean Editorial Quote Floating Above Contact Strip (Zero Box!) */
  .vision-callout {{
    position: absolute;
    left: 38px;
    right: 38px;
    bottom: 146px;
    z-index: 14;
    display: flex;
    align-items: flex-start;
    gap: 14px;
  }}
  .q-bar {{
    width: 6px;
    align-self: stretch;
    border-radius: 6px;
    background: linear-gradient(180deg, #FACC15 0%, #F97316 100%);
    flex-shrink: 0;
  }}
  .q-copy {{
    font-size: 23px;
    font-weight: 600;
    line-height: 1.34;
    color: #F8FAFC;
    letter-spacing: -0.3px;
    text-shadow: 0 3px 12px rgba(4, 14, 42, 0.7);
  }}
  .q-copy strong {{
    color: #FACC15;
    font-weight: 800;
  }}

  /* Slim Compact Floating Contact Strip (Zero Heavy Corporate Footer!) */
  .float-strip {{
    position: absolute;
    left: 26px;
    right: 26px;
    bottom: 22px;
    z-index: 20;
    background: rgba(255, 255, 255, 0.97);
    border-radius: 22px;
    padding: 11px 16px 11px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    box-shadow: 0 18px 40px rgba(3, 10, 32, 0.52);
  }}
  .fs-left {{
    display: flex;
    flex-direction: column;
    gap: 5px;
  }}
  .fs-progs {{
    font-size: 13px;
    font-weight: 800;
    color: #0D2B6B;
    letter-spacing: 0.2px;
  }}
  .fs-progs span {{
    color: #F97316;
  }}
  .fs-mid {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .fs-phone {{
    background: #FACC15;
    color: #091B4C;
    font-size: 22px;
    font-weight: 900;
    letter-spacing: -0.3px;
    padding: 5px 15px;
    border-radius: 999px;
    white-space: nowrap;
  }}
  .fs-timings {{
    font-size: 12px;
    font-weight: 700;
    color: #475569;
    line-height: 1.3;
  }}
  .fs-addr {{
    font-size: 12.5px;
    font-weight: 700;
    color: #334155;
  }}
  .fs-qr {{
    display: flex;
    flex-direction: column;
    align-items: center;
    flex-shrink: 0;
    background: #FFFFFF;
    padding: 3px;
    border-radius: 10px;
  }}
  .fs-qr span {{
    font-size: 8.5px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: 0.6px;
    margin-top: 2px;
  }}
</style>
</head>
<body>
<div class="stage">
  <div class="watermark">FOUNDER</div>
  <div class="ring-deco"></div>
  <div class="ring-deco-2"></div>
  <span class="dot d1"></span>
  <span class="dot d2"></span>
  <span class="dot d3"></span>
  <span class="dot d4"></span>

  {logo_pill}

  <div class="adm-sticker">
    <div class="big">ADMISSION OPEN</div>
    <div class="sm">2027–28 • Kasindra</div>
  </div>

  <img class="hero-photo" src="{hero_uri}" alt="Harsha Lakhani, Founder"/>
  <div class="bottom-scrim"></div>

  <div class="typo-col">
    <div class="eyebrow">★ Meet The Visionary</div>
    <div class="meet-word">Bringing Proven Care to Kasindra</div>
    <h1 class="hero-name">
      HARSHA
      <span class="ln">LAKHANI</span>
    </h1>
    <div class="role-line">Founder <span class="dot-sep">•</span> Hugs and Giggles</div>
    <div class="motto-sub">Play • Learn • Explore • Grow</div>

    <div class="stickers">
      <div class="stk s1">
        <div class="stk-ico">{SVG_GRAD}</div>
        <div class="stk-txt">
          <div class="t1">M.Com., B.Ed. (Child Psychology)</div>
          <div class="t2">Deep insight into early learning &amp; child growth</div>
        </div>
      </div>

      <div class="stk s2">
        <div class="stk-ico">{SVG_TROPHY}</div>
        <div class="stk-txt">
          <div class="t1">Podar Jumbo Kids, Gota</div>
          <div class="t2">Successfully led &amp; ran pre-school for years</div>
        </div>
      </div>

      <div class="stk s3">
        <div class="stk-ico">{SVG_SPARK}</div>
        <div class="stk-txt">
          <div class="t1">Educator Since 2014 (12+ Yrs)</div>
          <div class="t2">Over a decade shaping confident young learners</div>
        </div>
      </div>
    </div>
  </div>

  <div class="vision-callout">
    <div class="q-bar"></div>
    <p class="q-copy">
      “Every child deserves the <strong>strongest foundation</strong> early—so learning tomorrow begins with confidence &amp; joy today.”
    </p>
  </div>

  <div class="float-strip">
    <div class="fs-left">
      <div class="fs-progs">Playgroup • Nursery • Junior KG • Senior KG • <span>Day Care Facility</span></div>
      <div class="fs-mid">
        <div class="fs-phone">✆ +91 85117 41151</div>
        <div class="fs-timings">School: 8:30 AM – 12:30 PM &nbsp;|&nbsp; Day Care: 8:30 AM – 6:30 PM</div>
      </div>
      <div class="fs-addr">Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</div>
    </div>
    <div class="fs-qr">
      {qr_svg}
      <span>WHATSAPP</span>
    </div>
  </div>
</div>
</body>
</html>"""


def build_status_html(hero_uri: str, logo_top_uri: str, sub1_uri: str, sub2_uri: str, qr_svg: str) -> str:
    logo_pill = build_logo_pill(logo_top_uri, sub1_uri, sub2_uri, width_top=188)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Harsha Lakhani — Founder | Hugs and Giggles (Status 1080x1920)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
    background: #071947;
  }}

  .stage {{
    position: relative;
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    background:
      radial-gradient(circle at 75% 44%, rgba(254, 240, 138, 0.44) 0%, rgba(251, 146, 60, 0.28) 25%, rgba(56, 189, 248, 0.16) 44%, rgba(13, 43, 107, 0) 64%),
      radial-gradient(circle at 18% 14%, rgba(14, 165, 233, 0.36) 0%, rgba(14, 165, 233, 0) 45%),
      linear-gradient(158deg, #071742 0%, #0D2B6B 46%, #16409E 100%);
  }}

  .watermark {{
    position: absolute;
    top: 230px;
    left: -30px;
    font-size: 245px;
    font-weight: 900;
    letter-spacing: -10px;
    line-height: 0.88;
    color: rgba(255, 255, 255, 0.045);
    user-select: none;
    pointer-events: none;
    white-space: nowrap;
  }}

  .ring-deco {{
    position: absolute;
    top: 410px;
    right: -95px;
    width: 720px;
    height: 720px;
    border-radius: 50%;
    border: 3px dashed rgba(250, 204, 21, 0.36);
    pointer-events: none;
  }}
  .ring-deco-2 {{
    position: absolute;
    top: 470px;
    right: -35px;
    width: 600px;
    height: 600px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(254, 240, 138, 0.22) 0%, rgba(254, 240, 138, 0) 70%);
    pointer-events: none;
  }}

  .dot {{ position: absolute; border-radius: 50%; pointer-events: none; }}
  .d1 {{ width: 18px; height: 18px; background: #FACC15; top: 310px; right: 78px; opacity: 0.9; }}
  .d2 {{ width: 14px; height: 14px; background: #F97316; top: 520px; left: 54px; opacity: 0.9; }}
  .d3 {{ width: 20px; height: 20px; background: #38BDF8; top: 820px; right: 42px; opacity: 0.78; }}

  /* Floating Top Corners (WhatsApp Status Safe Top Margin) */
  .brand-pill {{
    position: absolute;
    top: 64px;
    left: 34px;
    z-index: 20;
    background: rgba(255, 255, 255, 0.97);
    border-radius: 22px;
    padding: 11px 18px 10px 18px;
    display: flex;
    flex-direction: column;
    align-items: center;
    box-shadow: 0 14px 32px rgba(4, 14, 42, 0.36);
  }}

  .adm-sticker {{
    position: absolute;
    top: 72px;
    right: 34px;
    z-index: 20;
    background: linear-gradient(135deg, #FACC15 0%, #F59E0B 100%);
    color: #091B4C;
    padding: 14px 26px;
    border-radius: 20px;
    border: 3.5px solid #FFFFFF;
    box-shadow: 0 14px 28px rgba(4, 14, 42, 0.38);
    transform: rotate(3.2deg);
    text-align: center;
  }}
  .adm-sticker .big {{
    font-size: 28px;
    font-weight: 900;
    letter-spacing: -0.5px;
    line-height: 1;
  }}
  .adm-sticker .sm {{
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-top: 4px;
    color: #0D2B6B;
  }}

  /* Top Editorial Headline */
  .top-headline {{
    position: absolute;
    top: 215px;
    left: 38px;
    right: 38px;
    z-index: 12;
  }}
  .eyebrow {{
    display: inline-block;
    background: #F97316;
    color: #FFFFFF;
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 1.8px;
    text-transform: uppercase;
    padding: 8px 18px;
    border-radius: 999px;
    box-shadow: 0 8px 18px rgba(249, 115, 22, 0.36);
  }}
  .meet-word {{
    font-size: 32px;
    font-weight: 700;
    color: #BAE6FD;
    letter-spacing: -0.5px;
    margin-top: 14px;
    line-height: 1.05;
  }}
  .hero-name {{
    font-size: 92px;
    font-weight: 900;
    line-height: 0.93;
    letter-spacing: -3.2px;
    color: #FFFFFF;
    margin-top: 8px;
    text-shadow: 0 8px 24px rgba(4, 14, 42, 0.45);
  }}
  .hero-name .ln {{ color: #FACC15; display: block; }}
  .role-line {{
    margin-top: 14px;
    font-size: 23px;
    font-weight: 800;
    color: #FFFFFF;
  }}
  .motto-sub {{
    margin-top: 6px;
    font-size: 16.5px;
    font-weight: 700;
    color: #FDBA74;
    letter-spacing: 0.8px;
  }}

  /* Giant Full-Bleed Portrait Hero */
  .hero-photo {{
    position: absolute;
    top: 430px;
    right: -12px;
    height: 1250px;
    width: auto;
    z-index: 5;
    object-fit: contain;
    filter: drop-shadow(-14px 10px 28px rgba(4, 14, 42, 0.48));
    pointer-events: none;
  }}

  .bottom-scrim {{
    position: absolute;
    left: 0; right: 0; bottom: 0;
    height: 760px;
    z-index: 8;
    background: linear-gradient(
      180deg,
      rgba(7, 25, 71, 0) 0%,
      rgba(7, 25, 71, 0.64) 34%,
      rgba(6, 20, 58, 0.95) 66%,
      rgba(5, 16, 48, 1) 100%
    );
    pointer-events: none;
  }}

  /* Floating Angled Stickers */
  .stickers {{
    position: absolute;
    left: 36px;
    top: 635px;
    z-index: 14;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 24px;
  }}
  .stk {{
    display: inline-flex;
    align-items: center;
    gap: 14px;
    padding: 15px 22px;
    border-radius: 20px;
    border: 3.5px solid #FFFFFF;
    box-shadow: 0 16px 32px rgba(4, 14, 42, 0.45);
  }}
  .stk-ico {{
    width: 42px;
    height: 42px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .stk-txt .t1 {{
    font-size: 23px;
    font-weight: 900;
    letter-spacing: -0.4px;
    line-height: 1.1;
  }}
  .stk-txt .t2 {{
    font-size: 14.5px;
    font-weight: 700;
    margin-top: 3px;
    opacity: 0.92;
  }}

  .s1 {{
    background: linear-gradient(135deg, #F97316 0%, #EA580C 100%);
    color: #FFFFFF;
    transform: rotate(-2.2deg);
  }}
  .s1 .stk-ico {{ background: rgba(255, 255, 255, 0.22); color: #FFFFFF; }}

  .s2 {{
    background: #FFFFFF;
    color: #0D2B6B;
    transform: rotate(1.8deg);
    margin-left: 20px;
  }}
  .s2 .stk-ico {{ background: #DBEAFE; color: #0D2B6B; }}
  .s2 .stk-txt .t2 {{ color: #475569; }}

  .s3 {{
    background: linear-gradient(135deg, #FACC15 0%, #FDE047 100%);
    color: #091B4C;
    transform: rotate(-1.5deg);
  }}
  .s3 .stk-ico {{ background: rgba(13, 43, 107, 0.12); color: #0D2B6B; }}
  .s3 .stk-txt .t2 {{ color: #1E3A8A; }}

  /* Vision Quote */
  .vision-callout {{
    position: absolute;
    left: 38px;
    right: 38px;
    bottom: 192px;
    z-index: 14;
    display: flex;
    align-items: flex-start;
    gap: 16px;
  }}
  .q-bar {{
    width: 7px;
    align-self: stretch;
    border-radius: 6px;
    background: linear-gradient(180deg, #FACC15 0%, #F97316 100%);
    flex-shrink: 0;
  }}
  .q-copy {{
    font-size: 26px;
    font-weight: 600;
    line-height: 1.36;
    color: #F8FAFC;
    letter-spacing: -0.3px;
    text-shadow: 0 3px 12px rgba(4, 14, 42, 0.7);
  }}
  .q-copy strong {{
    color: #FACC15;
    font-weight: 800;
  }}

  /* Slim Compact Floating Contact Strip */
  .float-strip {{
    position: absolute;
    left: 28px;
    right: 28px;
    bottom: 42px;
    z-index: 20;
    background: rgba(255, 255, 255, 0.97);
    border-radius: 24px;
    padding: 13px 18px 13px 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    box-shadow: 0 18px 40px rgba(3, 10, 32, 0.52);
  }}
  .fs-left {{
    display: flex;
    flex-direction: column;
    gap: 6px;
  }}
  .fs-progs {{
    font-size: 14px;
    font-weight: 800;
    color: #0D2B6B;
  }}
  .fs-progs span {{ color: #F97316; }}
  .fs-mid {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .fs-phone {{
    background: #FACC15;
    color: #091B4C;
    font-size: 25px;
    font-weight: 900;
    letter-spacing: -0.4px;
    padding: 6px 17px;
    border-radius: 999px;
    white-space: nowrap;
  }}
  .fs-timings {{
    font-size: 13px;
    font-weight: 700;
    color: #475569;
    line-height: 1.3;
  }}
  .fs-addr {{
    font-size: 13.5px;
    font-weight: 700;
    color: #334155;
  }}
  .fs-qr {{
    display: flex;
    flex-direction: column;
    align-items: center;
    flex-shrink: 0;
    background: #FFFFFF;
    padding: 4px;
    border-radius: 12px;
  }}
  .fs-qr span {{
    font-size: 9px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: 0.6px;
    margin-top: 2px;
  }}
</style>
</head>
<body>
<div class="stage">
  <div class="watermark">FOUNDER</div>
  <div class="ring-deco"></div>
  <div class="ring-deco-2"></div>
  <span class="dot d1"></span>
  <span class="dot d2"></span>
  <span class="dot d3"></span>

  {logo_pill}

  <div class="adm-sticker">
    <div class="big">ADMISSION OPEN</div>
    <div class="sm">2027–28 • Kasindra</div>
  </div>

  <div class="top-headline">
    <div class="eyebrow">★ Meet The Visionary</div>
    <div class="meet-word">Bringing Proven Care to Kasindra</div>
    <h1 class="hero-name">
      HARSHA
      <span class="ln">LAKHANI</span>
    </h1>
    <div class="role-line">Founder • Hugs and Giggles</div>
    <div class="motto-sub">Play • Learn • Explore • Grow</div>
  </div>

  <img class="hero-photo" src="{hero_uri}" alt="Harsha Lakhani, Founder"/>
  <div class="bottom-scrim"></div>

  <div class="stickers">
    <div class="stk s1">
      <div class="stk-ico">{SVG_GRAD}</div>
      <div class="stk-txt">
        <div class="t1">M.Com., B.Ed. (Child Psychology)</div>
        <div class="t2">Deep insight into early learning &amp; child growth</div>
      </div>
    </div>

    <div class="stk s2">
      <div class="stk-ico">{SVG_TROPHY}</div>
      <div class="stk-txt">
        <div class="t1">Podar Jumbo Kids, Gota</div>
        <div class="t2">Successfully led &amp; ran pre-school for years</div>
      </div>
    </div>

    <div class="stk s3">
      <div class="stk-ico">{SVG_SPARK}</div>
      <div class="stk-txt">
        <div class="t1">Educator Since 2014 (12+ Yrs)</div>
        <div class="t2">Over a decade shaping confident young learners</div>
      </div>
    </div>
  </div>

  <div class="vision-callout">
    <div class="q-bar"></div>
    <p class="q-copy">
      “Every child deserves the <strong>strongest foundation</strong> early—so learning tomorrow begins with confidence &amp; joy today.”
    </p>
  </div>

  <div class="float-strip">
    <div class="fs-left">
      <div class="fs-progs">Playgroup • Nursery • Junior KG • Senior KG • <span>Day Care Facility</span></div>
      <div class="fs-mid">
        <div class="fs-phone">✆ +91 85117 41151</div>
        <div class="fs-timings">School: 8:30–12:30 &nbsp;|&nbsp; Day Care: 8:30–6:30</div>
      </div>
      <div class="fs-addr">Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</div>
    </div>
    <div class="fs-qr">
      {qr_svg}
      <span>WHATSAPP</span>
    </div>
  </div>
</div>
</body>
</html>"""


def render_via_selenium(driver, port: int, filename: str, png_out: Path, w: int, h: int, scale: int = 2) -> None:
    driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
        "width": w,
        "height": h,
        "deviceScaleFactor": scale,
        "mobile": False,
    })
    driver.get(f"http://127.0.0.1:{port}/{filename}")
    driver.execute_async_script("""
      const cb = arguments[arguments.length - 1];
      document.fonts.ready.then(() => setTimeout(cb, 300));
    """)
    shot = driver.execute_cdp_cmd("Page.captureScreenshot", {"format": "png", "fromSurface": True})
    tmp_png = png_out.with_suffix(".tmp.png")
    tmp_png.write_bytes(base64.b64decode(shot["data"]))
    im = Image.open(tmp_png).convert("RGBA")
    im_hd = im.resize((w, h), Image.Resampling.LANCZOS).convert("RGB")
    im_hd.save(png_out, "PNG", optimize=True)
    if tmp_png.exists():
        tmp_png.unlink()


def main():
    hero_uri = b64_uri(HERO_CUTOUT_PATH)
    logo_top_uri = b64_uri(ASSETS_BOARD / "logo_top_noR.png")
    sub1_uri = b64_uri(ASSETS_BANNER / "logo_sub1.png")
    sub2_uri = b64_uri(ASSETS_BANNER / "logo_sub2.png")

    qr_ig = build_qr_svg(WA_URL, size=72)
    qr_st = build_qr_svg(WA_URL, size=82)

    ig_html = BASE_DIR / "_tmp_ig.html"
    st_html = BASE_DIR / "_tmp_status.html"
    ig_html.write_text(build_ig_html(hero_uri, logo_top_uri, sub1_uri, sub2_uri, qr_ig), encoding="utf-8")
    st_html.write_text(build_status_html(hero_uri, logo_top_uri, sub1_uri, sub2_uri, qr_st), encoding="utf-8")

    ig_out = BASE_DIR / "Founder_Harsha_Lakhani_IG_1080x1350.png"
    st_out = BASE_DIR / "Founder_Harsha_Lakhani_Status_1080x1920.png"

    handler = partial(SimpleHTTPRequestHandler, directory=str(BASE_DIR))
    server = HTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()

    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--hide-scrollbars")
    opts.binary_location = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    driver = webdriver.Chrome(options=opts)
    try:
        render_via_selenium(driver, port, "_tmp_ig.html", ig_out, 1080, 1350, scale=2)
        render_via_selenium(driver, port, "_tmp_status.html", st_out, 1080, 1920, scale=2)
    finally:
        driver.quit()
        server.shutdown()
        for tmp in (ig_html, st_html):
            if tmp.exists():
                tmp.unlink()

    print("Generated:", ig_out, Image.open(ig_out).size)
    print("Generated:", st_out, Image.open(st_out).size)


if __name__ == "__main__":
    main()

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
ASSETS_DIR = BASE_DIR / "assets"
ASSETS_BOARD = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets"
ASSETS_BANNER = WORKSPACE_DIR / "Designing" / "Fascia_Banner_55x9ft" / "assets"

WA_URL = (
    "https://wa.me/918511741151?text="
    "Hi%20Hugs%20and%20Giggles%2C%20I%20would%20like%20to%20enquire%20about%20Admissions%20and%20the%20Free%20Admission%20Kit."
)


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def build_qr_svg(url: str, size: int = 96) -> str:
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
                    f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell + 0.28:.2f}" height="{cell + 0.28:.2f}" fill="#0D2B6B"/>'
                )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="{size}" height="{size}" shape-rendering="crispEdges">'
        f'<rect width="{size}" height="{size}" fill="#FFFFFF"/>'
        f'{"".join(rects)}</svg>'
    )


def build_logo_lockup(logo_top_uri: str, sub1_uri: str, sub2_uri: str, width_px: int = 186) -> str:
    w_sub1 = int(width_px * 0.76)
    w_sub2 = int(width_px * 0.82)
    return f"""
    <div class="logo-lockup">
      <img src="{logo_top_uri}" alt="Hugs and Giggles" style="width:{width_px}px;height:auto;display:block;"/>
      <img src="{sub1_uri}" alt="Pre-Primary School" style="width:{w_sub1}px;height:auto;display:block;margin:2px auto 0 auto;"/>
      <img src="{sub2_uri}" alt="Day Care Facility" style="width:{w_sub2}px;height:auto;display:block;margin:1px auto 0 auto;"/>
    </div>
    """


FONTS_LINK = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
"""


def build_3d_kit_html(
    hero_uri: str,
    logo_top_uri: str,
    sub1_uri: str,
    sub2_uri: str,
    qr_svg: str,
    is_status: bool = False,
) -> str:
    w, h = (1080, 1920) if is_status else (1080, 1350)
    logo_html = build_logo_lockup(logo_top_uri, sub1_uri, sub2_uri, width_px=192 if is_status else 174)
    top_pad = "78px 40px 44px 40px" if is_status else "28px 36px 24px 36px"
    hero_top = "495px" if is_status else "94px"
    hero_scale = "1.06" if is_status else "0.92"
    head_top_gap = "82px" if is_status else "18px"
    adm_size = "108px" if is_status else "92px"
    kit_size = "52px" if is_status else "44px"
    sub_size = "25px" if is_status else "21px"
    sticker_top = "785px" if is_status else "438px"
    sticker_right = "48px" if is_status else "38px"
    prog_bottom = "194px" if is_status else "156px"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>H&G Admission Open + Free Admission Kit — 3D Social ({w}x{h})</title>
{FONTS_LINK}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {w}px;
    height: {h}px;
    overflow: hidden;
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
    background: #0F2964;
    color: #FFFFFF;
  }}

  .canvas {{
    position: relative;
    width: {w}px;
    height: {h}px;
    padding: {top_pad};
    background:
      radial-gradient(circle at 50% 58%, rgba(14, 165, 233, 0.30) 0%, rgba(15, 41, 100, 0) 56%),
      radial-gradient(circle at 86% 10%, rgba(249, 115, 22, 0.22) 0%, rgba(15, 41, 100, 0) 38%),
      linear-gradient(180deg, #0D255C 0%, #0F2964 50%, #0A1D4A 100%);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .hero-art-wrap {{
    position: absolute;
    left: 0;
    right: 0;
    top: {hero_top};
    display: flex;
    justify-content: center;
    pointer-events: none;
    z-index: 1;
  }}

  .hero-art {{
    width: 1080px;
    height: auto;
    display: block;
    transform: scale({hero_scale});
    transform-origin: center center;
    -webkit-mask-image: linear-gradient(
      180deg,
      rgba(0,0,0,0) 0%,
      rgba(0,0,0,1) 20%,
      rgba(0,0,0,1) 82%,
      rgba(0,0,0,0) 100%
    );
    mask-image: linear-gradient(
      180deg,
      rgba(0,0,0,0) 0%,
      rgba(0,0,0,1) 20%,
      rgba(0,0,0,1) 82%,
      rgba(0,0,0,0) 100%
    );
  }}

  .top-row {{
    position: relative;
    z-index: 5;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}

  .logo-capsule {{
    background: rgba(255, 255, 255, 0.97);
    padding: 10px 20px 9px 20px;
    border-radius: 24px;
    box-shadow: 0 12px 28px rgba(4, 14, 40, 0.35), 0 0 0 2px rgba(250, 204, 21, 0.45);
  }}

  .top-right {{
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 8px;
  }}

  .yr-pill {{
    background: linear-gradient(135deg, #F97316 0%, #EA580C 100%);
    color: #FFFFFF;
    font-weight: 800;
    font-size: 16.5px;
    letter-spacing: 0.7px;
    padding: 9px 20px;
    border-radius: 999px;
    box-shadow: 0 8px 22px rgba(249, 115, 22, 0.45);
    text-transform: uppercase;
  }}

  .motto-line {{
    font-size: 15.5px;
    font-weight: 700;
    color: #FDE047;
    letter-spacing: 0.4px;
    text-shadow: 0 2px 8px rgba(0, 0, 0, 0.35);
  }}

  /* Dominant ADMISSION OPEN Hero */
  .hero-copy {{
    position: relative;
    z-index: 5;
    margin-top: {head_top_gap};
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
  }}

  .adm-top-tag {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(255, 255, 255, 0.14);
    border: 1.5px solid rgba(255, 255, 255, 0.28);
    backdrop-filter: blur(8px);
    color: #E0F2FE;
    font-size: 15.5px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    padding: 6px 18px;
    border-radius: 999px;
    margin-bottom: 10px;
  }}

  .headline-adm {{
    font-family: 'Inter', sans-serif;
    font-size: {adm_size};
    font-weight: 900;
    line-height: 0.96;
    letter-spacing: -0.03em;
    color: #FFFFFF;
    text-transform: uppercase;
    text-shadow: 0 10px 30px rgba(4, 12, 35, 0.55);
  }}

  .headline-adm span {{
    color: #FACC15;
  }}

  .kit-banner {{
    margin-top: 14px;
    display: inline-flex;
    align-items: center;
    gap: 12px;
    background: linear-gradient(135deg, #FACC15 0%, #F59E0B 100%);
    color: #0D2B6B;
    padding: 10px 28px;
    border-radius: 999px;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.35), 0 0 0 3px rgba(255, 255, 255, 0.9);
  }}

  .kit-banner-txt {{
    font-family: 'Inter', sans-serif;
    font-size: {kit_size};
    font-weight: 900;
    letter-spacing: -0.02em;
    line-height: 1.05;
    text-transform: uppercase;
  }}

  .sub-hook {{
    margin-top: 13px;
    font-size: {sub_size};
    font-weight: 600;
    color: #E0F2FE;
    letter-spacing: -0.01em;
    text-shadow: 0 2px 10px rgba(0, 0, 0, 0.45);
  }}

  .sub-hook strong {{
    color: #FACC15;
    font-weight: 800;
  }}

  .sticker-badge {{
    position: absolute;
    top: {sticker_top};
    right: {sticker_right};
    z-index: 6;
    transform: rotate(7deg);
    background: linear-gradient(135deg, #F97316 0%, #EA580C 100%);
    color: #FFFFFF;
    border: 4px solid #FFFFFF;
    border-radius: 22px;
    padding: 11px 17px;
    text-align: center;
    box-shadow: 0 14px 30px rgba(4, 12, 35, 0.48);
  }}

  .sticker-top {{
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 0.9px;
    text-transform: uppercase;
    color: #FEF08A;
  }}

  .sticker-big {{
    font-family: 'Inter', sans-serif;
    font-size: 25px;
    font-weight: 900;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: #FFFFFF;
  }}

  .prog-float {{
    position: absolute;
    left: 36px;
    right: 36px;
    bottom: {prog_bottom};
    z-index: 7;
    text-align: center;
  }}

  .prog-text {{
    display: inline-block;
    background: rgba(13, 43, 107, 0.78);
    border: 1.5px solid rgba(125, 211, 252, 0.38);
    backdrop-filter: blur(8px);
    padding: 8px 22px;
    border-radius: 999px;
    font-size: 16.5px;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: 0.2px;
  }}

  .prog-text span {{
    color: #FACC15;
    margin: 0 6px;
  }}

  .social-bar {{
    position: relative;
    z-index: 6;
    margin-top: auto;
    background: rgba(6, 18, 52, 0.80);
    border: 1.5px solid rgba(255, 255, 255, 0.22);
    backdrop-filter: blur(14px);
    border-radius: 24px;
    padding: 13px 16px 13px 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    box-shadow: 0 14px 34px rgba(0, 0, 0, 0.38);
  }}

  .sb-left {{
    display: flex;
    flex-direction: column;
    gap: 6px;
    flex: 1;
  }}

  .sb-top {{
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
  }}

  .phone-pill {{
    background: #FACC15;
    color: #0D2B6B;
    font-weight: 900;
    font-size: 23px;
    padding: 5px 16px;
    border-radius: 999px;
    letter-spacing: -0.01em;
    display: inline-flex;
    align-items: center;
    gap: 7px;
  }}

  .timings-mini {{
    font-size: 14px;
    font-weight: 600;
    color: #BAE6FD;
  }}

  .sb-addr {{
    font-size: 14px;
    font-weight: 600;
    color: rgba(255, 255, 255, 0.92);
    line-height: 1.3;
  }}

  .qr-pill {{
    background: #FFFFFF;
    border-radius: 14px;
    padding: 6px 6px 4px 6px;
    display: flex;
    flex-direction: column;
    align-items: center;
    flex-shrink: 0;
  }}

  .qr-txt {{
    font-size: 9.5px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: 0.7px;
    margin-top: 2px;
  }}
</style>
</head>
<body>
<div class="canvas">
  <div class="hero-art-wrap">
    <img class="hero-art" src="{hero_uri}" alt="Free Admission Kit 3D Gift Box"/>
  </div>

  <div>
    <div class="top-row">
      <div class="logo-capsule">
        {logo_html}
      </div>
      <div class="top-right">
        <div class="yr-pill">Academic Year 2027–28</div>
        <div class="motto-line">Play • Learn • Explore • Grow</div>
      </div>
    </div>

    <div class="hero-copy">
      <div class="adm-top-tag">★ Kasindra’s Joyful Pre-School ★</div>
      <div class="headline-adm">ADMISSION <span>OPEN</span></div>
      <div class="kit-banner">
        <div class="kit-banner-txt">FREE ADMISSION KIT</div>
      </div>
      <div class="sub-hook"><strong>First Year Special Offer</strong> • Limited Period!</div>
    </div>
  </div>

  <div class="sticker-badge">
    <div class="sticker-top">1st Year Gift</div>
    <div class="sticker-big">100% FREE</div>
  </div>

  <div class="prog-float">
    <div class="prog-text">
      Playgroup <span>•</span> Nursery <span>•</span> Jr. KG <span>•</span> Sr. KG <span>•</span> Day Care (2+ Yrs)
    </div>
  </div>

  <div class="social-bar">
    <div class="sb-left">
      <div class="sb-top">
        <div class="phone-pill">✆ +91 85117 41151</div>
        <div class="timings-mini">School: 8:30 AM – 12:30 PM &nbsp;|&nbsp; Day Care: 8:30 AM – 6:30 PM</div>
      </div>
      <div class="sb-addr">Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</div>
    </div>
    <div class="qr-pill">
      {qr_svg}
      <div class="qr-txt">WHATSAPP</div>
    </div>
  </div>
</div>
</body>
</html>"""


def build_kids_editorial_html(
    kit_uri: str,
    boy_uri: str,
    girl_uri: str,
    logo_top_uri: str,
    sub1_uri: str,
    sub2_uri: str,
    qr_svg: str,
    is_status: bool = False,
) -> str:
    w, h = (1080, 1920) if is_status else (1080, 1350)
    logo_html = build_logo_lockup(logo_top_uri, sub1_uri, sub2_uri, width_px=202 if is_status else 180)
    top_pad = "76px 40px 44px 40px" if is_status else "28px 36px 24px 36px"
    head_top_gap = "108px" if is_status else "32px"
    adm_size = "108px" if is_status else "95px"
    kit_size = "50px" if is_status else "44px"
    sub_size = "25px" if is_status else "21.5px"
    stage_bottom = "235px" if is_status else "190px"
    stage_height = "880px" if is_status else "665px"
    kit_width = "830px" if is_status else "695px"
    boy_width = "370px" if is_status else "312px"
    girl_width = "380px" if is_status else "322px"
    boy_left = "10px" if is_status else "18px"
    girl_right = "10px" if is_status else "18px"
    kids_bottom = "20px" if is_status else "8px"
    sticker_top = "775px" if is_status else "486px"
    sticker_left = "62px" if is_status else "54px"
    prog_bottom = "194px" if is_status else "154px"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>H&G Admission Open + Free Admission Kit — Standard Mascots ({w}x{h})</title>
{FONTS_LINK}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {w}px;
    height: {h}px;
    overflow: hidden;
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
    background: #F4DFBF;
    color: #0D2B6B;
  }}

  .canvas {{
    position: relative;
    width: {w}px;
    height: {h}px;
    padding: {top_pad};
    background:
      radial-gradient(circle at 50% 62%, rgba(245, 228, 208, 0.75) 0%, rgba(245, 228, 208, 0) 56%),
      linear-gradient(180deg, #F2DAB8 0%, #F4DFC2 48%, #F5E4D0 100%);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  /* Soft organic decorative pastel blobs — zero boxes */
  .blob-1 {{
    position: absolute;
    top: 190px;
    right: -80px;
    width: 340px;
    height: 340px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(249, 115, 22, 0.12) 0%, rgba(249, 115, 22, 0) 70%);
    z-index: 0;
  }}
  .blob-2 {{
    position: absolute;
    top: 320px;
    left: -90px;
    width: 360px;
    height: 360px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(14, 165, 233, 0.11) 0%, rgba(14, 165, 233, 0) 70%);
    z-index: 0;
  }}

  /* Top Floating Row */
  .top-row {{
    position: relative;
    z-index: 6;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}

  .top-right {{
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 6px;
  }}

  .yr-pill {{
    background: #0D2B6B;
    color: #FFFFFF;
    font-weight: 800;
    font-size: 16px;
    letter-spacing: 0.7px;
    padding: 9px 20px;
    border-radius: 999px;
    box-shadow: 0 8px 20px rgba(13, 43, 107, 0.18);
    text-transform: uppercase;
  }}

  .motto-line {{
    font-size: 15.5px;
    font-weight: 800;
    color: #EA580C;
    letter-spacing: 0.3px;
  }}

  /* Dominant ADMISSION OPEN Hero Headline in Inter */
  .hero-copy {{
    position: relative;
    z-index: 6;
    margin-top: {head_top_gap};
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
  }}

  .headline-adm {{
    font-family: 'Inter', sans-serif;
    font-size: {adm_size};
    font-weight: 900;
    line-height: 0.94;
    letter-spacing: -0.035em;
    color: #0D2B6B;
    text-transform: uppercase;
  }}

  .headline-adm span {{
    color: #F97316;
  }}

  .kit-banner {{
    margin-top: 14px;
    display: inline-flex;
    align-items: center;
    gap: 10px;
    background: linear-gradient(135deg, #F97316 0%, #EA580C 100%);
    color: #FFFFFF;
    padding: 10px 28px;
    border-radius: 999px;
    box-shadow: 0 12px 26px rgba(234, 88, 12, 0.30), 0 0 0 3px #FFFFFF;
  }}

  .kit-banner-txt {{
    font-family: 'Inter', sans-serif;
    font-size: {kit_size};
    font-weight: 900;
    letter-spacing: -0.02em;
    line-height: 1.05;
    text-transform: uppercase;
  }}

  .sub-hook {{
    margin-top: 13px;
    font-size: {sub_size};
    font-weight: 700;
    color: #334155;
    letter-spacing: -0.01em;
  }}

  .sub-hook span {{
    background: #FACC15;
    color: #0D2B6B;
    padding: 3px 13px;
    border-radius: 999px;
    font-weight: 800;
  }}

  /* Hero Stage: Standard Boy + 3D Kit + Standard Girl */
  .hero-stage {{
    position: absolute;
    left: 0;
    right: 0;
    bottom: {stage_bottom};
    height: {stage_height};
    z-index: 3;
    pointer-events: none;
  }}

  .kit-wrap {{
    position: absolute;
    left: 50%;
    bottom: 0;
    transform: translateX(-50%);
    width: {kit_width};
    z-index: 2;
    display: flex;
    justify-content: center;
  }}

  .kit-img {{
    width: 100%;
    height: auto;
    display: block;
    -webkit-mask-image: radial-gradient(
      ellipse 49% 49% at 50% 52%,
      rgba(0,0,0,1) 58%,
      rgba(0,0,0,0) 96%
    );
    mask-image: radial-gradient(
      ellipse 49% 49% at 50% 52%,
      rgba(0,0,0,1) 58%,
      rgba(0,0,0,0) 96%
    );
  }}

  .boy-img {{
    position: absolute;
    left: {boy_left};
    bottom: {kids_bottom};
    width: {boy_width};
    height: auto;
    z-index: 4;
    transform: rotate(-3deg);
    filter: drop-shadow(0 18px 20px rgba(13, 43, 107, 0.16));
  }}

  .girl-img {{
    position: absolute;
    right: {girl_right};
    bottom: {kids_bottom};
    width: {girl_width};
    height: auto;
    z-index: 4;
    transform: rotate(3deg);
    filter: drop-shadow(0 18px 20px rgba(13, 43, 107, 0.16));
  }}

  .sticker-badge {{
    position: absolute;
    top: {sticker_top};
    left: {sticker_left};
    z-index: 6;
    transform: rotate(-7deg);
    background: #0D2B6B;
    color: #FFFFFF;
    border: 4px solid #FFFFFF;
    border-radius: 22px;
    padding: 10px 16px;
    text-align: center;
    box-shadow: 0 12px 26px rgba(13, 43, 107, 0.25);
  }}

  .sticker-top {{
    font-size: 11.5px;
    font-weight: 800;
    letter-spacing: 0.9px;
    text-transform: uppercase;
    color: #FACC15;
  }}

  .sticker-big {{
    font-family: 'Inter', sans-serif;
    font-size: 23px;
    font-weight: 900;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: #FFFFFF;
  }}

  .prog-float {{
    position: absolute;
    left: 36px;
    right: 36px;
    bottom: {prog_bottom};
    z-index: 7;
    text-align: center;
  }}

  .prog-text {{
    display: inline-block;
    background: rgba(255, 255, 255, 0.93);
    border: 1.5px solid rgba(13, 43, 107, 0.14);
    backdrop-filter: blur(8px);
    padding: 8px 22px;
    border-radius: 999px;
    font-size: 16.5px;
    font-weight: 800;
    color: #0D2B6B;
    box-shadow: 0 6px 18px rgba(13, 43, 107, 0.08);
  }}

  .prog-text span {{
    color: #F97316;
    margin: 0 6px;
  }}

  .social-bar {{
    position: relative;
    z-index: 6;
    margin-top: auto;
    background: rgba(255, 255, 255, 0.94);
    border: 2px solid rgba(13, 43, 107, 0.12);
    backdrop-filter: blur(12px);
    border-radius: 24px;
    padding: 12px 16px 12px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    box-shadow: 0 12px 30px rgba(13, 43, 107, 0.12);
  }}

  .sb-left {{
    display: flex;
    flex-direction: column;
    gap: 6px;
    flex: 1;
  }}

  .sb-top {{
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
  }}

  .phone-pill {{
    background: #0D2B6B;
    color: #FACC15;
    font-weight: 900;
    font-size: 23px;
    padding: 5px 16px;
    border-radius: 999px;
    letter-spacing: -0.01em;
    display: inline-flex;
    align-items: center;
    gap: 7px;
  }}

  .timings-mini {{
    font-size: 14px;
    font-weight: 700;
    color: #EA580C;
  }}

  .sb-addr {{
    font-size: 14px;
    font-weight: 700;
    color: #1E293B;
    line-height: 1.3;
  }}

  .qr-pill {{
    background: #FEFCE8;
    border: 1.5px solid rgba(13, 43, 107, 0.14);
    border-radius: 14px;
    padding: 6px 6px 4px 6px;
    display: flex;
    flex-direction: column;
    align-items: center;
    flex-shrink: 0;
  }}

  .qr-txt {{
    font-size: 9.5px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: 0.7px;
    margin-top: 2px;
  }}
</style>
</head>
<body>
<div class="canvas">
  <div class="blob-1"></div>
  <div class="blob-2"></div>

  <div>
    <div class="top-row">
      {logo_html}
      <div class="top-right">
        <div class="yr-pill">Academic Year 2027–28</div>
        <div class="motto-line">Play • Learn • Explore • Grow</div>
      </div>
    </div>

    <div class="hero-copy">
      <div class="headline-adm">ADMISSION <span>OPEN</span></div>
      <div class="kit-banner">
        <div class="kit-banner-txt">FREE ADMISSION KIT</div>
      </div>
      <div class="sub-hook"><span>First Year Special</span> &nbsp;100% Free Kit on New Admissions!</div>
    </div>
  </div>

  <div class="sticker-badge">
    <div class="sticker-top">First Year Only</div>
    <div class="sticker-big">GIFT KIT!</div>
  </div>

  <div class="hero-stage">
    <div class="kit-wrap">
      <img class="kit-img" src="{kit_uri}" alt="Free Preschool Admission Kit"/>
    </div>
    <img class="boy-img" src="{boy_uri}" alt="Hugs and Giggles Standard Boy Mascot"/>
    <img class="girl-img" src="{girl_uri}" alt="Hugs and Giggles Standard Girl Mascot"/>
  </div>

  <div class="prog-float">
    <div class="prog-text">
      Playgroup <span>•</span> Nursery <span>•</span> Jr. KG <span>•</span> Sr. KG <span>•</span> Day Care (2+ Yrs)
    </div>
  </div>

  <div class="social-bar">
    <div class="sb-left">
      <div class="sb-top">
        <div class="phone-pill">✆ +91 85117 41151</div>
        <div class="timings-mini">School: 8:30 AM – 12:30 PM &nbsp;|&nbsp; Day Care: 8:30 AM – 6:30 PM</div>
      </div>
      <div class="sb-addr">Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</div>
    </div>
    <div class="qr-pill">
      {qr_svg}
      <div class="qr-txt">WHATSAPP</div>
    </div>
  </div>
</div>
</body>
</html>"""


def render_via_selenium(driver, port: int, filename: str, png_out: Path, w: int, h: int, scale: int = 2) -> None:
    driver.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {
            "width": w,
            "height": h,
            "deviceScaleFactor": scale,
            "mobile": False,
        },
    )
    driver.get(f"http://127.0.0.1:{port}/{filename}")
    driver.execute_async_script(
        """
        const cb = arguments[arguments.length - 1];
        Promise.race([
          document.fonts.ready,
          new Promise(res => setTimeout(res, 3500))
        ]).then(() => setTimeout(cb, 300));
        """
    )
    shot = driver.execute_cdp_cmd("Page.captureScreenshot", {"format": "png", "fromSurface": True})
    tmp_png = png_out.with_suffix(".tmp.png")
    tmp_png.write_bytes(base64.b64decode(shot["data"]))
    im = Image.open(tmp_png).convert("RGBA")
    im_hd = im.resize((w, h), Image.Resampling.LANCZOS).convert("RGB")
    im_hd.save(png_out, "PNG", optimize=True)
    if tmp_png.exists():
        tmp_png.unlink()


def main() -> None:
    hero_3d_uri = b64_uri(ASSETS_DIR / "hero_3d_kit_4x5.jpg")
    kit_cream_uri = b64_uri(ASSETS_DIR / "kit_centerpiece_cream.jpg")
    boy_uri = b64_uri(ASSETS_DIR / "orig_boy_clean.png")
    girl_uri = b64_uri(ASSETS_DIR / "orig_girl_clean.png")

    logo_top_uri = b64_uri(ASSETS_BOARD / "logo_top_noR.png")
    sub1_uri = b64_uri(ASSETS_BANNER / "logo_sub1.png")
    sub2_uri = b64_uri(ASSETS_BANNER / "logo_sub2.png")

    qr_ig = build_qr_svg(WA_URL, size=82)
    qr_st = build_qr_svg(WA_URL, size=94)

    jobs = [
        (
            "_tmp_3d_ig.html",
            build_3d_kit_html(hero_3d_uri, logo_top_uri, sub1_uri, sub2_uri, qr_ig, is_status=False),
            BASE_DIR / "Free_Kit_3D_Gift_IG_1080x1350.png",
            1080,
            1350,
        ),
        (
            "_tmp_3d_st.html",
            build_3d_kit_html(hero_3d_uri, logo_top_uri, sub1_uri, sub2_uri, qr_st, is_status=True),
            BASE_DIR / "Free_Kit_3D_Gift_Status_1080x1920.png",
            1080,
            1920,
        ),
        (
            "_tmp_kids_ig.html",
            build_kids_editorial_html(
                kit_cream_uri, boy_uri, girl_uri, logo_top_uri, sub1_uri, sub2_uri, qr_ig, is_status=False
            ),
            BASE_DIR / "Free_Kit_Kids_Editorial_IG_1080x1350.png",
            1080,
            1350,
        ),
        (
            "_tmp_kids_st.html",
            build_kids_editorial_html(
                kit_cream_uri, boy_uri, girl_uri, logo_top_uri, sub1_uri, sub2_uri, qr_st, is_status=True
            ),
            BASE_DIR / "Free_Kit_Kids_Editorial_Status_1080x1920.png",
            1080,
            1920,
        ),
    ]

    tmp_files = []
    for fname, html_src, _, _, _ in jobs:
        p = BASE_DIR / fname
        p.write_text(html_src, encoding="utf-8")
        tmp_files.append(p)

    handler = partial(SimpleHTTPRequestHandler, directory=str(BASE_DIR))
    server = HTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()

    opts = Options()
    opts.page_load_strategy = "eager"
    opts.add_argument("--headless=new")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--hide-scrollbars")
    opts.binary_location = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    driver = webdriver.Chrome(options=opts)
    try:
        for fname, _, out_path, w, h in jobs:
            render_via_selenium(driver, port, fname, out_path, w, h, scale=2)
            print("Generated:", out_path.name, Image.open(out_path).size)
    finally:
        driver.quit()
        server.shutdown()
        for p in tmp_files:
            if p.exists():
                p.unlink()


if __name__ == "__main__":
    main()

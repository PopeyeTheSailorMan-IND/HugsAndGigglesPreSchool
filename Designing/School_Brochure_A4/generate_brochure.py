"""Generate the official Hugs and Giggles Evergreen 6-Page A4 Portrait Parent Brochure.

Outputs in Designing/School_Brochure_A4/:
  - Hugs_and_Giggles_Parent_Brochure_A4_DIGITAL.pdf  (Interactive clickable links, optimized for WhatsApp)
  - Hugs_and_Giggles_Parent_Brochure_A4_PRINT.pdf    (Full-quality print-ready A4 PDF)
  - brochure_preview.html                            (Inspectable HTML source)
  - _previews/page_1.png ... page_6.png              (Rendered page previews for QA)
"""

import base64
import shutil
import threading
import time
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from PIL import Image
from reportlab.graphics.barcode import qr
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
PREVIEW_DIR = BASE_DIR / "_previews"
WORKSPACE_DIR = BASE_DIR.parent.parent

LOGO_MAIN = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"
LOGO_SUB1 = WORKSPACE_DIR / "Designing" / "Fascia_Banner_55x9ft" / "assets" / "logo_sub1.png"
LOGO_SUB2 = WORKSPACE_DIR / "Designing" / "Fascia_Banner_55x9ft" / "assets" / "logo_sub2.png"
BOY_MASCOT = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_boy_clean.png"
GIRL_MASCOT = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_girl_clean.png"
FOUNDER_IMG = WORKSPACE_DIR / "Designing" / "Founder_Launch_Pack" / "assets" / "founder_harsha_cutout.png"
SCHOOL_BAG = WORKSPACE_DIR / "Designing" / "School_Bag" / "Hugs_and_Giggles_Selected_School_Bag_HD.png"

INTER_FONT_PATH = Path(r"C:\Users\Dell\AppData\Local\Microsoft\Windows\Fonts\Inter-VariableFont_opsz,wght.ttf")

WA_URL = (
    "https://wa.me/918511741151?text="
    "Hi%20Hugs%20and%20Giggles%2C%20I%20would%20like%20to%20enquire%20about%20Admissions."
)
MAPS_URL = (
    "https://www.google.com/maps/search/?api=1&query="
    "Parthvi+Prime+Opp+Kasindra+Gate+Kasindra+Ahmedabad+382210"
)
WEBSITE_URL = "https://hugsandgigglespreschool.netlify.app/"
INSTAGRAM_URL = "https://instagram.com/hugsandgiggleskasindra"
EMAIL_ADDR = "hugsandgigglesahmd@gmail.com"
PHONE_DISPLAY = "+91 85117 41151"
PHONE_TEL = "tel:+918511741151"
ADDRESS_FULL = "Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210"

# Exact A4 Portrait
A4_W_MM = 210.0
A4_H_MM = 297.0
A4_W_IN = A4_W_MM / 25.4
A4_H_IN = A4_H_MM / 25.4
CSS_A4_W = 794
CSS_A4_H = 1123


def sample_corner_hex(path: Path) -> str:
    im = Image.open(path).convert("RGB")
    r, g, b = im.getpixel((8, 8))
    return f"#{r:02X}{g:02X}{b:02X}"


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else ("image/jpeg" if ext in ("jpg", "jpeg") else "font/ttf")
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def prepare_cropped_assets() -> None:
    """Tightly crop learning_corner and sample cream edge colors if needed."""
    lc_src = ASSETS_DIR / "learning_corner.jpg"
    lc_crop = ASSETS_DIR / "learning_corner_tight.jpg"
    if lc_src.exists():
        im = Image.open(lc_src).convert("RGB")
        w, h = im.size
        im.crop((int(w * 0.03), int(h * 0.16), int(w * 0.97), int(h * 0.97))).save(lc_crop, quality=94)

    # Also build a transparent-friendly clean bag crop (tight around bag)
    bag_crop = ASSETS_DIR / "school_bag_tight.jpg"
    if SCHOOL_BAG.exists():
        im_b = Image.open(SCHOOL_BAG).convert("RGB")
        bw, bh = im_b.size
        im_b.crop((int(bw * 0.08), int(bh * 0.04), int(bw * 0.92), int(bh * 0.95))).save(bag_crop, quality=93)


def build_qr_svg(url: str, size: int = 86, fg: str = "#0D2B6B") -> str:
    widget = qr.QrCodeWidget(url, barLevel="M")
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
                    f'<rect x="{x:.3f}" y="{y:.3f}" width="{cell + 0.06:.3f}" height="{cell + 0.06:.3f}" fill="{fg}"/>'
                )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="{size}" height="{size}" shape-rendering="crispEdges">'
        f'<rect width="{size}" height="{size}" fill="#FFFFFF"/>'
        f'{"".join(rects)}</svg>'
    )


def ico(name: str, color: str = "currentColor", size: int = 18) -> str:
    """Crisp rounded stroke icons (Lucide-inspired SVG — zero emoji inconsistency)."""
    paths = {
        "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/><path d="M9 7h6"/><path d="M9 11h4"/>',
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
        "lotus": '<path d="M12 3c2 3 3 6 3 9a3 3 0 0 1-6 0c0-3 1-6 3-9z"/><path d="M12 12c-3-1-6 0-8 3 2 2 5 3 8 2 3 1 6 0 8-2-2-3-5-4-8-3z"/><path d="M5 19h14"/>',
        "mic": '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="22"/><line x1="8" y1="22" x2="16" y2="22"/>',
        "palette": '<circle cx="13.5" cy="6.5" r="1"/><circle cx="17.5" cy="10.5" r="1"/><circle cx="8.5" cy="7.5" r="1"/><circle cx="6.5" cy="12.5" r="1"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.93 0 1.5-.67 1.5-1.5 0-.39-.15-.74-.39-1.01-.23-.26-.38-.61-.38-1 0-.83.67-1.5 1.5-1.5H16c3.31 0 6-2.69 6-6 0-4.96-4.49-9-10-9z"/>',
        "music": '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
        "puzzle": '<path d="M19.439 7.85c-.049.322.059.648.289.878l1.568 1.568c.47.47.706 1.087.706 1.704s-.235 1.233-.706 1.704l-1.611 1.611a.98.98 0 0 1-.837.276c-.47-.07-.802-.48-.968-.925a2.501 2.501 0 1 0-3.214 3.214c.446.166.855.497.925.968a.979.979 0 0 1-.276.837l-1.61 1.61a2.404 2.404 0 0 1-1.705.707 2.402 2.402 0 0 1-1.704-.706l-1.568-1.568a1.026 1.026 0 0 0-.877-.29c-.493.074-.84.504-1.02.968a2.5 2.5 0 1 1-3.237-3.237c.464-.18.894-.527.967-1.02a1.026 1.026 0 0 0-.289-.877l-1.568-1.568A2.402 2.402 0 0 1 1.998 12c0-.617.236-1.234.706-1.704L4.23 8.77c.24-.24.581-.353.917-.303.515.077.877.528 1.073 1.01a2.5 2.5 0 1 0 3.259-3.259c-.482-.196-.933-.558-1.01-1.073-.05-.336.062-.676.303-.917l1.525-1.525A2.402 2.402 0 0 1 12 1.998c.617 0 1.234.236 1.704.706l1.568 1.568c.23.23.556.338.877.29.493-.074.84-.504 1.02-.968a2.5 2.5 0 1 1 3.237 3.237c-.464.18-.894.527-.967 1.02Z"/>',
        "compass": '<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
        "sparkle": '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3z"/><path d="M19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8L19 16z"/>',
        "heart": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>',
        "cctv": '<path d="M16.75 12h3.632a1 1 0 0 1 .894 1.447l-2.034 4.069a1 1 0 0 1-1.708.134l-2.124-2.97"/><path d="M17.106 9.053a1 1 0 0 1 .447 1.341l-3.106 6.211a1 1 0 0 1-1.342.447L3.61 12.3a2.92 2.92 0 0 1-1.3-3.91L3.69 5.6a2.92 2.92 0 0 1 3.92-1.3z"/><path d="M2 19h3.76a2 2 0 0 0 1.8-1.1L9 15"/>',
        "snow": '<line x1="2" y1="12" x2="22" y2="12"/><line x1="12" y1="2" x2="12" y2="22"/><path d="m20 16-4-4 4-4"/><path d="m4 8 4 4-4 4"/><path d="m16 4-4 4-4-4"/><path d="m8 20 4-4 4 4"/>',
        "slide": '<path d="M4 20V8a4 4 0 0 1 4-4h1"/><path d="M4 13h4"/><path d="M9 6c2 4 4 10 11 14"/><line x1="2" y1="20" x2="22" y2="20"/>',
        "droplet": '<path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/>',
        "sparkles_clean": '<path d="M12 2v4"/><path d="M12 18v4"/><path d="M4.93 4.93l2.83 2.83"/><path d="M16.24 16.24l2.83 2.83"/><path d="M2 12h4"/><path d="M18 12h4"/><circle cx="12" cy="12" r="3"/>',
        "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
        "medkit": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><line x1="12" y1="11" x2="12" y2="16"/><line x1="9.5" y1="13.5" x2="14.5" y2="13.5"/>',
        "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
        "idcheck": '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2"/><path d="M14 10h4"/><path d="M14 14h4"/><path d="M6.5 16c.5-1.5 1.5-2 2.5-2s2 .5 2.5 2"/>',
        "noscreen": '<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8"/><path d="M12 17v4"/><line x1="2" y1="2" x2="22" y2="22"/>',
        "bus": '<path d="M8 6v6"/><path d="M15 6v6"/><path d="M2 12h19.6"/><path d="M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3"/><circle cx="7" cy="18" r="2"/><path d="M9 18h5"/><circle cx="16" cy="18" r="2"/>',
        "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
        "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
        "globe": '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
        "mail": '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
        "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
        "camera": '<path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/>',
        "check": '<polyline points="20 6 9 17 4 12"/>',
        "trophy": '<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>',
        "star": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
        "whatsapp": '<path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>',
        "home_heart": '<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M12 18s-3.5-2.1-3.5-4.3a2 2 0 0 1 3.5-1.3 2 2 0 0 1 3.5 1.3C15.5 15.9 12 18 12 18z"/>',
        "instagram": '<rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="0.8"/>',
        "wash": '<path d="M7 16.3c2.2 0 4-1.83 4-4.05 0-1.16-.57-2.26-1.71-3.19S7.29 6.75 7 5.3c-.29 1.45-1.14 2.84-2.29 3.76S3 11.1 3 12.25c0 2.22 1.8 4.05 4 4.05z"/><path d="M12.56 6.6A10.97 10.97 0 0 0 14 3.02c.5 2.5 2 4.9 4 6.5s3 3.5 3 5.5a6.98 6.98 0 0 1-11.91 4.97"/>',
        "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
        "eye": '<path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/>',
        "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/>',
        "badge_check": '<path d="M3.85 8.62a4 4 0 0 1 4.78-4.77 4 4 0 0 1 6.74 0 4 4 0 0 1 4.78 4.78 4 4 0 0 1 0 6.74 4 4 0 0 1-4.77 4.78 4 4 0 0 1-6.75 0 4 4 0 0 1-4.78-4.77 4 4 0 0 1 0-6.76Z"/><path d="m9 12 2 2 4-4"/>',
        "abc": '<path d="M4 17V7l3.5 5L11 7v10"/><path d="M15 17h4"/><path d="M15 12h3a2 2 0 0 0 0-4h-3v9"/>',
    }
    body = paths.get(name, paths["star"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.2" '
        f'stroke-linecap="round" stroke-linejoin="round">{body}</svg>'
    )


def page_header(logo_main_uri: str, label: str, accent: str = "#F97316") -> str:
    return f"""
    <div class="p-topbar">
      <div class="p-topbar-brand">
        <img src="{logo_main_uri}" alt="Hugs and Giggles" />
      </div>
      <div class="p-topbar-tag" style="--tag-accent:{accent};">{label}</div>
    </div>
    """


def page_footer(page_num: int, dark: bool = False) -> str:
    cls = "p-foot dark" if dark else "p-foot"
    return f"""
    <div class="{cls}">
      <div class="p-foot-left">Hugs and Giggles &nbsp;•&nbsp; Pre-Primary School &amp; Day Care Facility &nbsp;•&nbsp; Kasindra, Ahmedabad</div>
      <div class="p-foot-right">
        <a href="{PHONE_TEL}">{PHONE_DISPLAY}</a>
        <span class="pg-pill">{page_num:02d} / 06</span>
      </div>
    </div>
    """


def build_html() -> str:
    font_uri = b64_uri(INTER_FONT_PATH)
    logo_main_uri = b64_uri(LOGO_MAIN)
    logo_sub1_uri = b64_uri(LOGO_SUB1)
    logo_sub2_uri = b64_uri(LOGO_SUB2)
    boy_uri = b64_uri(BOY_MASCOT)
    girl_uri = b64_uri(GIRL_MASCOT)
    founder_uri = b64_uri(FOUNDER_IMG)
    cover_uri = b64_uri(ASSETS_DIR / "cover_world.jpg")
    journey_uri = b64_uri(ASSETS_DIR / "learning_journey.jpg")
    corner_uri = b64_uri(ASSETS_DIR / "learning_corner_tight.jpg")
    events_uri = b64_uri(ASSETS_DIR / "parent_events_banner.jpg")
    safe_uri = b64_uri(ASSETS_DIR / "safe_campus_scene.jpg")
    uniform_uri = b64_uri(ASSETS_DIR / "uniform_kids_clean.jpg")
    bag_uri = b64_uri(ASSETS_DIR / "school_bag_tight.jpg")
    bag_bg_hex = sample_corner_hex(ASSETS_DIR / "school_bag_tight.jpg")
    uni_bg_hex = sample_corner_hex(ASSETS_DIR / "uniform_kids_clean.jpg")

    qr_wa = build_qr_svg(WA_URL, 78, "#0D2B6B")
    qr_map = build_qr_svg(MAPS_URL, 78, "#0D2B6B")
    qr_web = build_qr_svg(WEBSITE_URL, 78, "#0D2B6B")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Hugs and Giggles — Parent Brochure</title>
<style>
  @font-face {{
    font-family: 'Inter';
    src: url('{font_uri}') format('truetype');
    font-weight: 100 900;
    font-style: normal;
  }}

  :root {{
    --navy: #0D2B6B;
    --navy-deep: #081E4D;
    --orange: #F97316;
    --orange-dark: #EA580C;
    --yellow: #FACC15;
    --yellow-soft: #FEF9C3;
    --green: #16A34A;
    --green-soft: #DCFCE7;
    --sky: #0EA5E9;
    --sky-soft: #E0F2FE;
    --cream: #FFFBF0;
    --ivory: #FFFDF7;
    --ink: #0F172A;
    --muted: #475569;
    --line: #E2E8F0;
  }}

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}

  @page {{
    size: 210mm 297mm;
    margin: 0;
  }}

  html, body {{
    width: 210mm;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: #FFFFFF;
    color: var(--ink);
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}

  a {{ color: inherit; text-decoration: none; }}
  img {{ display: block; }}

  .page {{
    position: relative;
    width: 210mm;
    height: 297mm;
    overflow: hidden;
    page-break-after: always;
    break-after: page;
    background: var(--ivory);
  }}
  .page:last-child {{
    page-break-after: auto;
    break-after: auto;
  }}

  /* Shared Inner Page Chrome */
  .p-inner {{
    position: relative;
    width: 100%;
    height: 100%;
    padding: 8.5mm 11.5mm 11.5mm;
    display: flex;
    flex-direction: column;
  }}
  .p-topbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 2.8mm;
    border-bottom: 1.5px solid rgba(13, 43, 107, 0.10);
    margin-bottom: 3.6mm;
    flex-shrink: 0;
  }}
  .p-topbar-brand img {{
    height: 8.2mm;
    width: auto;
  }}
  .p-topbar-tag {{
    font-size: 7.4pt;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--navy);
    background: #FFFFFF;
    border: 1.4px solid rgba(13, 43, 107, 0.12);
    padding: 1.5mm 3.6mm;
    border-radius: 999px;
    display: inline-flex;
    align-items: center;
    gap: 1.8mm;
  }}
  .p-topbar-tag::before {{
    content: '';
    width: 2mm;
    height: 2mm;
    border-radius: 50%;
    background: var(--tag-accent, var(--orange));
  }}

  .p-foot {{
    position: absolute;
    left: 11.5mm;
    right: 11.5mm;
    bottom: 4.5mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 6.6pt;
    font-weight: 600;
    color: #64748B;
    border-top: 1px solid rgba(13, 43, 107, 0.09);
    padding-top: 1.8mm;
  }}
  .p-foot-right {{
    display: flex;
    align-items: center;
    gap: 2.5mm;
    font-weight: 700;
    color: var(--navy);
  }}
  .pg-pill {{
    background: var(--navy);
    color: #FFFFFF;
    font-size: 6.5pt;
    font-weight: 800;
    padding: 0.7mm 2.2mm;
    border-radius: 999px;
    letter-spacing: 0.04em;
  }}

  .eyebrow {{
    display: inline-flex;
    align-items: center;
    gap: 1.5mm;
    font-size: 7.4pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.10em;
    color: var(--orange-dark);
    margin-bottom: 1.2mm;
  }}
  .section-title {{
    font-size: 19pt;
    font-weight: 900;
    line-height: 1.08;
    letter-spacing: -0.03em;
    color: var(--navy);
  }}
  .section-title span.orange {{ color: var(--orange); }}
  .section-title span.green {{ color: var(--green); }}
  .section-sub {{
    font-size: 8.4pt;
    font-weight: 500;
    color: var(--muted);
    line-height: 1.4;
    margin-top: 1mm;
  }}

  /* =========================================================
     PAGE 1 — STORYBOOK COVER
     ========================================================= */
  .cover-page {{
    background: #BAE6FD;
  }}
  .cover-bg {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center bottom;
  }}
  .cover-overlay {{
    position: relative;
    z-index: 2;
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 15mm 14mm 0;
    text-align: center;
  }}
  .cover-logo-wrap {{
    margin-top: 14mm;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1.5mm;
  }}
  .cover-logo-wrap img.logo-hero {{
    width: 104mm;
    height: auto;
    filter: drop-shadow(0 6px 14px rgba(255, 255, 255, 0.92)) drop-shadow(0 2px 3px rgba(13, 43, 107, 0.14));
  }}
  .cover-subs {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 3mm;
    background: rgba(255, 255, 255, 0.90);
    padding: 1.7mm 4.6mm;
    border-radius: 999px;
    box-shadow: 0 4px 16px rgba(13, 43, 107, 0.10);
  }}
  .cover-subs img {{
    height: 4.1mm;
    width: auto;
  }}
  .cover-subs .sep {{
    width: 1.3mm;
    height: 1.3mm;
    border-radius: 50%;
    background: var(--orange);
  }}

  .cover-admission-badge {{
    margin-top: 8.5mm;
    background: linear-gradient(135deg, #F97316, #EA580C);
    color: #FFFFFF;
    font-size: 16pt;
    font-weight: 900;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 3.1mm 9.5mm;
    border-radius: 999px;
    border: 2.5px solid #FFFFFF;
    box-shadow: 0 10px 26px rgba(234, 88, 12, 0.36);
    transform: rotate(-1.5deg);
    display: inline-flex;
    align-items: center;
    gap: 2.5mm;
  }}
  .cover-headline {{
    margin-top: 7.5mm;
    font-size: 29pt;
    font-weight: 900;
    line-height: 1.07;
    letter-spacing: -0.035em;
    color: var(--navy);
    max-width: 158mm;
    text-shadow: 0 2px 0 rgba(255,255,255,0.85);
  }}
  .cover-headline .hl {{
    color: var(--orange);
  }}
  .cover-motto {{
    margin-top: 4.5mm;
    display: inline-flex;
    align-items: center;
    gap: 2mm;
    background: var(--yellow);
    color: var(--navy);
    font-size: 11.5pt;
    font-weight: 900;
    letter-spacing: 0.04em;
    padding: 2mm 6.5mm;
    border-radius: 999px;
    border: 2px solid #FFFFFF;
    box-shadow: 0 6px 16px rgba(13, 43, 107, 0.14);
  }}
  .cover-programs-row {{
    margin-top: 5mm;
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 2mm;
  }}
  .cover-prog-chip {{
    font-size: 8.1pt;
    font-weight: 800;
    padding: 1.4mm 3.4mm;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.94);
    color: var(--navy);
    border: 1.5px solid rgba(13, 43, 107, 0.12);
    box-shadow: 0 3px 10px rgba(13, 43, 107, 0.08);
  }}
  .cover-prog-chip.dc {{
    background: var(--navy);
    color: #FFFFFF;
    border-color: var(--navy);
  }}

  .cover-mascots {{
    position: absolute;
    left: 0;
    right: 0;
    bottom: 24.5mm;
    display: flex;
    justify-content: center;
    align-items: flex-end;
    gap: 8mm;
    z-index: 3;
    pointer-events: none;
  }}
  .cover-mascots img {{
    height: 73mm;
    width: auto;
    filter: drop-shadow(0 12px 22px rgba(13, 43, 107, 0.22));
  }}
  .cover-mascots img.girl {{
    height: 72mm;
  }}

  .cover-bottom-bar {{
    position: absolute;
    left: 10mm;
    right: 10mm;
    bottom: 7mm;
    z-index: 5;
    background: linear-gradient(135deg, var(--navy-deep), var(--navy));
    color: #FFFFFF;
    border-radius: 16px;
    padding: 3.4mm 5.2mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 4mm;
    box-shadow: 0 12px 30px rgba(8, 30, 77, 0.32);
    border: 1.5px solid rgba(255, 255, 255, 0.22);
  }}
  .cover-bar-left {{
    text-align: left;
  }}
  .cover-bar-left .loc {{
    font-size: 7.4pt;
    font-weight: 600;
    color: #DBEAFE;
    display: flex;
    align-items: center;
    gap: 1.4mm;
  }}
  .cover-bar-left .web {{
    font-size: 7.2pt;
    font-weight: 700;
    color: var(--yellow);
    margin-top: 0.7mm;
    display: inline-flex;
    align-items: center;
    gap: 1.3mm;
  }}
  .cover-bar-phone {{
    display: inline-flex;
    align-items: center;
    gap: 2mm;
    background: var(--yellow);
    color: var(--navy);
    font-size: 10.5pt;
    font-weight: 900;
    padding: 2mm 4.2mm;
    border-radius: 999px;
    white-space: nowrap;
    flex-shrink: 0;
  }}

  .cover-tag-floating {{
    position: absolute;
    top: 8.5mm;
    right: 12mm;
    z-index: 4;
    background: rgba(13, 43, 107, 0.90);
    color: #FFFFFF;
    font-size: 7.1pt;
    font-weight: 800;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 1.4mm 3.4mm;
    border-radius: 999px;
  }}
  .cover-tag-floating.left {{
    right: auto;
    left: 12mm;
    background: rgba(255, 255, 255, 0.92);
    color: var(--navy);
  }}

  /* =========================================================
     PAGE 2 — WELCOME, FOUNDER, VISION & 10:1 PROMISE
     ========================================================= */
  .p2-bg {{
    background:
      radial-gradient(circle at 92% 10%, rgba(250, 204, 21, 0.22) 0%, transparent 34%),
      radial-gradient(circle at 8% 82%, rgba(14, 165, 233, 0.14) 0%, transparent 35%),
      #FFFDF7;
  }}
  .founder-hero {{
    display: grid;
    grid-template-columns: 52mm 1fr;
    gap: 5mm;
    background: #FFFFFF;
    border-radius: 18px;
    padding: 4.5mm 5mm;
    border: 1.5px solid rgba(13, 43, 107, 0.09);
    box-shadow: 0 8px 22px rgba(13, 43, 107, 0.06);
    margin-top: 3.5mm;
    align-items: center;
  }}
  .founder-arch {{
    position: relative;
    height: 64mm;
    border-radius: 999px 999px 16px 16px;
    background: linear-gradient(180deg, #E0F2FE 0%, #FEF3C7 100%);
    overflow: hidden;
    border: 2.5px solid #FFFFFF;
    box-shadow: 0 6px 16px rgba(13, 43, 107, 0.10);
    display: flex;
    align-items: flex-end;
    justify-content: center;
  }}
  .founder-arch img {{
    height: 62mm;
    width: auto;
    object-fit: contain;
    margin-bottom: -2.5mm;
  }}
  .founder-name {{
    font-size: 17.5pt;
    font-weight: 900;
    color: var(--navy);
    letter-spacing: -0.025em;
    line-height: 1.08;
  }}
  .founder-role {{
    font-size: 8.6pt;
    font-weight: 700;
    color: var(--orange-dark);
    margin-top: 0.6mm;
  }}
  .cred-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 1.5mm;
    margin: 2.2mm 0 2.5mm;
  }}
  .cred-chip {{
    font-size: 6.9pt;
    font-weight: 800;
    color: var(--navy);
    background: #F1F5F9;
    border: 1px solid #CBD5E1;
    padding: 0.9mm 2.4mm;
    border-radius: 999px;
  }}
  .cred-chip.amber {{
    background: #FEF3C7;
    border-color: #FCD34D;
    color: #92400E;
  }}
  .founder-copy {{
    font-size: 8pt;
    line-height: 1.48;
    color: #334155;
    font-weight: 500;
  }}
  .founder-quote {{
    margin-top: 2.6mm;
    background: var(--cream);
    border-left: 3.5px solid var(--orange);
    border-radius: 0 11px 11px 0;
    padding: 2.2mm 3.4mm;
    font-size: 8pt;
    font-weight: 700;
    color: var(--navy);
    line-height: 1.4;
    font-style: italic;
  }}
  .founder-sig {{
    margin-top: 1.4mm;
    font-size: 7.2pt;
    font-weight: 800;
    color: var(--orange-dark);
    font-style: normal;
  }}

  .vm-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 4mm;
    margin-top: 4mm;
  }}
  .vm-card {{
    border-radius: 16px;
    padding: 3.8mm 4.4mm;
    border: 1.4px solid transparent;
  }}
  .vm-card.vision {{
    background: linear-gradient(155deg, #EFF6FF, #E0F2FE);
    border-color: #BAE6FD;
  }}
  .vm-card.mission {{
    background: linear-gradient(155deg, #FFF7ED, #FEF3C7);
    border-color: #FED7AA;
  }}
  .vm-head {{
    display: flex;
    align-items: center;
    gap: 2.2mm;
    margin-bottom: 1.8mm;
  }}
  .vm-icon {{
    width: 8mm;
    height: 8mm;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #FFFFFF;
    box-shadow: 0 3px 8px rgba(13, 43, 107, 0.08);
  }}
  .vm-card h3 {{
    font-size: 11.2pt;
    font-weight: 900;
    color: var(--navy);
    letter-spacing: -0.02em;
  }}
  .vm-card p {{
    font-size: 7.9pt;
    line-height: 1.46;
    color: #334155;
    font-weight: 500;
  }}

  /* 10:1 Ratio Spotlight */
  .ratio-band {{
    margin-top: 4mm;
    background: linear-gradient(125deg, var(--navy-deep) 0%, var(--navy) 60%, #15429E 100%);
    color: #FFFFFF;
    border-radius: 16px;
    padding: 4mm 5mm;
    display: grid;
    grid-template-columns: auto 1fr auto;
    gap: 4.5mm;
    align-items: center;
    box-shadow: 0 10px 22px rgba(13, 43, 107, 0.14);
  }}
  .ratio-badge {{
    background: var(--yellow);
    color: var(--navy);
    border-radius: 14px;
    padding: 2.2mm 4mm;
    text-align: center;
    min-width: 26mm;
    box-shadow: 0 5px 12px rgba(0, 0, 0, 0.15);
  }}
  .ratio-badge .big {{
    font-size: 20pt;
    font-weight: 900;
    line-height: 1;
    letter-spacing: -0.03em;
  }}
  .ratio-badge .sm {{
    font-size: 6.1pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-top: 0.7mm;
  }}
  .ratio-text h4 {{
    font-size: 11.4pt;
    font-weight: 900;
    color: #FFFFFF;
    margin-bottom: 0.8mm;
  }}
  .ratio-text p {{
    font-size: 7.8pt;
    line-height: 1.42;
    color: #DBEAFE;
    font-weight: 500;
  }}
  .ratio-pills {{
    display: flex;
    flex-direction: column;
    gap: 1.4mm;
    min-width: 39mm;
  }}
  .ratio-pill {{
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.24);
    color: #FFFFFF;
    font-size: 7.1pt;
    font-weight: 700;
    padding: 1.1mm 2.5mm;
    border-radius: 999px;
    display: flex;
    align-items: center;
    gap: 1.4mm;
    white-space: nowrap;
  }}

  /* 4 Pillars */
  .pillars-wrap {{
    margin-top: 4mm;
  }}
  .pillars-title {{
    font-size: 8.2pt;
    font-weight: 900;
    text-transform: uppercase;
    letter-spacing: 0.10em;
    color: var(--navy);
    margin-bottom: 2.2mm;
    display: flex;
    align-items: center;
    gap: 2mm;
  }}
  .pillars-title::after {{
    content: '';
    flex: 1;
    height: 1.5px;
    background: linear-gradient(90deg, rgba(13,43,107,0.18), transparent);
  }}
  .pillars-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 3mm;
  }}
  .pillar-card {{
    background: #FFFFFF;
    border-radius: 14px;
    padding: 3.3mm 3mm;
    border: 1.4px solid rgba(13, 43, 107, 0.08);
    border-top: 4px solid var(--pc);
    box-shadow: 0 4px 12px rgba(13, 43, 107, 0.05);
    text-align: center;
  }}
  .pillar-dot {{
    width: 8.6mm;
    height: 8.6mm;
    margin: 0 auto 1.8mm;
    border-radius: 11px;
    background: var(--pbg);
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .pillar-card h4 {{
    font-size: 10.4pt;
    font-weight: 900;
    color: var(--navy);
    margin-bottom: 0.8mm;
  }}
  .pillar-card p {{
    font-size: 7pt;
    line-height: 1.38;
    color: var(--muted);
    font-weight: 500;
  }}

  /* Why Early Years Strip */
  .promise-strip {{
    margin-top: auto;
    margin-bottom: 3.5mm;
    background: #F0FDF4;
    border: 1.4px solid #BBF7D0;
    border-radius: 15px;
    padding: 3.2mm 4.4mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 4mm;
  }}
  .promise-strip h5 {{
    font-size: 9.6pt;
    font-weight: 900;
    color: #166534;
    margin-bottom: 0.7mm;
  }}
  .promise-strip p {{
    font-size: 7.8pt;
    color: #15803D;
    line-height: 1.4;
    font-weight: 500;
  }}
  .promise-stat {{
    background: var(--green);
    color: #FFFFFF;
    padding: 2.2mm 4mm;
    border-radius: 13px;
    text-align: center;
    flex-shrink: 0;
  }}
  .promise-stat .n {{ font-size: 14pt; font-weight: 900; line-height: 1; }}
  .promise-stat .l {{ font-size: 6.4pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; margin-top: 0.5mm; }}

  /* =========================================================
     PAGE 3 — PROGRAMS, NEP AGE GUIDE & WEEKLY SCHEDULE
     ========================================================= */
  .p3-bg {{
    background:
      radial-gradient(circle at 12% 8%, rgba(14, 165, 233, 0.14) 0%, transparent 32%),
      radial-gradient(circle at 88% 85%, rgba(250, 204, 21, 0.16) 0%, transparent 34%),
      #FFFDF7;
  }}
  .journey-art-card {{
    margin-top: 2.8mm;
    border-radius: 16px;
    overflow: hidden;
    position: relative;
    height: 36mm;
    border: 2px solid #FFFFFF;
    box-shadow: 0 6px 18px rgba(13, 43, 107, 0.09);
  }}
  .journey-art-card img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 62%;
  }}
  .journey-art-overlay {{
    position: absolute;
    left: 4mm;
    top: 3.2mm;
    background: rgba(255, 255, 255, 0.93);
    border-radius: 999px;
    padding: 1.2mm 3.4mm;
    font-size: 7pt;
    font-weight: 800;
    color: var(--navy);
    box-shadow: 0 4px 12px rgba(13, 43, 107, 0.12);
    display: inline-flex;
    align-items: center;
    gap: 1.5mm;
  }}

  .stages-list {{
    display: flex;
    flex-direction: column;
    gap: 2.5mm;
    margin-top: 3.2mm;
  }}
  .stage-card {{
    display: grid;
    grid-template-columns: 29mm 1fr 27mm;
    gap: 3.5mm;
    align-items: center;
    background: #FFFFFF;
    border-radius: 14px;
    padding: 2.7mm 3.6mm;
    border: 1.4px solid rgba(13, 43, 107, 0.09);
    border-left: 5px solid var(--sc);
    box-shadow: 0 4px 12px rgba(13, 43, 107, 0.045);
  }}
  .stage-age-box {{
    background: var(--sbg);
    border-radius: 13px;
    padding: 2.3mm 2.5mm;
    text-align: center;
  }}
  .stage-age-box .yrs {{
    font-size: 13pt;
    font-weight: 900;
    color: var(--sc-dark, var(--navy));
    line-height: 1.05;
  }}
  .stage-age-box .lbl {{
    font-size: 6.4pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: #475569;
    margin-top: 0.6mm;
  }}
  .stage-body h3 {{
    font-size: 12pt;
    font-weight: 900;
    color: var(--navy);
    display: flex;
    align-items: center;
    gap: 2mm;
  }}
  .stage-body h3 .mini-pill {{
    font-size: 6.4pt;
    font-weight: 800;
    padding: 0.7mm 2.2mm;
    border-radius: 999px;
    background: var(--sbg);
    color: var(--sc-dark, var(--navy));
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }}
  .stage-body p {{
    font-size: 7.9pt;
    color: #475569;
    line-height: 1.42;
    margin-top: 0.9mm;
    font-weight: 500;
  }}
  .stage-tags {{
    display: flex;
    flex-wrap: wrap;
    gap: 1.3mm;
    margin-top: 1.4mm;
  }}
  .stage-tag {{
    font-size: 6.5pt;
    font-weight: 700;
    color: var(--navy);
    background: #F1F5F9;
    padding: 0.6mm 2mm;
    border-radius: 999px;
  }}
  .stage-time {{
    text-align: right;
    border-left: 1px dashed #CBD5E1;
    padding-left: 3mm;
  }}
  .stage-time .days {{
    font-size: 7.2pt;
    font-weight: 800;
    color: var(--navy);
  }}
  .stage-time .hrs {{
    font-size: 7.1pt;
    font-weight: 700;
    color: var(--orange-dark);
    margin-top: 0.7mm;
    white-space: nowrap;
  }}
  .stage-time .sub {{
    font-size: 6.3pt;
    color: #64748B;
    font-weight: 600;
    margin-top: 0.4mm;
  }}

  .nep-note {{
    margin-top: 2.6mm;
    font-size: 7.2pt;
    color: #475569;
    font-weight: 600;
    background: #F8FAFC;
    border: 1px dashed #CBD5E1;
    border-radius: 10px;
    padding: 1.9mm 3.4mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .nep-note strong {{ color: var(--navy); }}

  /* Weekly Schedule Section */
  .sched-section {{
    margin-top: 3.2mm;
  }}
  .sched-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 3mm;
    margin-top: 2mm;
  }}
  .sched-card {{
    border-radius: 14px;
    padding: 3mm 3.3mm;
    border: 1.4px solid rgba(13, 43, 107, 0.1);
    background: #FFFFFF;
  }}
  .sched-card.navy {{
    background: linear-gradient(155deg, var(--navy-deep), var(--navy));
    color: #FFFFFF;
    border-color: var(--navy);
  }}
  .sched-card.amber {{
    background: linear-gradient(155deg, #FFFBEB, #FEF3C7);
    border-color: #FCD34D;
  }}
  .sched-card.green {{
    background: linear-gradient(155deg, #F0FDF4, #DCFCE7);
    border-color: #86EFAC;
  }}
  .sched-days {{
    font-size: 7pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    opacity: 0.85;
    display: flex;
    align-items: center;
    gap: 1.4mm;
  }}
  .sched-card h4 {{
    font-size: 10.6pt;
    font-weight: 900;
    margin-top: 1.1mm;
    color: var(--navy);
  }}
  .sched-card.navy h4 {{ color: #FFFFFF; }}
  .sched-card .hours {{
    font-size: 9pt;
    font-weight: 800;
    color: var(--orange-dark);
    margin-top: 0.7mm;
  }}
  .sched-card.navy .hours {{ color: var(--yellow); }}
  .sched-card.green .hours {{ color: #166534; }}
  .sched-card p {{
    font-size: 7.2pt;
    line-height: 1.4;
    color: #475569;
    margin-top: 1mm;
    font-weight: 500;
  }}
  .sched-card.navy p {{ color: #DBEAFE; }}

  /* WhatsApp Updates Callout */
  .wa-strip {{
    margin-top: auto;
    margin-bottom: 3.2mm;
    background: #FFFFFF;
    border: 1.6px solid #86EFAC;
    border-radius: 14px;
    padding: 2.8mm 4mm;
    display: flex;
    align-items: center;
    gap: 3.5mm;
    box-shadow: 0 4px 14px rgba(22, 163, 74, 0.08);
  }}
  .wa-ico-circle {{
    width: 11mm;
    height: 11mm;
    border-radius: 14px;
    background: var(--green);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .wa-strip h5 {{
    font-size: 9.8pt;
    font-weight: 900;
    color: var(--navy);
  }}
  .wa-strip p {{
    font-size: 7.8pt;
    color: #475569;
    margin-top: 0.5mm;
    font-weight: 500;
    line-height: 1.38;
  }}
  .wa-pill-right {{
    margin-left: auto;
    background: var(--green-soft);
    color: #166534;
    font-size: 7pt;
    font-weight: 800;
    padding: 1.4mm 3mm;
    border-radius: 999px;
    white-space: nowrap;
    flex-shrink: 0;
  }}

  /* =========================================================
     PAGE 4 — LEARNING WORLD & 3 GRAND EVENTS WITH PARENTS
     ========================================================= */
  .p4-bg {{
    background: #FFFDF7;
  }}
  .p4-hero {{
    display: grid;
    grid-template-columns: 1.05fr 0.95fr;
    gap: 4.5mm;
    align-items: center;
    margin-top: 1mm;
  }}
  .p4-art-box {{
    border-radius: 18px;
    overflow: hidden;
    background: #FFFBF0;
    border: 1.5px solid #FDE68A;
    padding: 1.5mm;
    box-shadow: 0 6px 18px rgba(249, 115, 22, 0.08);
  }}
  .p4-art-box img {{
    width: 100%;
    height: 36mm;
    object-fit: cover;
    object-position: center bottom;
    border-radius: 12px;
    mix-blend-mode: multiply;
  }}
  .phonics-pill {{
    margin-top: 2.2mm;
    display: inline-flex;
    align-items: center;
    gap: 1.8mm;
    background: linear-gradient(125deg, var(--navy), #1E40AF);
    color: #FFFFFF;
    padding: 1.5mm 3.2mm;
    border-radius: 11px;
    font-size: 7.5pt;
    font-weight: 800;
  }}
  .phonics-pill span.y {{ color: var(--yellow); }}

  /* 2 x 5 Enrichment Grid */
  .enrich-grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 2.2mm;
    margin-top: 3mm;
  }}
  .enrich-card {{
    display: flex;
    align-items: flex-start;
    gap: 2.6mm;
    background: #FFFFFF;
    border-radius: 13px;
    padding: 2.35mm 3mm;
    border: 1.3px solid rgba(13, 43, 107, 0.08);
    box-shadow: 0 3px 10px rgba(13, 43, 107, 0.035);
  }}
  .enrich-card.featured {{
    background: linear-gradient(135deg, #EFF6FF, #DBEAFE);
    border-color: #93C5FD;
  }}
  .enrich-ico {{
    width: 8.2mm;
    height: 8.2mm;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    background: var(--ebg);
  }}
  .enrich-card h4 {{
    font-size: 8.6pt;
    font-weight: 900;
    color: var(--navy);
    line-height: 1.15;
  }}
  .enrich-card p {{
    font-size: 6.95pt;
    line-height: 1.34;
    color: #475569;
    margin-top: 0.4mm;
    font-weight: 500;
  }}

  /* 3 Grand Events with Parents */
  .events-box {{
    margin-top: 3.4mm;
    background: linear-gradient(180deg, #FFFBEB 0%, #FEF3C7 100%);
    border: 1.8px solid #FCD34D;
    border-radius: 18px;
    padding: 3.2mm 3.8mm 3.4mm;
    box-shadow: 0 8px 20px rgba(245, 158, 11, 0.12);
  }}
  .events-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 1.8mm;
  }}
  .events-head h3 {{
    font-size: 12.6pt;
    font-weight: 900;
    color: var(--navy);
    letter-spacing: -0.02em;
  }}
  .events-head h3 span {{ color: var(--orange-dark); }}
  .events-badge {{
    background: var(--orange);
    color: #FFFFFF;
    font-size: 6.6pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    padding: 1.1mm 2.8mm;
    border-radius: 999px;
  }}
  .events-art {{
    width: 100%;
    height: 36mm;
    object-fit: cover;
    object-position: center;
    border-radius: 12px;
    mix-blend-mode: multiply;
  }}
  .events-3-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 2.6mm;
    margin-top: 2mm;
  }}
  .ev-card {{
    background: #FFFFFF;
    border-radius: 12px;
    padding: 2.3mm 2.7mm;
    text-align: center;
    border-top: 3.5px solid var(--evc);
    box-shadow: 0 4px 10px rgba(13, 43, 107, 0.06);
  }}
  .ev-card .with-p {{
    font-size: 6pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--evc);
  }}
  .ev-card h4 {{
    font-size: 9.2pt;
    font-weight: 900;
    color: var(--navy);
    margin-top: 0.4mm;
  }}
  .ev-card p {{
    font-size: 6.65pt;
    color: #475569;
    line-height: 1.32;
    margin-top: 0.4mm;
    font-weight: 500;
  }}

  .year-round-strip {{
    margin-top: auto;
    margin-bottom: 3.2mm;
    background: var(--navy);
    color: #FFFFFF;
    border-radius: 12px;
    padding: 2.5mm 4mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 3mm;
  }}
  .year-round-strip strong {{
    font-size: 8.2pt;
    color: var(--yellow);
    white-space: nowrap;
  }}
  .year-round-strip span {{
    font-size: 7.4pt;
    color: #E2E8F0;
    font-weight: 600;
    text-align: right;
  }}

  /* =========================================================
     PAGE 5 — SAFE 2ND-FLOOR CAMPUS, TRANSPORT & DAY CARE
     ========================================================= */
  .p5-bg {{
    background:
      radial-gradient(circle at 86% 12%, rgba(22, 163, 74, 0.12) 0%, transparent 32%),
      radial-gradient(circle at 12% 85%, rgba(14, 165, 233, 0.14) 0%, transparent 36%),
      #FFFDF7;
  }}
  .safe-hero-card {{
    position: relative;
    margin-top: 2.8mm;
    border-radius: 18px;
    overflow: hidden;
    height: 55mm;
    border: 2px solid #FFFFFF;
    box-shadow: 0 10px 24px rgba(13, 43, 107, 0.11);
  }}
  .safe-hero-card img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 55%;
  }}
  .safe-float-chip {{
    position: absolute;
    bottom: 3mm;
    left: 3.5mm;
    background: rgba(13, 43, 107, 0.92);
    color: #FFFFFF;
    border-radius: 999px;
    padding: 1.4mm 3.4mm;
    font-size: 7.2pt;
    font-weight: 800;
    display: inline-flex;
    align-items: center;
    gap: 1.6mm;
    box-shadow: 0 6px 16px rgba(8, 30, 77, 0.28);
  }}
  .safe-float-chip.right {{
    left: auto;
    right: 3.5mm;
    background: var(--yellow);
    color: var(--navy);
  }}

  /* 10 Safety & Hygiene Cards (2 x 5) */
  .safety-grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 2.4mm;
    margin-top: 3.4mm;
  }}
  .safety-card {{
    display: flex;
    align-items: center;
    gap: 2.8mm;
    background: #FFFFFF;
    border-radius: 13px;
    padding: 2.5mm 3.1mm;
    border: 1.3px solid rgba(13, 43, 107, 0.08);
    box-shadow: 0 3px 10px rgba(13, 43, 107, 0.04);
  }}
  .safety-ico {{
    width: 9mm;
    height: 9mm;
    border-radius: 11px;
    background: var(--sfbg);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .safety-card h4 {{
    font-size: 8.7pt;
    font-weight: 900;
    color: var(--navy);
    line-height: 1.16;
  }}
  .safety-card p {{
    font-size: 6.95pt;
    color: #475569;
    line-height: 1.32;
    margin-top: 0.35mm;
    font-weight: 500;
  }}

  /* Transport Band (NO extra charge mention!) */
  .transport-band {{
    margin-top: 3.2mm;
    background: linear-gradient(120deg, #FEF9C3, #FDE68A);
    border: 1.6px solid #F59E0B;
    border-radius: 14px;
    padding: 3mm 4.2mm;
    display: flex;
    align-items: center;
    gap: 3.5mm;
  }}
  .transport-ico {{
    width: 10.5mm;
    height: 10.5mm;
    border-radius: 13px;
    background: var(--navy);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .transport-band h4 {{
    font-size: 10.2pt;
    font-weight: 900;
    color: var(--navy);
  }}
  .transport-band p {{
    font-size: 7.5pt;
    color: #78350F;
    font-weight: 600;
    margin-top: 0.4mm;
    line-height: 1.35;
  }}
  .transport-badge {{
    margin-left: auto;
    background: var(--navy);
    color: var(--yellow);
    font-size: 6.7pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    padding: 1.4mm 3mm;
    border-radius: 999px;
    white-space: nowrap;
  }}

  /* Day Care Spotlight */
  .daycare-card {{
    margin-top: auto;
    margin-bottom: 3.2mm;
    background: linear-gradient(135deg, var(--navy-deep), #143D92);
    color: #FFFFFF;
    border-radius: 16px;
    padding: 3.8mm 4.6mm;
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 4mm;
    align-items: center;
    box-shadow: 0 9px 22px rgba(13, 43, 107, 0.17);
  }}
  .daycare-eyebrow {{
    font-size: 6.9pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--yellow);
    margin-bottom: 0.8mm;
  }}
  .daycare-card h3 {{
    font-size: 14pt;
    font-weight: 900;
    line-height: 1.12;
  }}
  .daycare-card p {{
    font-size: 7.95pt;
    color: #DBEAFE;
    line-height: 1.44;
    margin-top: 1.2mm;
    font-weight: 500;
  }}
  .dc-highlights {{
    display: flex;
    flex-wrap: wrap;
    gap: 1.6mm;
    margin-top: 2.2mm;
  }}
  .dc-chip {{
    font-size: 6.9pt;
    font-weight: 700;
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.24);
    padding: 1mm 2.5mm;
    border-radius: 999px;
    color: #FFFFFF;
  }}
  .dc-time-box {{
    background: #FFFFFF;
    color: var(--navy);
    border-radius: 15px;
    padding: 3.4mm 4.2mm;
    text-align: center;
    min-width: 39mm;
  }}
  .dc-time-box .d {{
    font-size: 7pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--orange-dark);
  }}
  .dc-time-box .t {{
    font-size: 10.6pt;
    font-weight: 900;
    margin-top: 0.7mm;
    white-space: nowrap;
  }}
  .dc-time-box .a {{
    font-size: 7.4pt;
    font-weight: 700;
    color: var(--green);
    margin-top: 0.8mm;
  }}

  /* =========================================================
     PAGE 6 — UNIFORM, BAG, ADMISSION STEPS & CONNECT
     ========================================================= */
  .p6-bg {{
    background:
      radial-gradient(circle at 12% 14%, rgba(250, 204, 21, 0.18) 0%, transparent 32%),
      #FFFDF7;
  }}
  .uni-bag-grid {{
    display: grid;
    grid-template-columns: 1.34fr 0.66fr;
    gap: 3.5mm;
    margin-top: 2.8mm;
  }}
  .showcase-box {{
    background: #FFFFFF;
    border-radius: 16px;
    border: 1.4px solid rgba(13, 43, 107, 0.09);
    box-shadow: 0 5px 15px rgba(13, 43, 107, 0.05);
    padding: 3mm 3.4mm;
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
  }}
  .showcase-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 1.8mm;
  }}
  .showcase-head h3 {{
    font-size: 10pt;
    font-weight: 900;
    color: var(--navy);
  }}
  .showcase-head .tag {{
    font-size: 6.2pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    padding: 0.7mm 2.1mm;
    border-radius: 999px;
    background: #FFF7ED;
    color: var(--orange-dark);
    border: 1px solid #FDBA74;
  }}
  .showcase-img-wrap {{
    flex: none;
    border-radius: 12px;
    background: {uni_bg_hex};
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    padding: 0;
    height: 55mm;
  }}
  .showcase-img-wrap.bag-wrap {{
    background: linear-gradient(180deg, #ECF1F7 0%, #E7EDF5 100%);
  }}
  .showcase-img-wrap img.uni {{
    width: 100%;
    height: 100%;
    object-fit: contain;
  }}
  .showcase-img-wrap img.bag {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 48%;
  }}
  .showcase-note {{
    font-size: 6.85pt;
    color: #475569;
    font-weight: 600;
    line-height: 1.34;
    margin-top: 1.5mm;
    text-align: center;
  }}
  .swatch-row {{
    display: flex;
    justify-content: center;
    gap: 1.8mm;
    margin-top: 1.2mm;
  }}
  .swatch {{
    display: inline-flex;
    align-items: center;
    gap: 1mm;
    font-size: 6.1pt;
    font-weight: 700;
    color: var(--navy);
    background: #F1F5F9;
    padding: 0.5mm 1.8mm;
    border-radius: 999px;
  }}
  .swatch i {{
    width: 2.1mm;
    height: 2.1mm;
    border-radius: 50%;
    display: inline-block;
    border: 0.6px solid rgba(0,0,0,0.12);
  }}

  /* Admission 4-Step Journey */
  .adm-section {{
    margin-top: 3.6mm;
  }}
  .steps-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 2.6mm;
    margin-top: 2mm;
  }}
  .step-card {{
    background: #FFFFFF;
    border-radius: 13px;
    padding: 2.7mm 2.6mm;
    border: 1.3px solid rgba(13, 43, 107, 0.08);
    border-top: 3.5px solid var(--stc);
    text-align: center;
    box-shadow: 0 3px 10px rgba(13, 43, 107, 0.04);
  }}
  .step-num {{
    width: 6.8mm;
    height: 6.8mm;
    border-radius: 50%;
    background: var(--stc);
    color: #FFFFFF;
    font-size: 8.6pt;
    font-weight: 900;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 1.2mm;
  }}
  .step-card h4 {{
    font-size: 8.4pt;
    font-weight: 900;
    color: var(--navy);
  }}
  .step-card p {{
    font-size: 6.65pt;
    color: #475569;
    line-height: 1.32;
    margin-top: 0.45mm;
    font-weight: 500;
  }}

  /* Documents Checklist */
  .docs-box {{
    margin-top: 2.8mm;
    background: #F0F9FF;
    border: 1.4px solid #BAE6FD;
    border-radius: 13px;
    padding: 2.4mm 3.4mm;
  }}
  .docs-box-title {{
    font-size: 7.2pt;
    font-weight: 900;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--navy);
    margin-bottom: 1.3mm;
  }}
  .docs-pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 1.5mm;
  }}
  .doc-pill {{
    display: inline-flex;
    align-items: center;
    gap: 1.1mm;
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 999px;
    padding: 0.85mm 2.4mm;
    font-size: 6.85pt;
    font-weight: 700;
    color: var(--navy);
  }}

  /* Connect & Visit Hub (Bold Closing Navy Block) */
  .connect-hub {{
    margin-top: auto;
    margin-bottom: 4.5mm;
    background: linear-gradient(145deg, var(--navy-deep) 0%, var(--navy) 62%, #154096 100%);
    color: #FFFFFF;
    border-radius: 18px;
    padding: 4.4mm 5mm 4.8mm;
    box-shadow: 0 12px 26px rgba(8, 30, 77, 0.22);
    position: relative;
    overflow: hidden;
    flex-shrink: 0;
  }}
  .connect-hub::before {{
    content: '';
    position: absolute;
    width: 60mm;
    height: 60mm;
    border-radius: 50%;
    background: rgba(250, 204, 21, 0.12);
    top: -28mm;
    right: -18mm;
  }}
  .connect-top {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 3.5mm;
    padding-bottom: 3mm;
    border-bottom: 1px solid rgba(255, 255, 255, 0.16);
    position: relative;
    z-index: 2;
  }}
  .connect-logo-card {{
    background: #FFFFFF;
    border-radius: 12px;
    padding: 1.8mm 3.2mm;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.5mm;
    flex-shrink: 0;
  }}
  .connect-logo-card img.lm {{ height: 8.2mm; width: auto; }}
  .connect-logo-card img.ls {{ height: 2.3mm; width: auto; }}
  .connect-cta-copy {{
    flex: 1;
    padding-left: 1.5mm;
  }}
  .connect-cta-copy h3 {{
    font-size: 14.5pt;
    font-weight: 900;
    line-height: 1.08;
    color: #FFFFFF;
  }}
  .connect-cta-copy h3 span {{ color: var(--yellow); }}
  .connect-cta-copy p {{
    font-size: 7.5pt;
    color: #DBEAFE;
    margin-top: 0.7mm;
    font-weight: 500;
  }}
  .connect-body {{
    display: grid;
    grid-template-columns: 1.15fr 0.85fr;
    gap: 4mm;
    margin-top: 3mm;
    align-items: center;
    position: relative;
    z-index: 2;
  }}
  .contact-list {{
    display: flex;
    flex-direction: column;
    gap: 1.7mm;
  }}
  .c-row {{
    display: flex;
    align-items: flex-start;
    gap: 2mm;
    font-size: 7.3pt;
    line-height: 1.32;
    color: #EFF6FF;
    font-weight: 600;
  }}
  .c-row strong {{
    color: var(--yellow);
    font-weight: 800;
  }}
  .c-ico {{
    width: 5.6mm;
    height: 5.6mm;
    border-radius: 7px;
    background: rgba(255, 255, 255, 0.14);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 0.1mm;
  }}
  .cta-buttons {{
    display: flex;
    flex-wrap: wrap;
    gap: 1.7mm;
    margin-top: 2.3mm;
  }}
  .cta-btn {{
    display: inline-flex;
    align-items: center;
    gap: 1.3mm;
    padding: 1.5mm 3mm;
    border-radius: 999px;
    font-size: 7pt;
    font-weight: 800;
    color: #FFFFFF;
    background: var(--green);
  }}
  .cta-btn.orange {{ background: var(--orange); }}
  .cta-btn.white {{ background: #FFFFFF; color: var(--navy); }}

  .qr-trio {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 2mm;
  }}
  .qr-item {{
    background: #FFFFFF;
    border-radius: 11px;
    padding: 1.9mm 1.5mm 1.7mm;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.14);
  }}
  .qr-item svg {{
    width: 18mm;
    height: 18mm;
    display: block;
  }}
  .qr-item .qlbl {{
    font-size: 6.1pt;
    font-weight: 900;
    color: var(--navy);
    margin-top: 0.9mm;
    line-height: 1.15;
  }}
  .qr-item .qsub {{
    font-size: 5.5pt;
    font-weight: 700;
    color: var(--orange-dark);
  }}

  .p6-foot-note {{
    position: absolute;
    left: 11.5mm;
    right: 11.5mm;
    bottom: 4.5mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 6.6pt;
    font-weight: 700;
    color: #64748B;
    border-top: 1px solid rgba(13, 43, 107, 0.09);
    padding-top: 1.6mm;
  }}
  .p6-foot-note .motto {{
    color: var(--navy);
    font-weight: 800;
  }}
</style>
</head>
<body>

<!-- =========================================================
     PAGE 1: STORYBOOK COVER
     ========================================================= -->
<section class="page cover-page" id="page-1">
  <img class="cover-bg" src="{cover_uri}" alt="Storybook sky and hills" />

  <div class="cover-tag-floating left">Kasindra, Ahmedabad</div>
  <div class="cover-tag-floating">Parent Brochure</div>

  <div class="cover-overlay">
    <div class="cover-logo-wrap">
      <img class="logo-hero" src="{logo_main_uri}" alt="Hugs and Giggles" />
      <div class="cover-subs">
        <img src="{logo_sub1_uri}" alt="Pre-Primary School" />
        <span class="sep"></span>
        <img src="{logo_sub2_uri}" alt="Day Care Facility" />
      </div>
    </div>

    <div class="cover-admission-badge">
      {ico("sparkle", "#FEF08A", 18)}
      <span>ADMISSION OPEN</span>
      {ico("sparkle", "#FEF08A", 18)}
    </div>

    <h1 class="cover-headline">Where Little Minds<br /><span class="hl">Play, Learn</span> &amp; Thrive!</h1>

    <div class="cover-motto">Play &bull; Learn &bull; Explore &bull; Grow</div>

    <div class="cover-programs-row">
      <span class="cover-prog-chip">Playgroup</span>
      <span class="cover-prog-chip">Nursery</span>
      <span class="cover-prog-chip">Junior KG</span>
      <span class="cover-prog-chip">Senior KG</span>
      <span class="cover-prog-chip dc">Day Care Facility</span>
    </div>
  </div>

  <div class="cover-mascots">
    <img src="{boy_uri}" alt="Hugs and Giggles boy mascot" />
    <img class="girl" src="{girl_uri}" alt="Hugs and Giggles girl mascot" />
  </div>

  <div class="cover-bottom-bar">
    <div class="cover-bar-left">
      <div class="loc">{ico("pin", "#FACC15", 13)} <span>{ADDRESS_FULL}</span></div>
      <a class="web" href="{WEBSITE_URL}">{ico("globe", "#FACC15", 12)} <span>hugsandgigglespreschool.netlify.app</span></a>
    </div>
    <a class="cover-bar-phone" href="{WA_URL}">
      {ico("phone", "#0D2B6B", 15)}
      <span>{PHONE_DISPLAY}</span>
    </a>
  </div>
</section>

<!-- =========================================================
     PAGE 2: WELCOME, FOUNDER, VISION & 10:1 RATIO
     ========================================================= -->
<section class="page p2-bg" id="page-2">
  <div class="p-inner">
    {page_header(logo_main_uri, "About Us & Leadership", "#F97316")}

    <div>
      <div class="eyebrow">{ico("heart", "#EA580C", 13)} A Warm Welcome to Our Family</div>
      <h2 class="section-title">Building Confident, Happy <span class="orange">Little Learners</span></h2>
      <p class="section-sub">At Hugs and Giggles, childhood is celebrated with warmth, curiosity, and purposeful play — giving every child a joyful, pressure-free start to lifelong learning.</p>
    </div>

    <div class="founder-hero">
      <div class="founder-arch">
        <img src="{founder_uri}" alt="Harsha Lakhani, Founder" />
      </div>
      <div>
        <div class="eyebrow" style="margin-bottom:0.8mm;">Meet Our Founder</div>
        <div class="founder-name">Harsha Lakhani</div>
        <div class="founder-role">Founder &amp; Dedicated Early-Childhood Educator</div>
        <div class="cred-row">
          <span class="cred-chip">M.Com., B.Ed. (Child Psychology)</span>
          <span class="cred-chip">Led Podar Jumbo Kids, Gota</span>
          <span class="cred-chip amber">Educator Since 2014</span>
        </div>
        <p class="founder-copy">With over a decade of hands-on preschool leadership and deep training in child psychology, Harsha Lakhani personally guides curriculum quality, teacher warmth, and every child’s daily comfort — ensuring families feel heard, supported, and completely at ease.</p>
        <div class="founder-quote">
          “Strong foundations aren’t built with pressure — they’re built when a child feels safe, loved, curious, and excited to walk into school every morning.”
          <div class="founder-sig">— Harsha Lakhani, Founder</div>
        </div>
      </div>
    </div>

    <div class="vm-grid">
      <div class="vm-card vision">
        <div class="vm-head">
          <div class="vm-icon">{ico("eye", "#0EA5E9", 18)}</div>
          <h3>Our Vision</h3>
        </div>
        <p>To nurture joyful, curious, and kind young minds who step into primary school with strong language skills, emotional confidence, independent habits, and a lifelong love for learning.</p>
      </div>
      <div class="vm-card mission">
        <div class="vm-head">
          <div class="vm-icon">{ico("target", "#F97316", 18)}</div>
          <h3>Our Mission</h3>
        </div>
        <p>To provide a safe, loving, screen-free Pre-Primary &amp; Day Care space where phonics-based learning, creative play, personal attention, and strong parent partnerships help every child bloom at their own pace.</p>
      </div>
    </div>

    <div class="ratio-band">
      <div class="ratio-badge">
        <div class="big">10:1</div>
        <div class="sm">Student–Teacher</div>
      </div>
      <div class="ratio-text">
        <h4>Small Batch Size. Real Personal Attention.</h4>
        <p>Every classroom keeps a thoughtful <strong>10:1 Student–Teacher Ratio</strong> so teachers genuinely notice every child’s speech, habits, strengths, and comfort — never leaving a shy learner behind.</p>
      </div>
      <div class="ratio-pills">
        <div class="ratio-pill">{ico("check", "#FACC15", 13)} Individual Pace</div>
        <div class="ratio-pill">{ico("check", "#FACC15", 13)} Calm Classrooms</div>
        <div class="ratio-pill">{ico("check", "#FACC15", 13)} Daily Care &amp; Bond</div>
      </div>
    </div>

    <div class="pillars-wrap">
      <div class="pillars-title">Our 4 Guiding Pillars</div>
      <div class="pillars-grid">
        <div class="pillar-card" style="--pc:#0EA5E9; --pbg:#E0F2FE;">
          <div class="pillar-dot">{ico("puzzle", "#0284C7", 19)}</div>
          <h4>Play</h4>
          <p>Purposeful indoor play, movement, and games that spark natural joy every day.</p>
        </div>
        <div class="pillar-card" style="--pc:#16A34A; --pbg:#DCFCE7;">
          <div class="pillar-dot">{ico("book", "#15803D", 19)}</div>
          <h4>Learn</h4>
          <p>Phonics-first literacy, early numeracy, and clear concepts built without stress.</p>
        </div>
        <div class="pillar-card" style="--pc:#F97316; --pbg:#FFEDD5;">
          <div class="pillar-dot">{ico("compass", "#EA580C", 19)}</div>
          <h4>Explore</h4>
          <p>Hands-on art, nature, storytelling, sensory discovery, and field trips.</p>
        </div>
        <div class="pillar-card" style="--pc:#0D2B6B; --pbg:#DBEAFE;">
          <div class="pillar-dot">{ico("star", "#0D2B6B", 19)}</div>
          <h4>Grow</h4>
          <p>Good habits, kindness, speaking confidence, and school-ready independence.</p>
        </div>
      </div>
    </div>

    <div class="promise-strip">
      <div>
        <h5>Why Early Childhood Matters Most</h5>
        <p>The foundational years build a child’s language, social warmth, emotional regulation, and curiosity for life. We partner closely with parents at every milestone — keeping your child’s learning transparent and joyful.</p>
      </div>
      <div class="promise-stat">
        <div class="n">2–6</div>
        <div class="l">Formative Years</div>
      </div>
    </div>

    {page_footer(2)}
  </div>
</section>

<!-- =========================================================
     PAGE 3: PROGRAMS, NEP AGE GUIDE & WEEKLY SCHEDULE
     ========================================================= -->
<section class="page p3-bg" id="page-3">
  <div class="p-inner">
    {page_header(logo_main_uri, "Programs & Weekly Schedule", "#0EA5E9")}

    <div>
      <div class="eyebrow">{ico("compass", "#0284C7", 13)} NEP 2020 Foundational Journey</div>
      <h2 class="section-title">Programs Designed for <span class="orange">Every Little Step</span></h2>
      <p class="section-sub">From a gentle first classroom hello to confident primary-school readiness — every stage blends phonics, joyful activities, and caring guidance.</p>
    </div>

    <div class="journey-art-card">
      <img src="{journey_uri}" alt="Early learning journey bridge" />
      <div class="journey-art-overlay">{ico("sparkle", "#F97316", 13)} Stepping Stones from Ages 2 to 6 &bull; Plus Full-Day Care (2+ Years)</div>
    </div>

    <div class="stages-list">
      <div class="stage-card" style="--sc:#0EA5E9; --sc-dark:#0369A1; --sbg:#E0F2FE;">
        <div class="stage-age-box">
          <div class="yrs">2–3 yrs</div>
          <div class="lbl">Age Group</div>
        </div>
        <div class="stage-body">
          <h3>Playgroup <span class="mini-pill">Gentle Start</span></h3>
          <p>Warm settling-in through sensory play, music, rhymes, phonics sound awareness, pre-writing strokes, shapes, colours, fruits, and social sharing.</p>
          <div class="stage-tags">
            <span class="stage-tag">Sensory Play</span>
            <span class="stage-tag">First Sounds</span>
            <span class="stage-tag">Motor Skills</span>
            <span class="stage-tag">Social Bonding</span>
          </div>
        </div>
        <div class="stage-time">
          <div class="days">Mon – Fri</div>
          <div class="hrs">8:30 AM – 12:30 PM</div>
          <div class="sub">10:1 Ratio</div>
        </div>
      </div>

      <div class="stage-card" style="--sc:#16A34A; --sc-dark:#15803D; --sbg:#DCFCE7;">
        <div class="stage-age-box">
          <div class="yrs">3–4 yrs</div>
          <div class="lbl">Age Group</div>
        </div>
        <div class="stage-body">
          <h3>Nursery <span class="mini-pill">Curious Minds</span></h3>
          <p>Structured phonics letter sounds, joyful vocabulary, number concepts, patterns, art &amp; craft, storytelling, and confident classroom communication.</p>
          <div class="stage-tags">
            <span class="stage-tag">Phonics A–Z</span>
            <span class="stage-tag">Early Numbers</span>
            <span class="stage-tag">Art &amp; Craft</span>
            <span class="stage-tag">Speech Habits</span>
          </div>
        </div>
        <div class="stage-time">
          <div class="days">Mon – Fri</div>
          <div class="hrs">8:30 AM – 12:30 PM</div>
          <div class="sub">10:1 Ratio</div>
        </div>
      </div>

      <div class="stage-card" style="--sc:#F97316; --sc-dark:#C2410C; --sbg:#FFEDD5;">
        <div class="stage-age-box">
          <div class="yrs">4–5 yrs</div>
          <div class="lbl">Age Group</div>
        </div>
        <div class="stage-body">
          <h3>Junior KG <span class="mini-pill">Confident Explorers</span></h3>
          <p>Phonics blending &amp; early reading, Hindi Swar introduction, nature &amp; animal world, hands-on math logic, teamwork, and everyday independence.</p>
          <div class="stage-tags">
            <span class="stage-tag">Phonics Blending</span>
            <span class="stage-tag">Hindi Swar</span>
            <span class="stage-tag">Nature World</span>
            <span class="stage-tag">Early Math</span>
          </div>
        </div>
        <div class="stage-time">
          <div class="days">Mon – Fri</div>
          <div class="hrs">8:30 AM – 12:30 PM</div>
          <div class="sub">10:1 Ratio</div>
        </div>
      </div>

      <div class="stage-card" style="--sc:#0D2B6B; --sc-dark:#0D2B6B; --sbg:#DBEAFE;">
        <div class="stage-age-box">
          <div class="yrs">5–6 yrs</div>
          <div class="lbl">Age Group</div>
        </div>
        <div class="stage-body">
          <h3>Senior KG <span class="mini-pill">School Ready</span></h3>
          <p>Fluent reading readiness with phonics &amp; sight words, Hindi Varnmala, early arithmetic &amp; tables, general awareness, and confident stage expression.</p>
          <div class="stage-tags">
            <span class="stage-tag">Sight Words</span>
            <span class="stage-tag">Hindi Varnmala</span>
            <span class="stage-tag">Math Readiness</span>
            <span class="stage-tag">Stage Confidence</span>
          </div>
        </div>
        <div class="stage-time">
          <div class="days">Mon – Fri</div>
          <div class="hrs">8:30 AM – 12:30 PM</div>
          <div class="sub">10:1 Ratio</div>
        </div>
      </div>

      <div class="stage-card" style="--sc:#EAB308; --sc-dark:#854D0E; --sbg:#FEF9C3;">
        <div class="stage-age-box">
          <div class="yrs">2+ yrs</div>
          <div class="lbl">Age Group</div>
        </div>
        <div class="stage-body">
          <h3>Day Care Facility <span class="mini-pill">Working Parents</span></h3>
          <p>Warm, safe, screen-free full-day care with supervised play, gentle routines, caring female staff, and constant CCTV security — like a second home.</p>
          <div class="stage-tags">
            <span class="stage-tag">Screen-Free</span>
            <span class="stage-tag">Guided Play</span>
            <span class="stage-tag">Rest &amp; Care</span>
            <span class="stage-tag">24×7 CCTV</span>
          </div>
        </div>
        <div class="stage-time">
          <div class="days">Mon – Sat</div>
          <div class="hrs">8:30 AM – 6:30 PM</div>
          <div class="sub">Flexible Care</div>
        </div>
      </div>
    </div>

    <div class="nep-note">
      <span><strong>Age Eligibility Note:</strong> Aligned with NEP 2020 / Gujarat pre-primary norms (general cut-off date: <strong>1st June</strong>).</span>
      <span>Contact office for exact eligibility</span>
    </div>

    <div class="sched-section">
      <div class="pillars-title" style="margin-bottom:0;">Weekly School &amp; Day Care Schedule</div>
      <div class="sched-grid">
        <div class="sched-card navy">
          <div class="sched-days">{ico("calendar", "#FACC15", 12)} Monday – Friday</div>
          <h4>Pre-Primary School</h4>
          <div class="hours">8:30 AM – 12:30 PM</div>
          <p>Playgroup, Nursery, Junior KG &amp; Senior KG regular learning, daily assembly, phonics &amp; activities.</p>
        </div>
        <div class="sched-card amber">
          <div class="sched-days">{ico("star", "#B45309", 12)} Saturdays</div>
          <h4>Special Sessions</h4>
          <div class="hours">Activity &amp; Support Days</div>
          <p>Reserved for special remedial classes, joyful school events, parent engagements, and functions.</p>
        </div>
        <div class="sched-card green">
          <div class="sched-days">{ico("home_heart", "#15803D", 12)} Monday – Saturday</div>
          <h4>Day Care Facility</h4>
          <div class="hours">8:30 AM – 6:30 PM</div>
          <p>Open six days a week to give working parents dependable, warm, and secure full-day child care.</p>
        </div>
      </div>
    </div>

    <div class="wa-strip">
      <div class="wa-ico-circle">{ico("whatsapp", "#FFFFFF", 20)}</div>
      <div>
        <h5>Daily Classwork Updates &amp; Photos on WhatsApp</h5>
        <p>Stay connected to your child’s day! Parents receive daily classwork updates and joyful classroom photos directly on WhatsApp — so you never miss a giggle, craft, or milestone.</p>
      </div>
      <div class="wa-pill-right">Every Single Day</div>
    </div>

    {page_footer(3)}
  </div>
</section>

<!-- =========================================================
     PAGE 4: LEARNING WORLD & 3 GRAND EVENTS WITH PARENTS
     ========================================================= -->
<section class="page p4-bg" id="page-4">
  <div class="p-inner">
    {page_header(logo_main_uri, "Learning & Celebrations", "#16A34A")}

    <div class="p4-hero">
      <div>
        <div class="eyebrow">{ico("sparkle", "#EA580C", 13)} Beyond Ordinary Classrooms</div>
        <h2 class="section-title">Joyful Learning, <span class="green">Every Single Day</span></h2>
        <p class="section-sub">Our curriculum weaves strong academic foundations with movement, mindfulness, creativity, real-world discovery, and festive joy — all age-appropriate and stress-free.</p>
        <div class="phonics-pill">
          {ico("book", "#FACC15", 15)}
          <span><span class="y">Phonics-Based Literacy</span> for ALL Pre-Primary Classes</span>
        </div>
      </div>
      <div class="p4-art-box">
        <img src="{corner_uri}" alt="Preschool learning corner illustration" />
      </div>
    </div>

    <div class="enrich-grid">
      <div class="enrich-card featured">
        <div class="enrich-ico" style="--ebg:#FFFFFF;">{ico("book", "#0D2B6B", 18)}</div>
        <div>
          <h4>Phonics-Based Literacy (All Classes)</h4>
          <p>Sound-first reading, speaking, and early spelling foundations that build natural language confidence from Playgroup to Senior KG.</p>
        </div>
      </div>
      <div class="enrich-card featured">
        <div class="enrich-ico" style="--ebg:#FFFFFF;">{ico("mic", "#EA580C", 18)}</div>
        <div>
          <h4>Daily Special Assembly Session</h4>
          <p>Joyful morning gatherings with prayers, rhymes, good manners, theme talks, and confidence-building mini-presentations.</p>
        </div>
      </div>
      <div class="enrich-card">
        <div class="enrich-ico" style="--ebg:#DCFCE7;">{ico("lotus", "#15803D", 18)}</div>
        <div>
          <h4>Yoga &amp; Mindfulness</h4>
          <p>Playful kid-friendly stretches, breathing games, balance, and calm focus habits woven into the weekly routine.</p>
        </div>
      </div>
      <div class="enrich-card">
        <div class="enrich-ico" style="--ebg:#FFEDD5;">{ico("palette", "#EA580C", 18)}</div>
        <div>
          <h4>Art, Craft &amp; Creativity</h4>
          <p>Painting, clay modelling, paper tearing, printing, and hands-on crafts that strengthen fine motor control and imagination.</p>
        </div>
      </div>
      <div class="enrich-card">
        <div class="enrich-ico" style="--ebg:#E0F2FE;">{ico("music", "#0284C7", 18)}</div>
        <div>
          <h4>Music, Rhythm &amp; Dance</h4>
          <p>Action songs, rhythmic instruments, free movement, and festive dance that energize listening and expression.</p>
        </div>
      </div>
      <div class="enrich-card">
        <div class="enrich-ico" style="--ebg:#FEF9C3;">{ico("puzzle", "#CA8A04", 18)}</div>
        <div>
          <h4>Sensory &amp; Early Math Play</h4>
          <p>Sorting, counting, puzzles, blocks, and playful logic games that turn numbers and shapes into fun discovery.</p>
        </div>
      </div>
      <div class="enrich-card">
        <div class="enrich-ico" style="--ebg:#DCFCE7;">{ico("compass", "#15803D", 18)}</div>
        <div>
          <h4>Field &amp; Educational Trips</h4>
          <p>Guided real-world outings connected to classroom themes — bringing curiosity, nature, and community helpers alive.</p>
        </div>
      </div>
      <div class="enrich-card">
        <div class="enrich-ico" style="--ebg:#FFEDD5;">{ico("sparkle", "#EA580C", 18)}</div>
        <div>
          <h4>Year-Round Celebrations</h4>
          <p>Every festival, colour day, special awareness day, and milestone celebrated joyfully to build cultural pride and friendship.</p>
        </div>
      </div>
      <div class="enrich-card">
        <div class="enrich-ico" style="--ebg:#DBEAFE;">{ico("sun", "#1D4ED8", 18)}</div>
        <div>
          <h4>Storytelling &amp; Rhymes</h4>
          <p>Expressive stories, puppets, and picture books that spark imagination, listening skills, and moral values.</p>
        </div>
      </div>
      <div class="enrich-card">
        <div class="enrich-ico" style="--ebg:#FCE7F3;">{ico("heart", "#BE185D", 18)}</div>
        <div>
          <h4>Life Skills &amp; Good Habits</h4>
          <p>Sharing, politeness, hygiene routines, tidy-up habits, and emotional kindness practiced every single day.</p>
        </div>
      </div>
    </div>

    <div class="events-box">
      <div class="events-head">
        <div>
          <h3>Our 3 Grand Events <span>with Parents</span></h3>
          <div style="font-size:7.6pt; color:#78350F; font-weight:600; margin-top:0.4mm;">Because your child’s proudest memories shine brightest when family celebrates together!</div>
        </div>
        <div class="events-badge">Signature Annual Highlights</div>
      </div>

      <img class="events-art" src="{events_uri}" alt="Sports Day, Navratri, and Annual Function illustration" />

      <div class="events-3-grid">
        <div class="ev-card" style="--evc:#0EA5E9;">
          <div class="with-p">With Parents</div>
          <h4>Sports Day</h4>
          <p>Playful races, mini obstacle fun, teamwork games, cheering stands, and proud medals for every little star!</p>
        </div>
        <div class="ev-card" style="--evc:#F97316;">
          <div class="with-p">With Parents</div>
          <h4>Navratri Celebration</h4>
          <p>Colourful traditional attire, joyful Garba &amp; Dandiya beats, marigold decor, and vibrant cultural bonding.</p>
        </div>
        <div class="ev-card" style="--evc:#0D2B6B;">
          <div class="with-p">With Parents</div>
          <h4>Annual Function</h4>
          <p>Music, dance, roleplay, and shining stage moments celebrating each child’s growth and confidence.</p>
        </div>
      </div>
    </div>

    <div class="year-round-strip">
      <strong>PLUS ALL YEAR LONG</strong>
      <span>Festival Celebrations &bull; Colour Days &bull; Theme Days &bull; Special Remedial Saturdays &bull; Daily WhatsApp Photo Updates</span>
    </div>

    {page_footer(4)}
  </div>
</section>

<!-- =========================================================
     PAGE 5: SAFE 2ND-FLOOR CAMPUS, TRANSPORT & DAY CARE
     ========================================================= -->
<section class="page p5-bg" id="page-5">
  <div class="p-inner">
    {page_header(logo_main_uri, "Safety, Hygiene & Day Care", "#0D2B6B")}

    <div>
      <div class="eyebrow">{ico("shield", "#16A34A", 13)} Complete Peace of Mind for Parents</div>
      <h2 class="section-title">A Safe, Hygienic &amp; <span class="green">Screen-Free</span> Campus</h2>
      <p class="section-sub">Located away from dusty ground-floor road noise on the 2nd Floor of Parthvi Prime — thoughtfully designed for toddler safety, comfort, and calm joyful learning.</p>
    </div>

    <div class="safe-hero-card">
      <img src="{safe_uri}" alt="Preschool van and bright indoor playroom illustration" />
      <div class="safe-float-chip">{ico("shield", "#FACC15", 13)} Hall 2, 2nd Floor &bull; Parthvi Prime, Opp. Kasindra Gate</div>
      <div class="safe-float-chip right">{ico("bus", "#0D2B6B", 13)} Transport Facility Available</div>
    </div>

    <div class="safety-grid">
      <div class="safety-card">
        <div class="safety-ico" style="--sfbg:#DBEAFE;">{ico("cctv", "#0D2B6B", 19)}</div>
        <div>
          <h4>24×7 CCTV Monitoring</h4>
          <p>Continuous camera coverage across classrooms, play zone, and entry points.</p>
        </div>
      </div>
      <div class="safety-card">
        <div class="safety-ico" style="--sfbg:#E0F2FE;">{ico("snow", "#0284C7", 19)}</div>
        <div>
          <h4>AC Classrooms</h4>
          <p>Bright, well-ventilated, temperature-controlled learning spaces year-round.</p>
        </div>
      </div>
      <div class="safety-card">
        <div class="safety-ico" style="--sfbg:#FFEDD5;">{ico("slide", "#EA580C", 19)}</div>
        <div>
          <h4>Indoor Play Area</h4>
          <p>Child-safe, cushioned play zone built for joyful active movement indoors.</p>
        </div>
      </div>
      <div class="safety-card">
        <div class="safety-ico" style="--sfbg:#E0F2FE;">{ico("droplet", "#0284C7", 19)}</div>
        <div>
          <h4>RO Drinking Water</h4>
          <p>Clean, purified drinking water readily accessible throughout the day.</p>
        </div>
      </div>
      <div class="safety-card">
        <div class="safety-ico" style="--sfbg:#DCFCE7;">{ico("wash", "#15803D", 19)}</div>
        <div>
          <h4>Child-Friendly Washrooms</h4>
          <p>Clean, toddler-sized washrooms maintained fresh with attentive supervision.</p>
        </div>
      </div>
      <div class="safety-card">
        <div class="safety-ico" style="--sfbg:#FEF9C3;">{ico("sparkles_clean", "#CA8A04", 19)}</div>
        <div>
          <h4>Daily Sanitization &amp; Pest Control</h4>
          <p>Hygienic daily cleaning of floors, toys &amp; surfaces plus regular pest control.</p>
        </div>
      </div>
      <div class="safety-card">
        <div class="safety-ico" style="--sfbg:#FEE2E2;">{ico("medkit", "#DC2626", 19)}</div>
        <div>
          <h4>Fire Extinguisher &amp; First-Aid Kit</h4>
          <p>Safety-ready campus equipped with fire safety tools and first-aid essentials.</p>
        </div>
      </div>
      <div class="safety-card">
        <div class="safety-ico" style="--sfbg:#FCE7F3;">{ico("users", "#BE185D", 19)}</div>
        <div>
          <h4>Trained Female Staff</h4>
          <p>Warm, attentive teachers and caregivers dedicated to gentle toddler care.</p>
        </div>
      </div>
      <div class="safety-card">
        <div class="safety-ico" style="--sfbg:#DCFCE7;">{ico("idcheck", "#15803D", 19)}</div>
        <div>
          <h4>Authorized Pick-up Verification</h4>
          <p>Strict parent/guardian handover protocol ensuring every child goes home safely.</p>
        </div>
      </div>
      <div class="safety-card">
        <div class="safety-ico" style="--sfbg:#DBEAFE;">{ico("noscreen", "#0D2B6B", 19)}</div>
        <div>
          <h4>Screen-Free Environment</h4>
          <p>Zero mobile or TV dependency — real human warmth, toys, books, and play.</p>
        </div>
      </div>
    </div>

    <div class="transport-band">
      <div class="transport-ico">{ico("bus", "#FACC15", 22)}</div>
      <div>
        <h4>Safe Transport Facility Available</h4>
        <p>Convenient school transport service is available for families across Kasindra and nearby areas, giving parents smooth, stress-free daily drop-offs and pick-ups.</p>
      </div>
      <div class="transport-badge">Available</div>
    </div>

    <div class="daycare-card">
      <div>
        <div class="daycare-eyebrow">{ico("home_heart", "#FACC15", 12)} Working-Parents Support</div>
        <h3>Caring &amp; Reliable Day Care Facility</h3>
        <p>A loving second home for your little one while you work with complete peace of mind. Structured play, calm rest routines, loving female caregivers, and full campus safety — open Monday to Saturday.</p>
        <div class="dc-highlights">
          <span class="dc-chip">Supervised Play</span>
          <span class="dc-chip">Screen-Free Care</span>
          <span class="dc-chip">Trained Female Staff</span>
          <span class="dc-chip">24×7 CCTV Security</span>
          <span class="dc-chip">Daily WhatsApp Updates</span>
        </div>
      </div>
      <div class="dc-time-box">
        <div class="d">Mon – Saturday</div>
        <div class="t">8:30 AM – 6:30 PM</div>
        <div class="a">Ages 2+ Years</div>
      </div>
    </div>

    {page_footer(5)}
  </div>
</section>

<!-- =========================================================
     PAGE 6: UNIFORM, BAG, ADMISSION STEPS & CONNECT
     ========================================================= -->
<section class="page p6-bg" id="page-6">
  <div class="p-inner">
    {page_header(logo_main_uri, "Uniform, Admissions & Connect", "#F97316")}

    <div>
      <div class="eyebrow">{ico("badge_check", "#EA580C", 13)} Proud Identity &amp; Easy Enrollment</div>
      <h2 class="section-title">Official Identity &amp; <span class="orange">Simple Admission</span></h2>
    </div>

    <div class="uni-bag-grid">
      <div class="showcase-box">
        <div class="showcase-head">
          <h3>Official School Uniform</h3>
          <span class="tag">Unisex Comfort Fit</span>
        </div>
        <div class="showcase-img-wrap">
          <img class="uni" src="{uniform_uri}" alt="Hugs and Giggles official uniform front and back" />
        </div>
        <div class="swatch-row">
          <span class="swatch"><i style="background:#F97316;"></i> Bright Orange Polo</span>
          <span class="swatch"><i style="background:#0D2B6B;"></i> Royal Navy Rib &amp; Jogger</span>
          <span class="swatch"><i style="background:#FFFFFF;"></i> White Tipped Trim &amp; Crest</span>
        </div>
        <div class="showcase-note">Breathable cotton-pique polo with H&amp;G shield crest, soft elastic ribbed jogger &amp; plain orange back — designed for active little learners.</div>
      </div>

      <div class="showcase-box">
        <div class="showcase-head">
          <h3>School Bag</h3>
          <span class="tag">Official Design</span>
        </div>
        <div class="showcase-img-wrap bag-wrap">
          <img class="bag" src="{bag_uri}" alt="Hugs and Giggles Sky Blue school bag" />
        </div>
        <div class="swatch-row">
          <span class="swatch"><i style="background:#0EA5E9;"></i> Sky</span>
          <span class="swatch"><i style="background:#FACC15;"></i> Yellow</span>
          <span class="swatch"><i style="background:#64748B;"></i> Grey</span>
        </div>
        <div class="showcase-note">Lightweight, toddler-friendly backpack featuring our cheerful mascots.</div>
      </div>
    </div>

    <div class="adm-section">
      <div class="pillars-title" style="margin-bottom:0;">4 Simple Steps to Join Hugs and Giggles</div>
      <div class="steps-grid">
        <div class="step-card" style="--stc:#0EA5E9;">
          <div class="step-num">1</div>
          <h4>Enquire</h4>
          <p>Call or message us on WhatsApp to check class eligibility &amp; timings.</p>
        </div>
        <div class="step-card" style="--stc:#F97316;">
          <div class="step-num">2</div>
          <h4>Campus Visit</h4>
          <p>Tour our 2nd-floor classrooms, play zone &amp; meet our Founder.</p>
        </div>
        <div class="step-card" style="--stc:#16A34A;">
          <div class="step-num">3</div>
          <h4>Submit Form</h4>
          <p>Complete the Admission Form along with the documents below.</p>
        </div>
        <div class="step-card" style="--stc:#0D2B6B;">
          <div class="step-num">4</div>
          <h4>Welcome!</h4>
          <p>Collect uniform details &amp; begin a joyful learning journey with us.</p>
        </div>
      </div>

      <div class="docs-box">
        <div class="docs-box-title">Documents Required for Admission</div>
        <div class="docs-pills">
          <span class="doc-pill">{ico("check", "#16A34A", 12)} Birth Certificate Copy</span>
          <span class="doc-pill">{ico("check", "#16A34A", 12)} Child’s Passport Photos (3)</span>
          <span class="doc-pill">{ico("check", "#16A34A", 12)} Parents’ ID Proof (Aadhaar)</span>
          <span class="doc-pill">{ico("check", "#16A34A", 12)} Residence Proof Copy</span>
          <span class="doc-pill">{ico("check", "#16A34A", 12)} Immunization / Vaccination Card</span>
        </div>
      </div>
    </div>

    <div class="connect-hub">
      <div class="connect-top">
        <div class="connect-logo-card">
          <img class="lm" src="{logo_main_uri}" alt="Hugs and Giggles" />
          <img class="ls" src="{logo_sub1_uri}" alt="Pre-Primary School" />
        </div>
        <div class="connect-cta-copy">
          <h3>Let’s Begin Your Child’s <span>Happy Journey!</span></h3>
          <p>Tap any button below or scan a QR code to chat on WhatsApp, get directions, or visit our website.</p>
        </div>
      </div>

      <div class="connect-body">
        <div>
          <div class="contact-list">
            <div class="c-row">
              <div class="c-ico">{ico("pin", "#FACC15", 13)}</div>
              <div><strong>Campus:</strong> {ADDRESS_FULL}</div>
            </div>
            <a class="c-row" href="{PHONE_TEL}">
              <div class="c-ico">{ico("phone", "#FACC15", 13)}</div>
              <div><strong>Phone / WhatsApp:</strong> {PHONE_DISPLAY}</div>
            </a>
            <a class="c-row" href="mailto:{EMAIL_ADDR}">
              <div class="c-ico">{ico("mail", "#FACC15", 13)}</div>
              <div><strong>Email:</strong> {EMAIL_ADDR}</div>
            </a>
            <a class="c-row" href="{INSTAGRAM_URL}">
              <div class="c-ico">{ico("instagram", "#FACC15", 13)}</div>
              <div><strong>Instagram:</strong> @hugsandgiggleskasindra</div>
            </a>
            <div class="c-row">
              <div class="c-ico">{ico("clock", "#FACC15", 13)}</div>
              <div><strong>School:</strong> Mon–Fri, 8:30 AM – 12:30 PM<br /><strong>Day Care:</strong> Mon–Sat, 8:30 AM – 6:30 PM</div>
            </div>
          </div>

          <div class="cta-buttons">
            <a class="cta-btn" href="{WA_URL}">{ico("whatsapp", "#FFFFFF", 13)} WhatsApp Us</a>
            <a class="cta-btn orange" href="{MAPS_URL}">{ico("pin", "#FFFFFF", 13)} Google Maps</a>
            <a class="cta-btn white" href="{WEBSITE_URL}">{ico("globe", "#0D2B6B", 13)} Visit Website</a>
          </div>
        </div>

        <div class="qr-trio">
          <a class="qr-item" href="{WA_URL}">
            {qr_wa}
            <div class="qlbl">WhatsApp</div>
            <div class="qsub">Quick Enquiry</div>
          </a>
          <a class="qr-item" href="{MAPS_URL}">
            {qr_map}
            <div class="qlbl">Google Maps</div>
            <div class="qsub">Directions</div>
          </a>
          <a class="qr-item" href="{WEBSITE_URL}">
            {qr_web}
            <div class="qlbl">Website</div>
            <div class="qsub">Explore Online</div>
          </a>
        </div>
      </div>
    </div>

    <div class="p6-foot-note">
      <span class="motto">Hugs and Giggles &bull; Play &bull; Learn &bull; Explore &bull; Grow</span>
      <span class="pg-pill">06 / 06</span>
    </div>
  </div>
</section>

</body>
</html>
"""


def render_pdf_and_previews(html_path: Path) -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    handler = partial(SimpleHTTPRequestHandler, directory=str(BASE_DIR))
    server = HTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument(f"--window-size={CSS_A4_W + 40},{CSS_A4_H + 180}")
    opts.add_argument("--force-device-scale-factor=2")

    driver = webdriver.Chrome(options=opts)
    try:
        url = f"http://127.0.0.1:{port}/{html_path.name}"
        driver.get(url)
        driver.execute_script("return document.fonts.ready;")
        time.sleep(1.5)

        # Print exact 6-page A4 Portrait PDF (with clickable links!)
        pdf_res = driver.execute_cdp_cmd(
            "Page.printToPDF",
            {
                "landscape": False,
                "displayHeaderFooter": False,
                "printBackground": True,
                "paperWidth": A4_W_IN,
                "paperHeight": A4_H_IN,
                "marginTop": 0,
                "marginBottom": 0,
                "marginLeft": 0,
                "marginRight": 0,
                "scale": 1.0,
                "preferCSSPageSize": True,
                "generateDocumentOutline": True,
                "generateTaggedPDF": False,
            },
        )
        pdf_bytes = base64.b64decode(pdf_res["data"])

        digital_pdf = BASE_DIR / "Hugs_and_Giggles_Parent_Brochure_A4_DIGITAL.pdf"
        print_pdf = BASE_DIR / "Hugs_and_Giggles_Parent_Brochure_A4_PRINT.pdf"
        digital_pdf.write_bytes(pdf_bytes)
        shutil.copyfile(digital_pdf, print_pdf)
        print(f"PDF saved: {digital_pdf.name} ({len(pdf_bytes) / (1024*1024):.2f} MB)")

        # Capture full-height PNG preview of EVERY page using CDP clip (never truncated!)
        for i in range(1, 7):
            rect = driver.execute_script(
                """
                const el = document.getElementById(arguments[0]);
                el.scrollIntoView({block:'start'});
                const r = el.getBoundingClientRect();
                return {x: r.left + window.scrollX, y: r.top + window.scrollY, width: r.width, height: r.height};
                """,
                f"page-{i}",
            )
            time.sleep(0.2)
            shot = driver.execute_cdp_cmd(
                "Page.captureScreenshot",
                {
                    "format": "png",
                    "captureBeyondViewport": True,
                    "clip": {
                        "x": rect["x"],
                        "y": rect["y"],
                        "width": rect["width"],
                        "height": rect["height"],
                        "scale": 1.6,
                    },
                },
            )
            out_png = PREVIEW_DIR / f"page_{i}.png"
            out_png.write_bytes(base64.b64decode(shot["data"]))
            im = Image.open(out_png)
            print(f"Preview saved: {out_png.name} {im.size}")

    finally:
        driver.quit()
        server.shutdown()


def main() -> None:
    prepare_cropped_assets()
    html_content = build_html()
    html_path = BASE_DIR / "brochure_preview.html"
    html_path.write_text(html_content, encoding="utf-8")
    print(f"HTML written: {html_path.name} ({len(html_content) / (1024*1024):.2f} MB)")
    render_pdf_and_previews(html_path)


if __name__ == "__main__":
    main()

import base64
import shutil
import threading
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from io import BytesIO
from pathlib import Path

from PIL import Image
from reportlab.graphics.barcode import qr
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import inch
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR.parent.parent
ASSETS_BOARD = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets"
EXPLORATION_DIR = WORKSPACE_DIR / "Designing" / "Uniform_Exploration_Pack"
BADGE_DIR = BASE_DIR / "badge_artwork"

WA_URL = (
    "https://wa.me/918511741151?text="
    "Hi%20Hugs%20and%20Giggles%2C%20I%20would%20like%20to%20enquire%20about%20Admissions."
)

FONTS_LINK = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
"""


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def studio_crop_b64(path: Path) -> str:
    im = Image.open(path).convert("RGB")
    cropped = im.crop((130, 18, 1214, 744))
    buf = BytesIO()
    cropped.save(buf, format="PNG")
    return f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode('ascii')}"


def edge_bg_hex(path: Path) -> str:
    im = Image.open(path).convert("RGB")
    px = im.getpixel((im.width // 2, 10))
    return f"#{px[0]:02x}{px[1]:02x}{px[2]:02x}"


def build_qr_svg(url: str, size: int = 88) -> str:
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
                    f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell + 0.25:.2f}" height="{cell + 0.25:.2f}" fill="#0D2B6B"/>'
                )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="{size}" height="{size}" shape-rendering="crispEdges">'
        f'<rect width="{size}" height="{size}" fill="#FFFFFF"/>'
        f'{"".join(rects)}</svg>'
    )


def shield_svg(logo_hg_uri: str, width_px: int = 120, include_stitch: bool = True) -> str:
    h = int(round(width_px * 1.08))
    stitch = (
        '<path d="M17 15 Q50 9 83 15 L83 53 C83 74 66 89 50 97 C34 89 17 74 17 53 Z" '
        'fill="none" stroke="#CBD5E1" stroke-width="1.3" stroke-dasharray="3 2.5"/>'
        if include_stitch
        else ""
    )
    return f"""
    <div style="position:relative;width:{width_px}px;height:{h}px;display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;">
      <svg viewBox="0 0 100 108" width="{width_px}" height="{h}" style="display:block;">
        <path d="M12 10 Q50 3 88 10 L88 54 C88 78 68 95 50 103 C32 95 12 78 12 54 Z"
              fill="#FFFFFF" stroke="#0D2B6B" stroke-width="4.5" stroke-linejoin="round"/>
        {stitch}
      </svg>
      <img src="{logo_hg_uri}" alt="H&G" style="position:absolute;width:62%;height:auto;top:47%;left:50%;transform:translate(-50%,-50%);"/>
    </div>"""


def build_tech_pack_page1(logo_top_uri: str, logo_hg_uri: str, hero_uri: str, stage_bg: str) -> str:
    badge = shield_svg(logo_hg_uri, width_px=92)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles — Uniform Vendor Tech Pack (Page 1)</title>
{FONTS_LINK}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  body {{
    width: 1240px;
    height: 1754px;
    font-family: 'Inter', sans-serif;
    background: #FFFFFF;
    color: #0F172A;
    padding: 40px 46px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 20px;
  }}
  .top-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 18px;
    border-bottom: 3px solid #0D2B6B;
  }}
  .brand-left {{ display: flex; align-items: center; gap: 18px; }}
  .brand-left img {{ height: 56px; width: auto; }}
  .title-wrap h1 {{ font-size: 23px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.4px; white-space: nowrap; }}
  .title-wrap p {{ font-size: 13px; font-weight: 600; color: #475569; margin-top: 3px; }}
  .status-pill {{
    background: #F97316;
    color: #FFFFFF;
    font-size: 12px;
    font-weight: 900;
    letter-spacing: 0.6px;
    padding: 8px 16px;
    border-radius: 999px;
    text-align: center;
    white-space: nowrap;
  }}
  .status-sub {{ font-size: 11px; font-weight: 700; color: #0D2B6B; margin-top: 5px; text-align: right; }}
  .hero-box {{
    background: {stage_bg};
    border: 2px solid #E2E8F0;
    border-radius: 22px;
    padding: 18px 24px 14px;
    text-align: center;
  }}
  .hero-img {{
    width: 100%;
    height: 610px;
    object-fit: contain;
    display: block;
    -webkit-mask-image: radial-gradient(ellipse 96% 96% at 50% 50%, #000 84%, transparent 100%);
    mask-image: radial-gradient(ellipse 96% 96% at 50% 50%, #000 84%, transparent 100%);
  }}
  .view-labels {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    padding-top: 10px;
    margin-top: 8px;
    border-top: 1.5px dashed #CBD5E1;
    font-size: 13px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: 0.6px;
  }}
  .section-title {{
    font-size: 15px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .section-title span.bar {{
    width: 6px;
    height: 18px;
    background: #F97316;
    border-radius: 3px;
    display: inline-block;
  }}
  .spec-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
  }}
  .spec-card {{
    background: #F8FAFC;
    border: 1.5px solid #E2E8F0;
    border-radius: 18px;
    padding: 18px 20px;
  }}
  .spec-card h3 {{
    font-size: 15.5px;
    font-weight: 900;
    color: #0D2B6B;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .spec-card h3 .tag {{
    font-size: 10.5px;
    background: #FFF7ED;
    color: #C2410C;
    border: 1px solid #FDBA74;
    padding: 3px 9px;
    border-radius: 999px;
    font-weight: 800;
  }}
  .spec-list {{ list-style: none; display: flex; flex-direction: column; gap: 7px; }}
  .spec-list li {{ font-size: 13px; font-weight: 500; color: #334155; line-height: 1.42; }}
  .spec-list li strong {{ color: #0F172A; font-weight: 800; }}
  .badge-row {{
    background: #F0F9FF;
    border: 1.5px solid #BAE6FD;
    border-radius: 18px;
    padding: 16px 22px;
    display: flex;
    align-items: center;
    gap: 20px;
  }}
  .badge-copy h3 {{ font-size: 15.5px; font-weight: 900; color: #0D2B6B; margin-bottom: 6px; }}
  .badge-copy p {{ font-size: 13px; font-weight: 500; color: #334155; line-height: 1.45; }}
  .swatches {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
  }}
  .swatch-card {{
    border: 1.5px solid #E2E8F0;
    border-radius: 14px;
    padding: 11px 14px;
    display: flex;
    align-items: center;
    gap: 12px;
    background: #FFFFFF;
  }}
  .swatch-dot {{
    width: 34px;
    height: 34px;
    border-radius: 10px;
    border: 1.5px solid rgba(15,23,42,0.18);
    flex-shrink: 0;
  }}
  .swatch-name {{ font-size: 13px; font-weight: 800; color: #0F172A; }}
  .swatch-code {{ font-size: 11.5px; font-weight: 600; color: #64748B; margin-top: 2px; }}
  .footer {{
    background: #0D2B6B;
    color: #FFFFFF;
    padding: 13px 22px;
    border-radius: 14px;
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    font-weight: 600;
  }}
  .footer strong {{ color: #FACC15; }}
</style>
</head>
<body>
  <div class="top-header">
    <div class="brand-left">
      <img src="{logo_top_uri}" alt="Hugs and Giggles"/>
      <div class="title-wrap">
        <h1>Official School Uniform — Vendor &amp; Tailor Tech Pack</h1>
        <p>Unisex Pre-Primary Uniform Specification (Playgroup • Nursery • Junior KG • Senior KG)</p>
      </div>
    </div>
    <div>
      <div class="status-pill">LOCKED DESIGN • OPTION B (VARSITY TRIM)</div>
      <div class="status-sub">Page 1 of 2 • Construction &amp; Fabric Specs</div>
    </div>
  </div>

  <div class="hero-box">
    <img src="{hero_uri}" class="hero-img" alt="Locked Uniform Option B"/>
    <div class="view-labels">
      <span>1. BOYS FRONT VIEW (UNTUCKED / TUCKED)</span>
      <span>2. GIRLS FRONT VIEW (UNISEX JOGGER)</span>
      <span>3. BACK VIEW (PLAIN ORANGE • NO PRINT)</span>
    </div>
  </div>

  <div>
    <div class="section-title"><span class="bar"></span>Garment Construction &amp; Fabric Specification</div>
    <div class="spec-grid">
      <div class="spec-card">
        <h3>Polo Neck T-Shirt <span class="tag">TOP • UNISEX</span></h3>
        <ul class="spec-list">
          <li><strong>Body Colour &amp; Fabric:</strong> Bright Orange (<code>#F97316</code>), 100% Combed Cotton Pique / Honeycomb Knit, <strong>200–220 GSM</strong>, breathable, colour-fast &amp; pre-shrunk.</li>
          <li><strong>Collar &amp; Sleeve Cuffs:</strong> Royal Navy Blue (<code>#0D2B6B</code>) flat-knit ribbed collar &amp; ribbed sleeve cuffs with <strong>1 crisp White tipping stripe (3–4 mm)</strong> near outer edge.</li>
          <li><strong>Placket &amp; Buttons:</strong> Clean 2-button front placket with matching matte Royal Navy buttons (child-safe flat stitching).</li>
          <li><strong>Back Side:</strong> Keep <strong>100% PLAIN Bright Orange</strong> (no back print, no slogan, no phone number).</li>
        </ul>
      </div>
      <div class="spec-card">
        <h3>Ribbed Track Pant / Jogger <span class="tag">BOTTOM • UNISEX</span></h3>
        <ul class="spec-list">
          <li><strong>Colour &amp; Fabric:</strong> Solid Royal Navy Blue (<code>#0D2B6B</code>), Cotton-Rich French Terry / Interlock Knit, <strong>240–260 GSM</strong> (soft skin-friendly inside, durable knee recovery).</li>
          <li><strong>Waistband:</strong> Wide <strong>soft covered elastic waistband</strong> (no metal zippers, hooks, or hard buttons for toddlers aged 2–6).</li>
          <li><strong>Ankle Finish:</strong> Snug <strong>Royal Navy ribbed ankle cuffs</strong> (~1.75–2 in height) so pants never drag on the floor.</li>
          <li><strong>Pockets:</strong> 2 clean side-seam pockets (reinforced bartack stitching). Same pattern for both Boys &amp; Girls.</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="badge-row">
    {badge}
    <div class="badge-copy">
      <h3>Left Chest Logo Patch — White Shield Crest + H&amp;G Icon Only</h3>
      <p><strong>Placement:</strong> Front Left Chest only (~5.0–5.5 in below shoulder seam). <strong>Design:</strong> Crisp White Shield Crest with Royal Navy merrowed/satin border containing <strong>ONLY the full-colour H&amp;G icon</strong> (no "Hugs and Giggles" text inside). <strong>Size:</strong> <code>2.25 × 2.45 in</code> (Ages 2–4) / <code>2.50 × 2.70 in</code> (Ages 5–6).<br/>
      <strong>Application Options:</strong> <em>Recommended:</em> Computerized <strong>Embroidery / Woven Crest Patch</strong> (high wash durability) • <em>Alternate:</em> High-density <strong>DTF / Screen Print</strong> crest.</p>
    </div>
  </div>

  <div>
    <div class="section-title"><span class="bar"></span>Approved Colour Palette (Ask Vendor for Physical Swatch Match)</div>
    <div class="swatches">
      <div class="swatch-card">
        <div class="swatch-dot" style="background:#F97316;"></div>
        <div>
          <div class="swatch-name">Vibrant Brand Orange</div>
          <div class="swatch-code">Hex #F97316 • Ref: Pantone 165 C</div>
        </div>
      </div>
      <div class="swatch-card">
        <div class="swatch-dot" style="background:#0D2B6B;"></div>
        <div>
          <div class="swatch-name">Deep Royal Navy Blue</div>
          <div class="swatch-code">Hex #0D2B6B • Ref: Pantone 281 C</div>
        </div>
      </div>
      <div class="swatch-card">
        <div class="swatch-dot" style="background:#FFFFFF;"></div>
        <div>
          <div class="swatch-name">Pure Optical White</div>
          <div class="swatch-code">Hex #FFFFFF • Tipping &amp; Crest Base</div>
        </div>
      </div>
    </div>
  </div>

  <div class="footer">
    <div><strong>Hugs and Giggles</strong> • Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</div>
    <div><strong>Contact:</strong> +91 85117 41151 &nbsp;|&nbsp; hugsandgigglesahmd@gmail.com</div>
  </div>
</body>
</html>"""


def build_tech_pack_page2(logo_top_uri: str, logo_hg_uri: str) -> str:
    badge_actual = shield_svg(logo_hg_uri, width_px=240)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles — Uniform Vendor Tech Pack (Page 2)</title>
{FONTS_LINK}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  body {{
    width: 1240px;
    height: 1754px;
    font-family: 'Inter', sans-serif;
    background: #FFFFFF;
    color: #0F172A;
    padding: 40px 46px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 22px;
  }}
  .top-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 18px;
    border-bottom: 3px solid #0D2B6B;
  }}
  .brand-left {{ display: flex; align-items: center; gap: 18px; }}
  .brand-left img {{ height: 56px; width: auto; }}
  .title-wrap h1 {{ font-size: 27px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.4px; }}
  .title-wrap p {{ font-size: 13.5px; font-weight: 600; color: #475569; margin-top: 3px; }}
  .status-pill {{
    background: #0D2B6B;
    color: #FACC15;
    font-size: 12.5px;
    font-weight: 900;
    letter-spacing: 0.7px;
    padding: 9px 18px;
    border-radius: 999px;
    text-align: right;
  }}
  .status-sub {{ font-size: 11px; font-weight: 700; color: #475569; margin-top: 5px; text-align: right; }}
  .section-title {{
    font-size: 15px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .section-title span.bar {{
    width: 6px; height: 18px; background: #F97316; border-radius: 3px; display: inline-block;
  }}
  .art-panel {{
    display: grid;
    grid-template-columns: 360px 1fr;
    gap: 24px;
    background: #F8FAFC;
    border: 2px solid #E2E8F0;
    border-radius: 22px;
    padding: 24px 28px;
    align-items: center;
  }}
  .art-stage {{
    background: #F97316;
    border-radius: 18px;
    padding: 26px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 12px;
    box-shadow: inset 0 0 0 2px rgba(255,255,255,0.22);
  }}
  .art-cap {{
    font-size: 11.5px;
    font-weight: 800;
    color: #FFFFFF;
    background: rgba(13,43,107,0.85);
    padding: 5px 12px;
    border-radius: 999px;
  }}
  .art-notes h3 {{ font-size: 17px; font-weight: 900; color: #0D2B6B; margin-bottom: 10px; }}
  .art-notes ul {{ list-style: none; display: flex; flex-direction: column; gap: 9px; }}
  .art-notes li {{ font-size: 13.5px; font-weight: 500; color: #334155; line-height: 1.45; }}
  .art-notes li strong {{ color: #0F172A; font-weight: 800; }}
  table.sizes {{
    width: 100%;
    border-collapse: collapse;
    border-radius: 16px;
    overflow: hidden;
    border: 1.5px solid #CBD5E1;
  }}
  table.sizes th {{
    background: #0D2B6B;
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 800;
    padding: 14px 12px;
    text-align: center;
  }}
  table.sizes th:first-child {{ text-align: left; padding-left: 18px; }}
  table.sizes td {{
    font-size: 13.5px;
    font-weight: 600;
    color: #1E293B;
    padding: 13px 12px;
    text-align: center;
    border-bottom: 1px solid #E2E8F0;
  }}
  table.sizes td:first-child {{ text-align: left; padding-left: 18px; font-weight: 800; color: #0D2B6B; }}
  table.sizes tr:nth-child(even) td {{ background: #F8FAFC; }}
  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
  }}
  .box {{
    border: 1.5px solid #E2E8F0;
    border-radius: 18px;
    padding: 20px 22px;
    background: #FFFFFF;
  }}
  .box.warn {{ background: #FEFCE8; border-color: #FDE047; }}
  .box h3 {{ font-size: 15.5px; font-weight: 900; color: #0D2B6B; margin-bottom: 10px; }}
  .box ul {{ list-style: none; display: flex; flex-direction: column; gap: 8px; }}
  .box li {{ font-size: 13px; font-weight: 500; color: #334155; line-height: 1.45; }}
  .box li strong {{ color: #0F172A; font-weight: 800; }}
  .signoff {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    background: #F8FAFC;
    border: 1.5px dashed #94A3B8;
    border-radius: 16px;
    padding: 18px 22px;
  }}
  .sign-col .lbl {{ font-size: 11px; font-weight: 800; color: #64748B; text-transform: uppercase; letter-spacing: 0.6px; }}
  .sign-col .line {{ margin-top: 28px; border-top: 1.5px solid #94A3B8; padding-top: 6px; font-size: 12.5px; font-weight: 700; color: #0D2B6B; }}
  .footer {{
    background: #0D2B6B;
    color: #FFFFFF;
    padding: 13px 22px;
    border-radius: 14px;
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    font-weight: 600;
  }}
  .footer strong {{ color: #FACC15; }}
</style>
</head>
<body>
  <div class="top-header">
    <div class="brand-left">
      <img src="{logo_top_uri}" alt="Hugs and Giggles"/>
      <div class="title-wrap">
        <h1>Badge Artwork, Size Chart &amp; Quality Checklist</h1>
        <p>Hand this 2-page PDF + the <code>badge_artwork/</code> folder to your uniform manufacturer</p>
      </div>
    </div>
    <div>
      <div class="status-pill">PAGE 2 OF 2 • PRODUCTION READY</div>
      <div class="status-sub">Academic Year 2027–28 • Batch 1</div>
    </div>
  </div>

  <div>
    <div class="section-title"><span class="bar"></span>Chest Shield Badge Reference (Actual Proportion on Orange Fabric)</div>
    <div class="art-panel">
      <div class="art-stage">
        {badge_actual}
        <div class="art-cap">Shown on #F97316 Orange Polo Fabric</div>
      </div>
      <div class="art-notes">
        <h3>Print &amp; Embroidery Files Included in <code>badge_artwork/</code></h3>
        <ul>
          <li><strong>1. High-Res Shield PNG:</strong> <code>HG_Shield_Badge_Print_Ready.png</code> (<code>1500 × 1620 px</code> transparent PNG — ready for DTF printing or woven patch printing).</li>
          <li><strong>2. Vector Shield PDF:</strong> <code>HG_Shield_Badge_Vector.pdf</code> (actual <code>2.5 × 2.7 in</code> vector crest outline + embedded <code>H&amp;G</code> icon for CorelDRAW / embroidery digitizing).</li>
          <li><strong>3. Clean H&amp;G Icon Only:</strong> <code>HG_Icon_Only_Transparent.png</code> (for embroidery digitizer reference).</li>
          <li><strong>Important Rule:</strong> Keep the white shield fill crisp and opaque so the <strong>Royal Navy H</strong>, <strong>White &amp;</strong>, and <strong>Orange G</strong> never blend into the orange shirt fabric.</li>
        </ul>
      </div>
    </div>
  </div>

  <div>
    <div class="section-title"><span class="bar"></span>Standard Indian Pre-Primary Size Guide (Unisex Ages 2–6 Years)</div>
    <table class="sizes">
      <thead>
        <tr>
          <th>Size Code / Program</th>
          <th>Approx. Age</th>
          <th>Tee Chest (Round)</th>
          <th>Tee Length</th>
          <th>Jogger Length</th>
          <th>Waist (Relaxed–Stretched)</th>
          <th>Crest Size</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>Size 20 • Playgroup</td>
          <td>2 – 3 Yrs</td>
          <td>22 – 23 in</td>
          <td>15.5 in</td>
          <td>20.0 in</td>
          <td>18 – 21 in</td>
          <td>2.25 × 2.45 in</td>
        </tr>
        <tr>
          <td>Size 22 • Nursery</td>
          <td>3 – 4 Yrs</td>
          <td>24 – 25 in</td>
          <td>16.5 in</td>
          <td>22.0 in</td>
          <td>19 – 22 in</td>
          <td>2.25 × 2.45 in</td>
        </tr>
        <tr>
          <td>Size 24 • Junior KG</td>
          <td>4 – 5 Yrs</td>
          <td>26 – 27 in</td>
          <td>18.0 in</td>
          <td>24.0 in</td>
          <td>20 – 23 in</td>
          <td>2.50 × 2.70 in</td>
        </tr>
        <tr>
          <td>Size 26 • Senior KG</td>
          <td>5 – 6 Yrs</td>
          <td>28 – 29 in</td>
          <td>19.5 in</td>
          <td>26.0 in</td>
          <td>21 – 24 in</td>
          <td>2.50 × 2.70 in</td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="two-col">
    <div class="box warn">
      <h3>Mandatory Pre-Bulk Sample Rules</h3>
      <ul>
        <li><strong>1. One Physical Sample First:</strong> Tailor must stitch <strong>1 complete sample piece (Size 22)</strong> for Founder approval before cutting bulk fabric.</li>
        <li><strong>2. Anti-Bleed Wash Test:</strong> Wash-test the orange collar &amp; white tipping stripe to confirm <strong>zero orange dye bleeding</strong> onto the white stripe or white chest shield.</li>
        <li><strong>3. Child-Safe Finish:</strong> Soft neck tape inside collar (zero scratchy labels at back neck — use soft printed size tag or soft satin care label on side seam).</li>
      </ul>
    </div>
    <div class="box">
      <h3>Quick Vendor Quote Checklist (Ask Before Ordering)</h3>
      <ul>
        <li><strong>• Fabric GSM &amp; Blend:</strong> Confirm 200+ GSM Combed Cotton Pique (Polo) &amp; 240+ GSM Cotton-Rich French Terry (Jogger).</li>
        <li><strong>• Badge Method:</strong> Compare per-piece price for <strong>Woven/Embroidered Shield Patch</strong> vs. <strong>DTF Print</strong>.</li>
        <li><strong>• Minimum Order &amp; Reorder:</strong> Confirm MOQ per size (e.g. 10–15 sets/size) and fast reorder lead time for mid-year admissions.</li>
      </ul>
    </div>
  </div>

  <div class="signoff">
    <div class="sign-col">
      <div class="lbl">1. Colour Swatch Approved</div>
      <div class="line">Founder Sign &amp; Date</div>
    </div>
    <div class="sign-col">
      <div class="lbl">2. Size 22 Physical Sample Approved</div>
      <div class="line">Founder Sign &amp; Date</div>
    </div>
    <div class="sign-col">
      <div class="lbl">3. Bulk Delivery Target</div>
      <div class="line">Before March 2027 Session</div>
    </div>
  </div>

  <div class="footer">
    <div><strong>Hugs and Giggles</strong> • Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</div>
    <div><strong>Contact:</strong> +91 85117 41151 &nbsp;|&nbsp; hugsandgigglesahmd@gmail.com</div>
  </div>
</body>
</html>"""


def build_parent_showcase_html(logo_top_uri: str, logo_hg_uri: str, hero_uri: str, stage_bg: str, qr_svg: str) -> str:
    """Pure Social-Media Style 1080x1350 card for sharing with parents on WhatsApp / Instagram."""
    badge = shield_svg(logo_hg_uri, width_px=76)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles — Official School Uniform</title>
{FONTS_LINK}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  body {{
    width: 1080px;
    height: 1350px;
    font-family: 'Inter', sans-serif;
    background: radial-gradient(circle at 50% 42%, #FFFFFF 0%, #FFF7ED 46%, #E0F2FE 100%);
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 34px 40px 28px;
  }}
  /* Playful subtle background blobs */
  .blob1 {{
    position: absolute; width: 420px; height: 420px; border-radius: 50%;
    background: radial-gradient(circle, rgba(249,115,22,0.12), transparent 70%);
    top: -110px; right: -100px; pointer-events: none;
  }}
  .blob2 {{
    position: absolute; width: 460px; height: 460px; border-radius: 50%;
    background: radial-gradient(circle, rgba(14,165,233,0.13), transparent 70%);
    bottom: 90px; left: -140px; pointer-events: none;
  }}
  .top-row {{
    position: relative;
    z-index: 2;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .top-logo {{ height: 64px; width: auto; display: block; }}
  .sticker-tag {{
    background: #F97316;
    color: #FFFFFF;
    font-size: 15px;
    font-weight: 900;
    letter-spacing: 0.7px;
    padding: 10px 20px;
    border-radius: 999px;
    box-shadow: 0 8px 20px rgba(249,115,22,0.28);
    transform: rotate(2deg);
  }}
  .headline-wrap {{
    position: relative;
    z-index: 2;
    text-align: center;
    margin-top: 8px;
  }}
  .kicker {{
    display: inline-block;
    background: #0D2B6B;
    color: #FACC15;
    font-size: 14px;
    font-weight: 900;
    letter-spacing: 1.4px;
    padding: 7px 18px;
    border-radius: 999px;
    margin-bottom: 10px;
  }}
  h1 {{
    font-size: 54px;
    font-weight: 900;
    color: #0D2B6B;
    line-height: 1.03;
    letter-spacing: -1.2px;
  }}
  h1 span.orange {{ color: #F97316; }}
  .subline {{
    font-size: 19px;
    font-weight: 700;
    color: #334155;
    margin-top: 10px;
  }}
  .hero-stage {{
    position: relative;
    z-index: 2;
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 10px 0 12px;
    background: {stage_bg};
    border-radius: 28px;
    border: 2px solid rgba(255,255,255,0.95);
    box-shadow: 0 14px 34px rgba(13,43,107,0.08);
    padding: 10px 14px;
    overflow: hidden;
  }}
  .hero-img {{
    width: 100%;
    height: 645px;
    object-fit: contain;
    display: block;
    -webkit-mask-image: radial-gradient(ellipse 96% 96% at 50% 50%, #000 84%, transparent 100%);
    mask-image: radial-gradient(ellipse 96% 96% at 50% 50%, #000 84%, transparent 100%);
  }}
  .floating-badge {{
    position: absolute;
    right: 16px;
    top: 22px;
    background: rgba(255,255,255,0.95);
    border: 2px solid #0D2B6B;
    border-radius: 20px;
    padding: 10px 14px;
    display: flex;
    align-items: center;
    gap: 10px;
    box-shadow: 0 10px 26px rgba(13,43,107,0.14);
    transform: rotate(-2.5deg);
  }}
  .fb-txt {{ font-size: 12px; font-weight: 800; color: #0D2B6B; line-height: 1.25; }}
  .fb-txt span {{ color: #F97316; font-size: 10.5px; display: block; font-weight: 900; letter-spacing: 0.5px; }}
  .chips-row {{
    position: relative;
    z-index: 2;
    display: flex;
    justify-content: center;
    gap: 12px;
    margin-bottom: 14px;
  }}
  .chip {{
    background: #FFFFFF;
    border: 2px solid #E2E8F0;
    color: #0D2B6B;
    font-size: 15px;
    font-weight: 800;
    padding: 9px 18px;
    border-radius: 999px;
    box-shadow: 0 4px 12px rgba(15,23,42,0.06);
  }}
  .chip.sun {{ background: #FACC15; border-color: #EAB308; }}
  .contact-pill {{
    position: relative;
    z-index: 2;
    background: #0D2B6B;
    color: #FFFFFF;
    border-radius: 22px;
    padding: 14px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    box-shadow: 0 12px 28px rgba(13,43,107,0.22);
  }}
  .c-left {{ display: flex; flex-direction: column; gap: 4px; }}
  .c-phone {{ font-size: 22px; font-weight: 900; color: #FACC15; letter-spacing: -0.2px; }}
  .c-addr {{ font-size: 13px; font-weight: 600; color: #E2E8F0; line-height: 1.3; max-width: 720px; }}
  .c-motto {{ font-size: 12.5px; font-weight: 800; color: #FDBA74; letter-spacing: 0.4px; margin-top: 2px; }}
  .qr-wrap {{
    background: #FFFFFF;
    padding: 6px;
    border-radius: 12px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 2px;
    flex-shrink: 0;
  }}
  .qr-lbl {{ font-size: 8.5px; font-weight: 900; color: #0D2B6B; letter-spacing: 0.4px; }}
</style>
</head>
<body>
  <div class="blob1"></div>
  <div class="blob2"></div>

  <div class="top-row">
    <img src="{logo_top_uri}" class="top-logo" alt="Hugs and Giggles"/>
    <div class="sticker-tag">ADMISSION OPEN • AY 2027–28</div>
  </div>

  <div class="headline-wrap">
    <div class="kicker">OUR OFFICIAL SCHOOL UNIFORM</div>
    <h1>Smart, Bright &amp; <span class="orange">Play-Ready!</span></h1>
    <div class="subline">Breathable Orange Cotton Polo • Comfy Navy Ribbed Jogger</div>
  </div>

  <div class="hero-stage">
    <img src="{hero_uri}" class="hero-img" alt="Hugs and Giggles School Uniform"/>
    <div class="floating-badge">
      {badge}
      <div class="fb-txt"><span>OFFICIAL CREST</span>White Shield<br/>H&amp;G Badge</div>
    </div>
  </div>

  <div class="chips-row">
    <div class="chip">✓ Soft Cotton Polo &amp; Elastic Jogger</div>
    <div class="chip sun">✓ Included in Annual School Fee</div>
    <div class="chip">✓ Playgroup to Sr. KG</div>
  </div>

  <div class="contact-pill">
    <div class="c-left">
      <div class="c-phone">Call / WhatsApp: +91 85117 41151</div>
      <div class="c-addr">Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</div>
      <div class="c-motto">Play • Learn • Explore • Grow &nbsp;|&nbsp; School: 8:30 AM – 12:30 PM &nbsp;|&nbsp; Day Care: 8:30 AM – 6:30 PM</div>
    </div>
    <div class="qr-wrap">
      {qr_svg}
      <div class="qr-lbl">SCAN WHATSAPP</div>
    </div>
  </div>
</body>
</html>"""


def create_badge_artwork(logo_hg_path: Path, driver, port: int) -> None:
    BADGE_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(logo_hg_path, BADGE_DIR / "HG_Icon_Only_Transparent.png")

    logo_hg_uri = b64_uri(logo_hg_path)
    shield_html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: 750px; height: 810px; background: transparent; display:flex; align-items:center; justify-content:center; }}
</style></head>
<body>
  <div style="position:relative;width:720px;height:778px;display:flex;align-items:center;justify-content:center;">
    <svg viewBox="0 0 100 108" width="720" height="778" style="display:block;">
      <path d="M12 10 Q50 3 88 10 L88 54 C88 78 68 95 50 103 C32 95 12 78 12 54 Z"
            fill="#FFFFFF" stroke="#0D2B6B" stroke-width="4.5" stroke-linejoin="round"/>
    </svg>
    <img src="{logo_hg_uri}" style="position:absolute;width:62%;height:auto;top:47%;left:50%;transform:translate(-50%,-50%);"/>
  </div>
</body></html>"""

    tmp_shield = BASE_DIR / "_tmp_shield.html"
    tmp_shield.write_text(shield_html, encoding="utf-8")
    try:
        driver.execute_cdp_cmd(
            "Emulation.setDeviceMetricsOverride",
            {"width": 750, "height": 810, "deviceScaleFactor": 2, "mobile": False},
        )
        driver.execute_cdp_cmd(
            "Emulation.setDefaultBackgroundColorOverride",
            {"color": {"r": 0, "g": 0, "b": 0, "a": 0}},
        )
        driver.get(f"http://127.0.0.1:{port}/{tmp_shield.name}")
        shot = driver.execute_cdp_cmd(
            "Page.captureScreenshot",
            {
                "format": "png",
                "fromSurface": True,
                "omitBackground": True,
                "clip": {"x": 0, "y": 0, "width": 750, "height": 810, "scale": 1},
            },
        )
        (BADGE_DIR / "HG_Shield_Badge_Print_Ready.png").write_bytes(base64.b64decode(shot["data"]))
    finally:
        driver.execute_cdp_cmd("Emulation.setDefaultBackgroundColorOverride", {})
        if tmp_shield.exists():
            tmp_shield.unlink()

    # Build exact 2.5 x 2.7 in Vector Shield PDF with embedded H&G icon
    pdf_path = BADGE_DIR / "HG_Shield_Badge_Vector.pdf"
    w_pt, h_pt = 2.5 * inch, 2.7 * inch
    c = canvas.Canvas(str(pdf_path), pagesize=(w_pt, h_pt))
    c.setTitle("Hugs and Giggles Uniform Shield Crest (Actual Size 2.5 x 2.7 in)")

    def sx(v: float) -> float:
        return (v / 100.0) * w_pt

    def sy(v: float) -> float:
        return h_pt - (v / 108.0) * h_pt

    p = c.beginPath()
    p.moveTo(sx(12), sy(10))
    p.curveTo(sx(37), sy(5.3), sx(63), sy(5.3), sx(88), sy(10))
    p.lineTo(sx(88), sy(54))
    p.curveTo(sx(88), sy(78), sx(68), sy(95), sx(50), sy(103))
    p.curveTo(sx(32), sy(95), sx(12), sy(78), sx(12), sy(54))
    p.close()

    c.setFillColor(HexColor("#FFFFFF"))
    c.setStrokeColor(HexColor("#0D2B6B"))
    c.setLineWidth(4.5 * (w_pt / 100.0))
    c.setLineJoin(1)
    c.drawPath(p, stroke=1, fill=1)

    hg_im = Image.open(logo_hg_path)
    iw, ih = hg_im.size
    target_w = w_pt * 0.62
    target_h = target_w * (ih / iw)
    cx = w_pt * 0.50 - target_w / 2.0
    cy = h_pt * (1.0 - 0.47) - target_h / 2.0
    c.drawImage(ImageReader(str(logo_hg_path)), cx, cy, width=target_w, height=target_h, mask="auto")
    c.showPage()
    c.save()


def wait_for_fonts(driver) -> None:
    driver.execute_async_script(
        """
        const cb = arguments[arguments.length - 1];
        Promise.race([
          document.fonts.ready,
          new Promise(res => setTimeout(res, 4000))
        ]).then(() => setTimeout(cb, 450));
        """
    )


def capture_png(driver, port: int, html_name: str, out_png: Path, w: int, h: int, scale: int = 2) -> None:
    driver.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {"width": w, "height": h, "deviceScaleFactor": scale, "mobile": False},
    )
    driver.get(f"http://127.0.0.1:{port}/{html_name}")
    wait_for_fonts(driver)
    shot = driver.execute_cdp_cmd(
        "Page.captureScreenshot",
        {"format": "png", "fromSurface": True, "clip": {"x": 0, "y": 0, "width": w, "height": h, "scale": 1}},
    )
    out_png.write_bytes(base64.b64decode(shot["data"]))


def main() -> None:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    logo_top_uri = b64_uri(ASSETS_BOARD / "logo_top_noR.png")
    logo_hg_path = ASSETS_BOARD / "logo_hg.png"
    logo_hg_uri = b64_uri(logo_hg_path)

    hero_path = EXPLORATION_DIR / "assets" / "option_b_varsity.jpg"
    hero_uri = studio_crop_b64(hero_path)
    stage_bg = edge_bg_hex(hero_path)
    qr_svg = build_qr_svg(WA_URL, size=86)

    # Copy locked Option B HD sheet as clean reference
    shutil.copy2(
        EXPLORATION_DIR / "Hugs_and_Giggles_Uniform_Option_B_Varsity.png",
        BASE_DIR / "Hugs_and_Giggles_Uniform_Locked_Reference.png",
    )

    p1_html = BASE_DIR / "_tmp_tp1.html"
    p2_html = BASE_DIR / "_tmp_tp2.html"
    parent_html = BASE_DIR / "_tmp_parent.html"
    p1_html.write_text(build_tech_pack_page1(logo_top_uri, logo_hg_uri, hero_uri, stage_bg), encoding="utf-8")
    p2_html.write_text(build_tech_pack_page2(logo_top_uri, logo_hg_uri), encoding="utf-8")
    parent_html.write_text(build_parent_showcase_html(logo_top_uri, logo_hg_uri, hero_uri, stage_bg, qr_svg), encoding="utf-8")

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

    tmp_p1 = BASE_DIR / "_tmp_tp1.png"
    tmp_p2 = BASE_DIR / "_tmp_tp2.png"
    try:
        create_badge_artwork(logo_hg_path, driver, port)
        capture_png(driver, port, p1_html.name, tmp_p1, 1240, 1754, scale=2)
        capture_png(driver, port, p2_html.name, tmp_p2, 1240, 1754, scale=2)
        capture_png(
            driver,
            port,
            parent_html.name,
            BASE_DIR / "Hugs_and_Giggles_Uniform_Parent_Showcase_1080x1350.png",
            1080,
            1350,
            scale=2,
        )

        # Save 2-page 300 DPI A4 Vendor Tech Pack PDF
        im1 = Image.open(tmp_p1).convert("RGB")
        im2 = Image.open(tmp_p2).convert("RGB")
        pdf_out = BASE_DIR / "Hugs_and_Giggles_Uniform_Vendor_Tech_Pack.pdf"
        im1.save(pdf_out, "PDF", resolution=300.0, save_all=True, append_images=[im2])

        # Also save clean preview PNGs inside preview/ or keep JPG previews? Let's save Page 1 & 2 PNGs for easy quick viewing
        im1.save(BASE_DIR / "Tech_Pack_Page_1_Specs.png", "PNG")
        im2.save(BASE_DIR / "Tech_Pack_Page_2_Sizes_and_Badge.png", "PNG")
        print("Saved Final Uniform Pack in:", BASE_DIR)
    finally:
        driver.quit()
        server.shutdown()
        for f in (p1_html, p2_html, parent_html, tmp_p1, tmp_p2):
            if f.exists():
                f.unlink()


if __name__ == "__main__":
    main()

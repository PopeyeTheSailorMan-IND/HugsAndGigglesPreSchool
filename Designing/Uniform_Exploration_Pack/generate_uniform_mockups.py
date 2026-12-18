import base64
import threading
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from io import BytesIO
from pathlib import Path

from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR.parent.parent
ASSETS_DIR = BASE_DIR / "assets"
ASSETS_BOARD = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets"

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
    """Crop generous tight studio frame around all 3 figures so they appear larger & crisp."""
    im = Image.open(path).convert("RGB")
    cropped = im.crop((130, 18, 1214, 744))
    buf = BytesIO()
    cropped.save(buf, format="PNG")
    return f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode('ascii')}"


def edge_bg_hex(path: Path) -> str:
    im = Image.open(path).convert("RGB")
    px = im.getpixel((im.width // 2, 10))
    return f"#{px[0]:02x}{px[1]:02x}{px[2]:02x}"


OPTIONS = [
    {
        "id": "Option_A_Classic",
        "filename": "Hugs_and_Giggles_Uniform_Option_A_Classic.png",
        "badge": "OPTION A • CLASSIC CLEAN",
        "badge_bg": "#0D2B6B",
        "badge_fg": "#FFFFFF",
        "title": "Classic Solid Navy Trim",
        "subtitle": "Solid Royal Navy ribbed collar & sleeve cuffs + White Circular H&G chest badge",
        "img_file": "option_a_classic.jpg",
        "patch_shape": "circle",
        "patch_label": "Circular White Patch (Navy Border)",
        "collar_spec": "Solid Royal Navy ribbed polo collar & sleeve cuffs (no stripes)",
        "bottom_spec": "Solid Royal Navy ribbed jogger (elastic waist + ribbed ankle cuffs)",
        "why": "Timeless, ultra-clean, hides toddler stains best & simplest for uniform tailoring.",
        "swatches": [
            ("Orange Polo", "#F97316"),
            ("Royal Navy Rib & Jogger", "#0D2B6B"),
            ("White Circle Badge", "#FFFFFF"),
        ],
    },
    {
        "id": "Option_B_Varsity",
        "filename": "Hugs_and_Giggles_Uniform_Option_B_Varsity.png",
        "badge": "OPTION B • RECOMMENDED",
        "badge_bg": "#F97316",
        "badge_fg": "#FFFFFF",
        "title": "Varsity White-Tipped Trim",
        "subtitle": "Royal Navy ribbed collar & cuffs with crisp White stripe + White Shield H&G crest",
        "img_file": "option_b_varsity.jpg",
        "patch_shape": "shield",
        "patch_label": "Shield Crest White Patch (Navy Trim)",
        "collar_spec": "Royal Navy ribbed collar & cuffs with single crisp White tipping stripe",
        "bottom_spec": "Solid Royal Navy ribbed jogger (soft elastic waist + ribbed ankle cuffs)",
        "why": "Smart international pre-primary look — white collar stripe ties cleanly to the chest crest.",
        "swatches": [
            ("Orange Polo", "#F97316"),
            ("Royal Navy Rib & Jogger", "#0D2B6B"),
            ("White Crest & Tipping", "#FFFFFF"),
        ],
    },
    {
        "id": "Option_C_Sunny_Trim",
        "filename": "Hugs_and_Giggles_Uniform_Option_C_Sunny_Trim.png",
        "badge": "OPTION C • PLAYFUL BRAND POP",
        "badge_bg": "#FACC15",
        "badge_fg": "#0D2B6B",
        "title": "Playful Sunny-Trim Edition",
        "subtitle": "Navy ribbed collar & cuffs with Yellow + White twin-tipping + Rounded Badge",
        "img_file": "option_c_sunny.jpg",
        "patch_shape": "rounded",
        "patch_label": "Rounded Badge Patch (Navy + Yellow Edge)",
        "collar_spec": "Royal Navy ribbed collar & cuffs with Sunny Yellow + White twin-tipping",
        "bottom_spec": "Royal Navy ribbed jogger (elastic waist with subtle sunny yellow cord accent)",
        "why": "Joyful & unmistakably Hugs and Giggles — brings in Sunny Yellow without overpowering.",
        "swatches": [
            ("Orange Polo", "#F97316"),
            ("Navy Rib & Jogger", "#0D2B6B"),
            ("Sunny Yellow", "#FACC15"),
            ("White Badge", "#FFFFFF"),
        ],
    },
]


def render_patch_svg(shape: str, logo_hg_uri: str, size: int = 86) -> str:
    """Render exact H&G icon inside a crisp white Circular, Shield, or Rounded-Square patch."""
    if shape == "circle":
        return f"""
        <div class="patch-frame patch-circle" style="width:{size}px;height:{size}px;">
          <img src="{logo_hg_uri}" alt="H&G"/>
        </div>"""
    if shape == "shield":
        return f"""
        <div class="patch-shield-wrap" style="width:{size}px;height:{int(size*1.08)}px;">
          <svg viewBox="0 0 100 108" width="{size}" height="{int(size*1.08)}" style="display:block;">
            <path d="M12 10 Q50 3 88 10 L88 54 C88 78 68 95 50 103 C32 95 12 78 12 54 Z"
                  fill="#FFFFFF" stroke="#0D2B6B" stroke-width="4.5" stroke-linejoin="round"/>
            <path d="M17 15 Q50 9 83 15 L83 53 C83 74 66 89 50 97 C34 89 17 74 17 53 Z"
                  fill="none" stroke="#CBD5E1" stroke-width="1.2" stroke-dasharray="3 2.5"/>
          </svg>
          <img src="{logo_hg_uri}" alt="H&G" class="shield-logo"/>
        </div>"""
    return f"""
    <div class="patch-frame patch-rounded" style="width:{size}px;height:{size}px;">
      <img src="{logo_hg_uri}" alt="H&G"/>
    </div>"""


PATCH_CSS = """
  .patch-frame {
    background: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 12px rgba(13, 43, 107, 0.14);
    flex-shrink: 0;
  }
  .patch-circle {
    border-radius: 50%;
    border: 3px solid #0D2B6B;
    padding: 11px;
  }
  .patch-circle img { width: 100%; height: auto; display: block; }
  .patch-rounded {
    border-radius: 20px;
    border: 3px solid #0D2B6B;
    outline: 2px solid #FACC15;
    outline-offset: -6px;
    padding: 11px;
  }
  .patch-rounded img { width: 100%; height: auto; display: block; }
  .patch-shield-wrap {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    filter: drop-shadow(0 4px 10px rgba(13, 43, 107, 0.14));
    flex-shrink: 0;
  }
  .shield-logo {
    position: absolute;
    width: 62%;
    height: auto;
    top: 47%;
    left: 50%;
    transform: translate(-50%, -50%);
  }
"""


def build_comparison_html(logo_top_uri: str, logo_hg_uri: str) -> str:
    cards_html = []
    for opt in OPTIONS:
        img_path = ASSETS_DIR / opt["img_file"]
        img_uri = studio_crop_b64(img_path)
        stage_bg = edge_bg_hex(img_path)
        patch_html = render_patch_svg(opt["patch_shape"], logo_hg_uri, size=78)
        swatches_html = "".join(
            f'<div class="swatch"><span class="dot" style="background:{hx};"></span><span>{lbl}</span></div>'
            for lbl, hx in opt["swatches"]
        )
        is_rec = opt["id"] == "Option_B_Varsity"
        card_cls = "card card-rec" if is_rec else "card"
        cards_html.append(f"""
        <div class="{card_cls}">
          <div class="card-top">
            <span class="opt-badge" style="background:{opt['badge_bg']};color:{opt['badge_fg']};">{opt['badge']}</span>
            <h2>{opt['title']}</h2>
            <p>{opt['subtitle']}</p>
          </div>

          <div class="hero-stage" style="background:{stage_bg};">
            <img src="{img_uri}" alt="{opt['title']}" class="hero-img"/>
            <div class="view-tags">
              <span>BOY • FRONT</span>
              <span>GIRL • FRONT</span>
              <span>BACK VIEW (PLAIN)</span>
            </div>
          </div>

          <div class="detail-box">
            <div class="patch-preview">
              {patch_html}
              <div class="patch-meta">
                <div class="meta-kicker">EXACT H&amp;G CHEST BADGE</div>
                <div class="meta-title">{opt['patch_label']}</div>
                <div class="meta-sub">{opt['collar_spec']}</div>
              </div>
            </div>
          </div>

          <div class="why-line">{opt['why']}</div>

          <div class="swatch-row">{swatches_html}</div>
        </div>
        """)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles — Uniform Design Exploration</title>
{FONTS_LINK}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  body {{
    width: 1920px;
    height: 1180px;
    font-family: 'Inter', sans-serif;
    background: linear-gradient(135deg, #FEFCE8 0%, #F0F9FF 52%, #FFF7ED 100%);
    padding: 28px 36px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #FFFFFF;
    border-radius: 22px;
    padding: 16px 28px;
    box-shadow: 0 8px 28px rgba(13, 43, 107, 0.08);
    border: 2px solid #E2E8F0;
  }}
  .header-left {{
    display: flex;
    align-items: center;
    gap: 20px;
  }}
  .header-logo {{
    height: 54px;
    width: auto;
    display: block;
  }}
  .title-block h1 {{
    font-size: 24px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: -0.4px;
  }}
  .title-block p {{
    font-size: 14px;
    font-weight: 600;
    color: #475569;
    margin-top: 3px;
  }}
  .checklist-pills {{
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    justify-content: flex-end;
    max-width: 720px;
  }}
  .pill {{
    background: #F8FAFC;
    border: 1.5px solid #CBD5E1;
    color: #0D2B6B;
    font-size: 12px;
    font-weight: 800;
    padding: 7px 13px;
    border-radius: 999px;
  }}
  .pill.accent {{
    background: #FFF7ED;
    border-color: #F97316;
    color: #C2410C;
  }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 24px;
    flex: 1;
    margin: 20px 0;
  }}
  .card {{
    background: #FFFFFF;
    border-radius: 24px;
    padding: 20px 20px 16px;
    box-shadow: 0 12px 30px rgba(15, 23, 42, 0.08);
    border: 2px solid #E2E8F0;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 12px;
  }}
  .card-rec {{
    border: 2.5px solid #F97316;
    box-shadow: 0 14px 36px rgba(249, 115, 22, 0.14);
  }}
  .card-top {{ text-align: center; }}
  .opt-badge {{
    display: inline-block;
    font-size: 11px;
    font-weight: 900;
    letter-spacing: 0.7px;
    padding: 5px 13px;
    border-radius: 999px;
    margin-bottom: 7px;
  }}
  .card-top h2 {{
    font-size: 20px;
    font-weight: 900;
    color: #0F172A;
    letter-spacing: -0.2px;
  }}
  .card-top p {{
    font-size: 12.5px;
    font-weight: 600;
    color: #475569;
    margin-top: 4px;
    line-height: 1.35;
    min-height: 34px;
  }}
  .hero-stage {{
    border-radius: 18px;
    border: 1.5px solid #E2E8F0;
    overflow: hidden;
    padding: 12px 8px 8px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }}
  .hero-img {{
    width: 100%;
    height: 365px;
    object-fit: contain;
    display: block;
    -webkit-mask-image: radial-gradient(ellipse 96% 96% at 50% 50%, #000 84%, transparent 100%);
    mask-image: radial-gradient(ellipse 96% 96% at 50% 50%, #000 84%, transparent 100%);
  }}
  .view-tags {{
    width: 100%;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    text-align: center;
    margin-top: 6px;
    padding-top: 6px;
    border-top: 1px dashed #CBD5E1;
  }}
  .view-tags span {{
    font-size: 10.5px;
    font-weight: 800;
    color: #0D2B6B;
    letter-spacing: 0.4px;
  }}
  .detail-box {{
    background: #F8FAFC;
    border: 1.5px solid #E2E8F0;
    border-radius: 16px;
    padding: 12px 14px;
  }}
  .patch-preview {{
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  {PATCH_CSS}
  .meta-kicker {{
    font-size: 10px;
    font-weight: 900;
    letter-spacing: 0.8px;
    color: #F97316;
    margin-bottom: 2px;
  }}
  .meta-title {{
    font-size: 13.5px;
    font-weight: 800;
    color: #0D2B6B;
    line-height: 1.25;
  }}
  .meta-sub {{
    font-size: 11.5px;
    font-weight: 600;
    color: #475569;
    margin-top: 3px;
    line-height: 1.35;
  }}
  .why-line {{
    font-size: 12px;
    font-weight: 600;
    color: #334155;
    text-align: center;
    background: #FEFCE8;
    border: 1px solid #FDE68A;
    padding: 8px 12px;
    border-radius: 12px;
    line-height: 1.35;
  }}
  .swatch-row {{
    display: flex;
    justify-content: center;
    gap: 6px;
    flex-wrap: nowrap;
    padding-top: 8px;
    border-top: 1.5px solid #F1F5F9;
  }}
  .swatch {{
    display: flex;
    align-items: center;
    gap: 5px;
    font-size: 10.5px;
    font-weight: 700;
    color: #334155;
    background: #F8FAFC;
    padding: 4px 8px;
    border-radius: 999px;
    border: 1px solid #E2E8F0;
    white-space: nowrap;
  }}
  .dot {{
    width: 11px;
    height: 11px;
    border-radius: 50%;
    border: 1px solid rgba(0,0,0,0.22);
    display: inline-block;
  }}
  .footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #0D2B6B;
    color: #FFFFFF;
    padding: 13px 28px;
    border-radius: 16px;
    font-size: 13px;
    font-weight: 600;
  }}
  .footer strong {{ color: #FACC15; }}
</style>
</head>
<body>
  <div class="header">
    <div class="header-left">
      <img src="{logo_top_uri}" class="header-logo" alt="Hugs and Giggles"/>
      <div class="title-block">
        <h1>School Uniform Design Exploration — 3 Visual Options</h1>
        <p>Bright Orange Polo Tee + Royal Navy Ribbed Collar, Cuffs &amp; Jogger Bottom • Boys &amp; Girls Unisex Set</p>
      </div>
    </div>
    <div class="checklist-pills">
      <span class="pill accent">✓ Orange Polo + Navy Collar &amp; Cuffs</span>
      <span class="pill">✓ Unisex Navy Ribbed Jogger</span>
      <span class="pill">✓ White Patch H&amp;G Chest Icon</span>
      <span class="pill">✓ Plain Orange Back</span>
    </div>
  </div>

  <div class="grid">
    {"".join(cards_html)}
  </div>

  <div class="footer">
    <div><strong>Hugs and Giggles</strong> — Pre-Primary School &amp; Day Care Facility • Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</div>
    <div><strong>Call / WhatsApp:</strong> +91 85117 41151 &nbsp;|&nbsp; Design Exploration Preview</div>
  </div>
</body>
</html>"""


def build_single_html(opt: dict, logo_top_uri: str, logo_hg_uri: str) -> str:
    img_path = ASSETS_DIR / opt["img_file"]
    img_uri = studio_crop_b64(img_path)
    stage_bg = edge_bg_hex(img_path)
    patch_html = render_patch_svg(opt["patch_shape"], logo_hg_uri, size=104)
    swatches_html = "".join(
        f'<div class="swatch"><span class="dot" style="background:{hx};"></span><span>{lbl} ({hx})</span></div>'
        for lbl, hx in opt["swatches"]
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles — {opt['title']}</title>
{FONTS_LINK}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  body {{
    width: 1600px;
    height: 1120px;
    font-family: 'Inter', sans-serif;
    background: linear-gradient(135deg, #FEFCE8 0%, #F0F9FF 55%, #FFF7ED 100%);
    padding: 32px 38px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 18px;
  }}
  .top-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #FFFFFF;
    padding: 18px 28px;
    border-radius: 22px;
    border: 2px solid #E2E8F0;
    box-shadow: 0 8px 24px rgba(13, 43, 107, 0.08);
  }}
  .top-left {{ display: flex; align-items: center; gap: 20px; }}
  .top-left img {{ height: 52px; width: auto; }}
  .badge {{
    display: inline-block;
    font-size: 11.5px;
    font-weight: 900;
    letter-spacing: 0.8px;
    padding: 5px 14px;
    border-radius: 999px;
    margin-bottom: 6px;
  }}
  h1 {{ font-size: 26px; font-weight: 900; color: #0D2B6B; }}
  .sub {{ font-size: 14px; font-weight: 600; color: #475569; margin-top: 2px; }}
  .stage-card {{
    flex: 1;
    background: {stage_bg};
    border-radius: 26px;
    border: 2px solid #E2E8F0;
    box-shadow: 0 12px 34px rgba(15, 23, 42, 0.08);
    padding: 18px 28px 14px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    overflow: hidden;
  }}
  .stage-img {{
    width: 100%;
    height: 625px;
    object-fit: contain;
    display: block;
    -webkit-mask-image: radial-gradient(ellipse 96% 96% at 50% 50%, #000 84%, transparent 100%);
    mask-image: radial-gradient(ellipse 96% 96% at 50% 50%, #000 84%, transparent 100%);
  }}
  .view-bar {{
    width: 100%;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    text-align: center;
    padding-top: 10px;
    border-top: 1.5px dashed #CBD5E1;
  }}
  .view-bar span {{
    font-size: 13px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: 0.6px;
  }}
  .spec-strip {{
    display: grid;
    grid-template-columns: 1.2fr 1fr 1fr;
    gap: 18px;
  }}
  .spec-card {{
    background: #FFFFFF;
    border: 2px solid #E2E8F0;
    border-radius: 20px;
    padding: 14px 20px;
    box-shadow: 0 6px 18px rgba(15, 23, 42, 0.05);
    display: flex;
    align-items: center;
    gap: 16px;
  }}
  {PATCH_CSS}
  .spec-kicker {{
    font-size: 10.5px;
    font-weight: 900;
    color: #F97316;
    letter-spacing: 0.8px;
    margin-bottom: 4px;
  }}
  .spec-title {{
    font-size: 15px;
    font-weight: 800;
    color: #0D2B6B;
    margin-bottom: 3px;
  }}
  .spec-desc {{
    font-size: 12.5px;
    font-weight: 600;
    color: #475569;
    line-height: 1.38;
  }}
  .bottom-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #0D2B6B;
    color: #FFFFFF;
    padding: 12px 24px;
    border-radius: 16px;
  }}
  .swatches {{ display: flex; gap: 10px; flex-wrap: wrap; }}
  .swatch {{
    display: flex; align-items: center; gap: 7px;
    font-size: 12px; font-weight: 700; color: #0F172A;
    background: #FFFFFF; padding: 5px 12px; border-radius: 999px;
  }}
  .dot {{ width: 12px; height: 12px; border-radius: 50%; border: 1px solid rgba(0,0,0,0.22); }}
  .contact {{ font-size: 12.5px; font-weight: 700; color: #FACC15; }}
</style>
</head>
<body>
  <div class="top-bar">
    <div class="top-left">
      <img src="{logo_top_uri}" alt="Hugs and Giggles"/>
      <div>
        <h1>{opt['title']}</h1>
        <div class="sub">{opt['subtitle']}</div>
      </div>
    </div>
    <span class="badge" style="background:{opt['badge_bg']};color:{opt['badge_fg']};margin-bottom:0;padding:8px 18px;font-size:12.5px;">{opt['badge']}</span>
  </div>

  <div class="stage-card">
    <img src="{img_uri}" alt="{opt['title']}" class="stage-img"/>
    <div class="view-bar">
      <span>FRONT VIEW • BOYS</span>
      <span>FRONT VIEW • GIRLS</span>
      <span>BACK VIEW • PLAIN ORANGE</span>
    </div>
  </div>

  <div class="spec-strip">
    <div class="spec-card">
      {patch_html}
      <div>
        <div class="spec-kicker">LEFT CHEST BADGE (EXACT ARTWORK)</div>
        <div class="spec-title">{opt['patch_label']}</div>
        <div class="spec-desc">Full-colour <strong>H&amp;G</strong> icon only on clean white patch so navy &amp; orange stay crisp against the orange polo.</div>
      </div>
    </div>
    <div class="spec-card">
      <div>
        <div class="spec-kicker">POLO T-SHIRT &amp; TRIM</div>
        <div class="spec-title">Bright Orange Cotton-Pique Polo</div>
        <div class="spec-desc">{opt['collar_spec']}. Back side kept completely plain orange.</div>
      </div>
    </div>
    <div class="spec-card">
      <div>
        <div class="spec-kicker">BOTTOM &amp; COMFORT FIT</div>
        <div class="spec-title">Unisex Royal Navy Ribbed Jogger</div>
        <div class="spec-desc">{opt['bottom_spec']}. Built for active 2–6 year olds.</div>
      </div>
    </div>
  </div>

  <div class="bottom-bar">
    <div class="swatches">{swatches_html}</div>
    <div class="contact">Hugs and Giggles • +91 85117 41151 • Kasindra, Ahmedabad</div>
  </div>
</body>
</html>"""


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
    logo_top_uri = b64_uri(ASSETS_BOARD / "logo_top_noR.png")
    logo_hg_uri = b64_uri(ASSETS_BOARD / "logo_hg.png")

    tmp_files = []
    cmp_html = BASE_DIR / "_tmp_uniform_cmp.html"
    cmp_html.write_text(build_comparison_html(logo_top_uri, logo_hg_uri), encoding="utf-8")
    tmp_files.append(cmp_html)

    single_jobs = []
    for opt in OPTIONS:
        html_path = BASE_DIR / f"_tmp_{opt['id']}.html"
        html_path.write_text(build_single_html(opt, logo_top_uri, logo_hg_uri), encoding="utf-8")
        tmp_files.append(html_path)
        single_jobs.append((opt, html_path.name))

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

    generated_pngs = []
    try:
        cmp_png = BASE_DIR / "Hugs_and_Giggles_Uniform_Comparison.png"
        capture_png(driver, port, cmp_html.name, cmp_png, 1920, 1180, scale=2)
        generated_pngs.append(cmp_png)
        print("Saved:", cmp_png.name, Image.open(cmp_png).size)

        for opt, html_name in single_jobs:
            out_png = BASE_DIR / opt["filename"]
            capture_png(driver, port, html_name, out_png, 1600, 1120, scale=2)
            generated_pngs.append(out_png)
            print("Saved:", out_png.name, Image.open(out_png).size)

        pdf_out = BASE_DIR / "Hugs_and_Giggles_Uniform_Exploration_Booklet.pdf"
        pil_pages = [Image.open(p).convert("RGB") for p in generated_pngs]
        pil_pages[0].save(pdf_out, "PDF", resolution=150.0, save_all=True, append_images=pil_pages[1:])
        print("Saved:", pdf_out.name, pdf_out.stat().st_size, "bytes")
    finally:
        driver.quit()
        server.shutdown()
        for p in tmp_files:
            if p.exists():
                p.unlink()


if __name__ == "__main__":
    main()

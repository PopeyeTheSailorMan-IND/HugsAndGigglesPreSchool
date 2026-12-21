"""
Hugs and Giggles — Office Posters Builder (3 x 3 ft Acrylic Pair)

Outputs:
  --previews-only (default): Shareable 1800x1800 px high-quality JPEGs for founder approval
  --print-pack:              1:10 Vector PDF (3.6 x 3.6 in -> print 36 x 36 in) + 150 DPI full-size JPG
  --full-dpi 300:            Override print JPG DPI (e.g. 150 or 300)
"""

import argparse
import base64
import html
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from PIL import Image
from reportlab.graphics.barcode import qr

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR.parent.parent
CONTENT_PATH = BASE_DIR / "posters_content.json"
PREVIEWS_DIR = BASE_DIR / "previews"
PRINT_DIR = BASE_DIR / "print"

CW, CH = 1800, 1800  # 50 px = 1 in on a 36 x 36 in (3 x 3 ft) canvas


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def build_qr_svg(url: str, size_px: int, color: str) -> str:
    widget = qr.QrCodeWidget(url)
    widget.draw()
    modules = widget.qr.modules
    n = len(modules)
    cell = size_px / n
    rects = []
    for r, row in enumerate(modules):
        for c, val in enumerate(row):
            if val:
                rects.append(
                    f'<rect x="{c * cell:.2f}" y="{r * cell:.2f}" '
                    f'width="{cell + 0.35:.2f}" height="{cell + 0.35:.2f}" fill="{color}"/>'
                )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size_px}" height="{size_px}" '
        f'viewBox="0 0 {size_px} {size_px}">{"".join(rects)}</svg>'
    )


def find_browser() -> str:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise FileNotFoundError("Chrome or Edge not found for headless rendering.")


def run_chrome(browser: str, extra_args: list, out_file: Path, timeout_s: int = 120) -> None:
    last_err = None
    for _ in range(2):
        profile = tempfile.mkdtemp(prefix="hg_office_chrome_")
        try:
            if out_file.exists():
                out_file.unlink()
            subprocess.run(
                [
                    browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                    f"--user-data-dir={profile}",
                ] + extra_args,
                check=True, timeout=timeout_s,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            if out_file.exists():
                return
        except Exception as exc:
            last_err = exc
        finally:
            shutil.rmtree(profile, ignore_errors=True)
    raise RuntimeError(f"Chrome render failed for {out_file.name}: {last_err}")


def common_css(bg_hex: str, pdf_size_in: tuple[float, float] | None) -> str:
    if pdf_size_in is not None:
        pw, ph = pdf_size_in
        page_css = f"@page {{ size: {pw}in {ph}in; margin: 0; }}"
        body_css = f"width: {pw}in; height: {ph}in; overflow: hidden;"
        scale = (pw * 96.0) / CW
        canvas_transform = f"transform: scale({scale:.6f}); transform-origin: top left;"
    else:
        page_css = ""
        body_css = f"width: {CW}px; height: {CH}px; overflow: hidden;"
        canvas_transform = ""

    return f"""
    {page_css}
    * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
    html, body {{
      {body_css}
      font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
      background: {bg_hex};
      color: #0D2B6B;
    }}
    .canvas {{
      position: relative;
      width: {CW}px;
      height: {CH}px;
      {canvas_transform}
      background: {bg_hex};
      overflow: hidden;
    }}
    /* Subtle organic paper wash accents inside safe border */
    .wash-tr {{
      position: absolute;
      top: -120px; right: -120px;
      width: 560px; height: 560px;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(250, 204, 21, 0.14) 0%, rgba(250, 204, 21, 0) 70%);
      pointer-events: none;
    }}
    .wash-bl {{
      position: absolute;
      bottom: -140px; left: -140px;
      width: 620px; height: 620px;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(14, 165, 233, 0.08) 0%, rgba(14, 165, 233, 0) 70%);
      pointer-events: none;
    }}
    .inner {{
      position: relative;
      z-index: 2;
      width: 100%;
      height: 100%;
      padding: 96px 104px 92px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: space-between;
    }}
    /* Eyebrow Pill */
    .eyebrow {{
      display: inline-flex;
      align-items: center;
      gap: 12px;
      padding: 12px 30px;
      border-radius: 999px;
      font-size: 20px;
      font-weight: 800;
      letter-spacing: 0.18em;
      text-transform: uppercase;
    }}
    .eyebrow-dot {{
      width: 10px; height: 10px; border-radius: 50%;
    }}
    /* Cohesive Laser-Aligned Minimal Office Footer (Stud-safe corners) */
    .office-footer {{
      width: 100%;
      padding-top: 26px;
      border-top: 2px solid rgba(13, 43, 107, 0.12);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 32px;
      flex-shrink: 0;
    }}
    .ft-left {{
      display: flex;
      align-items: center;
      gap: 28px;
    }}
    .ft-logo {{
      height: 66px;
      width: auto;
      display: block;
    }}
    .ft-divider {{
      width: 2px;
      height: 44px;
      background: rgba(13, 43, 107, 0.18);
    }}
    .ft-motto-wrap {{
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .ft-brand {{
      font-size: 22px;
      font-weight: 800;
      color: #0D2B6B;
      letter-spacing: -0.01em;
    }}
    .ft-motto {{
      font-size: 18px;
      font-weight: 600;
      color: #475569;
      letter-spacing: 0.04em;
    }}
    .ft-motto span {{
      color: #F97316;
      font-weight: 900;
      margin: 0 5px;
    }}
    .ft-right {{
      display: flex;
      align-items: center;
      gap: 16px;
    }}
    .ft-phone-icon {{
      width: 56px; height: 56px;
      border-radius: 50%;
      background: #0D2B6B;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 8px 18px rgba(13, 43, 107, 0.16);
      flex-shrink: 0;
    }}
    .ft-phone-meta {{
      display: flex;
      flex-direction: column;
      gap: 2px;
    }}
    .ft-phone-label {{
      font-size: 13px;
      font-weight: 800;
      letter-spacing: 0.14em;
      color: #16A34A;
      text-transform: uppercase;
    }}
    .ft-phone-num {{
      font-size: 30px;
      font-weight: 800;
      color: #0D2B6B;
      letter-spacing: -0.01em;
      font-variant-numeric: tabular-nums;
    }}
    """


def footer_html(logo_uri: str, phone: str) -> str:
    return f"""
    <footer class="office-footer">
      <div class="ft-left">
        <img class="ft-logo" src="{logo_uri}" alt="Hugs and Giggles Logo" />
        <div class="ft-divider"></div>
        <div class="ft-motto-wrap">
          <div class="ft-brand">Hugs and Giggles</div>
          <div class="ft-motto">Play<span>•</span>Learn<span>•</span>Explore<span>•</span>Grow</div>
        </div>
      </div>
      <div class="ft-right">
        <div class="ft-phone-icon">
          <svg viewBox="0 0 24 24" width="26" height="26" fill="#FFFFFF">
            <path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.24c1.12.37 2.33.57 3.6.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.27.2 2.48.57 3.6a1 1 0 0 1-.25 1z"/>
          </svg>
        </div>
        <div class="ft-phone-meta">
          <div class="ft-phone-label">Call or WhatsApp</div>
          <div class="ft-phone-num">{html.escape(phone)}</div>
        </div>
      </div>
    </footer>
    """


def build_poster_1_html(
    poster: dict, brand: dict, logo_uri: str, art_uri: str, pdf_size_in: tuple[float, float] | None
) -> str:
    bg = "#FDFAE9"  # matches artwork edge pixel (253, 250, 233)
    qr_svg = build_qr_svg(poster["qr"]["url"], 144, "#0D2B6B")
    values_html = '<span class="mv-dot">•</span>'.join(
        f'<span class="mv-item">{html.escape(v)}</span>' for v in poster["micro_values"]
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Office Poster 1 — Feedback is Breakfast For Us</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet"/>
<style>
  {common_css(bg, pdf_size_in)}
  .p1-wash-peach {{
    position: absolute;
    top: -120px; left: -100px;
    width: 640px; height: 640px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(249, 115, 22, 0.08) 0%, rgba(249, 115, 22, 0) 68%);
    pointer-events: none;
  }}
  .top-block {{
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    width: 100%;
    position: relative;
    z-index: 3;
  }}
  .eyebrow-p1 {{
    background: rgba(249, 115, 22, 0.11);
    color: #EA580C;
    border: 1.5px solid rgba(249, 115, 22, 0.28);
    margin-bottom: 34px;
  }}
  .eyebrow-p1 .eyebrow-dot {{ background: #F97316; }}
  .quote-stage {{
    position: relative;
    margin-bottom: 28px;
  }}
  .big-quote-mark {{
    position: absolute;
    top: -66px;
    left: -82px;
    font-size: 210px;
    font-weight: 900;
    line-height: 1;
    color: #FACC15;
    opacity: 0.42;
    font-family: Georgia, serif;
    user-select: none;
    pointer-events: none;
  }}
  .p1-headline {{
    position: relative;
    z-index: 2;
    font-size: 112px;
    font-weight: 900;
    line-height: 1.03;
    letter-spacing: -0.04em;
    color: #0D2B6B;
  }}
  .hl-word {{
    color: #F97316;
    position: relative;
    display: inline-block;
  }}
  .hl-underline {{
    position: absolute;
    left: -6px;
    right: -6px;
    bottom: -10px;
    width: calc(100% + 12px);
    height: 22px;
  }}
  .p1-copy {{
    max-width: 1220px;
    font-size: 31px;
    font-weight: 500;
    line-height: 1.48;
    color: #334155;
    margin-top: 20px;
  }}
  .micro-values {{
    margin-top: 24px;
    display: inline-flex;
    align-items: center;
    gap: 20px;
    padding: 12px 34px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.72);
    border: 1.5px solid rgba(13, 43, 107, 0.08);
    box-shadow: 0 6px 20px rgba(13, 43, 107, 0.04);
  }}
  .mv-item {{
    font-size: 21px;
    font-weight: 700;
    color: #0D2B6B;
    letter-spacing: 0.01em;
  }}
  .mv-dot {{
    color: #F97316;
    font-size: 22px;
    font-weight: 900;
  }}
  .hero-stage {{
    position: relative;
    z-index: 1;
    width: 100%;
    height: 700px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: -22px 0 -16px;
    pointer-events: none;
  }}
  .hero-art-p1 {{
    width: 830px;
    height: 830px;
    object-fit: contain;
    mix-blend-mode: multiply;
    -webkit-mask-image: radial-gradient(ellipse 68% 68% at 50% 50%, #000 72%, transparent 100%);
    mask-image: radial-gradient(ellipse 68% 68% at 50% 50%, #000 72%, transparent 100%);
  }}
  .qr-pill-bar {{
    position: relative;
    z-index: 3;
    display: flex;
    align-items: center;
    gap: 28px;
    background: #FFFFFF;
    border: 2px solid rgba(249, 115, 22, 0.25);
    border-radius: 28px;
    padding: 18px 34px 18px 20px;
    box-shadow: 0 18px 42px rgba(13, 43, 107, 0.09);
    margin-bottom: 18px;
  }}
  .qr-box {{
    width: 144px;
    height: 144px;
    background: #FFFFFF;
    border-radius: 16px;
    padding: 8px;
    border: 1.5px solid rgba(13, 43, 107, 0.10);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .qr-box svg {{
    width: 100%;
    height: 100%;
    display: block;
  }}
  .qr-info {{
    display: flex;
    flex-direction: column;
    gap: 8px;
    text-align: left;
    max-width: 680px;
  }}
  .qr-badge {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    width: fit-content;
    padding: 6px 16px;
    border-radius: 999px;
    background: rgba(22, 163, 74, 0.12);
    color: #15803D;
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }}
  .qr-title {{
    font-size: 31px;
    font-weight: 800;
    color: #0D2B6B;
    line-height: 1.15;
    letter-spacing: -0.02em;
  }}
  .qr-sub {{
    font-size: 20px;
    font-weight: 500;
    color: #475569;
    line-height: 1.35;
  }}
  .qr-sub strong {{ color: #0D2B6B; font-weight: 700; }}
</style>
</head>
<body>
<div class="canvas">
  <div class="p1-wash-peach"></div>
  <div class="wash-tr"></div>
  <div class="wash-bl"></div>
  <div class="inner">
    <div class="top-block">
      <div class="eyebrow eyebrow-p1">
        <span class="eyebrow-dot"></span>
        <span>{html.escape(poster["eyebrow"])}</span>
      </div>
      <div class="quote-stage">
        <div class="big-quote-mark">&ldquo;</div>
        <h1 class="p1-headline">
          Feedback is<br/>
          <span class="hl-word">breakfast
            <svg class="hl-underline" viewBox="0 0 360 22" fill="none" preserveAspectRatio="none">
              <path d="M5 15 C 95 4, 260 3, 355 13" stroke="#FACC15" stroke-width="11" stroke-linecap="round" opacity="0.88"/>
            </svg>
          </span> for us.
        </h1>
      </div>
      <p class="p1-copy">
        {html.escape(poster["supporting_copy"])}
      </p>
      <div class="micro-values">
        {values_html}
      </div>
    </div>

    <div class="hero-stage">
      <img class="hero-art-p1" src="{art_uri}" alt="Warm sunlit morning cup, notebook and sprouting plant watercolor"/>
    </div>

    <div class="qr-pill-bar">
      <div class="qr-box">{qr_svg}</div>
      <div class="qr-info">
        <div class="qr-badge">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="#16A34A">
            <path d="M12.04 2a9.9 9.9 0 0 0-8.46 15.05L2.2 22l5.1-1.33A9.9 9.9 0 1 0 12.04 2zm5.77 14.1c-.24.68-1.4 1.3-1.93 1.38-.5.08-1.13.1-1.82-.11-.42-.14-.96-.31-1.65-.61-2.9-1.25-4.79-4.18-4.93-4.37-.15-.2-1.18-1.57-1.18-3s.75-2.12 1.02-2.4c.26-.3.57-.37.76-.37h.55c.17 0 .41-.07.64.49.24.58.81 1.98.88 2.12.08.15.13.32.02.52-.1.2-.15.32-.3.5-.15.17-.31.38-.44.51-.15.15-.3.31-.13.6.17.3.76 1.25 1.63 2.02 1.12 1 2.06 1.3 2.36 1.45.29.15.46.12.63-.07.17-.2.73-.85.92-1.14.2-.3.39-.24.66-.15.27.1 1.7.8 1.99.95.29.14.48.22.55.34.07.12.07.7-.17 1.38z"/>
          </svg>
          WhatsApp Direct
        </div>
        <div class="qr-title">Scan to Share Feedback<br/>&amp; Positive Suggestions</div>
        <div class="qr-sub">Opens a quick message on WhatsApp &bull; <strong>Every voice matters</strong></div>
      </div>
    </div>

    {footer_html(logo_uri, brand["phone"])}
  </div>
</div>
</body>
</html>
"""


PILLAR_ICONS = {
    "Academics": '<path d="M4 5.5C6.5 4.2 9.5 4.2 12 5.8c2.5-1.6 5.5-1.6 8-.3V19c-2.5-1.3-5.5-1.3-8 .3-2.5-1.6-5.5-1.6-8-.3z"/><path d="M12 5.8v13.5"/>',
    "Behaviour": '<circle cx="12" cy="12" r="9"/><path d="M8.5 14.3c1.1 1.8 5.9 1.8 7 0"/><circle cx="9.2" cy="10" r="1"/><circle cx="14.8" cy="10" r="1"/>',
    "Life Values": '<path d="M12 21V11"/><path d="M12 13c-3.8 0-6.5-2.6-6.5-6.5 3.9 0 6.5 2.7 6.5 6.5z"/><path d="M12 11c0-3.8 2.6-6.5 6.5-6.5 0 3.9-2.7 6.5-6.5 6.5z"/>',
}


def build_poster_2_html(
    poster: dict, brand: dict, logo_uri: str, art_uri: str, pdf_size_in: tuple[float, float] | None
) -> str:
    bg = "#FEFAEE"  # matches artwork edge pixel (254, 250, 238)

    pillar_cards = []
    for i, pillar in enumerate(poster["pillars"]):
        c = pillar["accent"]
        title = pillar["title"]
        icon_svg = (
            f'<svg viewBox="0 0 24 24" width="34" height="34" fill="none" stroke="{c}" '
            f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
            f'{PILLAR_ICONS.get(title, "")}</svg>'
        )
        items_html = "".join(
            f"""
            <li class="p2-li">
              <span class="p2-check" style="background:{c}1C; color:{c}; border-color:{c}44;">
                <svg viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="{c}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M3 8.5l3.2 3.2L13 4.8"/>
                </svg>
              </span>
              <span>{html.escape(pt)}</span>
            </li>
            """
            for pt in pillar["points"]
        )
        pillar_cards.append(
            f"""
            <div class="p2-card" style="--accent:{c};">
              <div class="p2-card-top" style="background:{c};"></div>
              <div class="p2-card-head">
                <div class="p2-icon-wrap" style="background:{c}15; border-color:{c}35;">{icon_svg}</div>
                <span class="p2-step" style="color:{c};">0{i + 1}</span>
              </div>
              <h2 class="p2-card-title">{html.escape(title)}</h2>
              <div class="p2-card-sub" style="color:{c};">{html.escape(pillar["subtitle"])}</div>
              <div class="p2-sep"></div>
              <ul class="p2-ul">{items_html}</ul>
            </div>
            """
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Office Poster 2 — What Hugs and Giggles Adds to Your Child's Journey</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet"/>
<style>
  {common_css(bg, pdf_size_in)}
  .p2-wash-green {{
    position: absolute;
    bottom: 120px; right: -120px;
    width: 580px; height: 580px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(22, 163, 74, 0.08) 0%, rgba(22, 163, 74, 0) 70%);
    pointer-events: none;
  }}
  .p2-top {{
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    width: 100%;
    flex-shrink: 0;
  }}
  .eyebrow-p2 {{
    background: rgba(13, 43, 107, 0.07);
    color: #0D2B6B;
    border: 1.5px solid rgba(13, 43, 107, 0.16);
    margin-bottom: 24px;
  }}
  .eyebrow-p2 .eyebrow-dot {{ background: #16A34A; }}
  .p2-headline {{
    font-size: 80px;
    font-weight: 900;
    line-height: 1.07;
    letter-spacing: -0.035em;
    color: #0D2B6B;
  }}
  .p2-hl {{
    color: #F97316;
    position: relative;
    display: inline-block;
  }}
  .p2-hl-bar {{
    position: absolute;
    left: -4px; right: -4px; bottom: -16px;
    width: calc(100% + 8px);
    height: 15px;
  }}
  .p2-hero-wrap {{
    position: relative;
    width: 1680px;
    height: 560px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: -18px -44px -26px;
    flex-shrink: 0;
  }}
  .p2-hero-img {{
    width: 1520px;
    height: 560px;
    object-fit: cover;
    object-position: center 54%;
    mix-blend-mode: multiply;
    -webkit-mask-image:
      linear-gradient(to right, transparent 0%, #000 10%, #000 90%, transparent 100%),
      linear-gradient(to bottom, transparent 0%, #000 14%, #000 84%, transparent 100%);
    -webkit-mask-composite: source-in;
    mask-image:
      linear-gradient(to right, transparent 0%, #000 10%, #000 90%, transparent 100%),
      linear-gradient(to bottom, transparent 0%, #000 14%, #000 84%, transparent 100%);
    mask-composite: intersect;
  }}
  .p2-pillars {{
    width: 100%;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 30px;
    margin-top: 2px;
    flex-shrink: 0;
  }}
  .p2-card {{
    position: relative;
    background: rgba(255, 255, 255, 0.94);
    border-radius: 28px;
    border: 1.5px solid rgba(13, 43, 107, 0.08);
    padding: 36px 26px 34px;
    box-shadow: 0 18px 42px rgba(13, 43, 107, 0.065);
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }}
  .p2-card-top {{
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 9px;
  }}
  .p2-card-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 18px;
  }}
  .p2-icon-wrap {{
    width: 68px;
    height: 68px;
    border-radius: 20px;
    border: 1.5px solid;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .p2-step {{
    font-size: 32px;
    font-weight: 900;
    opacity: 0.24;
    letter-spacing: -0.02em;
  }}
  .p2-card-title {{
    font-size: 38px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: -0.025em;
    line-height: 1.1;
    margin-bottom: 8px;
  }}
  .p2-card-sub {{
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 0.005em;
    line-height: 1.25;
  }}
  .p2-sep {{
    width: 100%;
    height: 1.5px;
    background: rgba(13, 43, 107, 0.08);
    margin: 20px 0 22px;
  }}
  .p2-ul {{
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }}
  .p2-li {{
    display: flex;
    align-items: flex-start;
    gap: 13px;
    font-size: 21.5px;
    font-weight: 600;
    line-height: 1.34;
    color: #1E293B;
  }}
  .p2-check {{
    width: 28px;
    height: 28px;
    border-radius: 50%;
    border: 1.5px solid;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 2px;
  }}
  .p2-closing {{
    text-align: center;
    font-size: 27px;
    font-weight: 700;
    color: #0D2B6B;
    letter-spacing: -0.015em;
    line-height: 1.35;
    padding: 8px 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 16px;
  }}
  .spark {{
    color: #F97316;
    font-size: 24px;
    font-weight: 900;
  }}
</style>
</head>
<body>
<div class="canvas">
  <div class="wash-tr"></div>
  <div class="wash-bl"></div>
  <div class="p2-wash-green"></div>
  <div class="inner">
    <div class="p2-top">
      <div class="eyebrow eyebrow-p2">
        <span class="eyebrow-dot"></span>
        <span>{html.escape(poster["eyebrow"])}</span>
      </div>
      <h1 class="p2-headline">
        What Hugs and Giggles<br/>
        adds to your <span class="p2-hl">child&rsquo;s journey
          <svg class="p2-hl-bar" viewBox="0 0 460 16" fill="none" preserveAspectRatio="none">
            <path d="M5 11 C 130 3, 330 3, 455 10" stroke="#FACC15" stroke-width="9" stroke-linecap="round" opacity="0.88"/>
          </svg>
        </span>
      </h1>
    </div>

    <div class="p2-hero-wrap">
      <img class="p2-hero-img" src="{art_uri}" alt="Winding stepping-stone garden path watercolor"/>
    </div>

    <div class="p2-pillars">
      {"".join(pillar_cards)}
    </div>

    <div class="p2-closing">
      <span class="spark">&#10022;</span>
      <span>{html.escape(poster["closing_line"])}</span>
      <span class="spark">&#10022;</span>
    </div>

    {footer_html(logo_uri, brand["phone"])}
  </div>
</div>
</body>
</html>
"""


def render_html_to_jpeg(browser: str, html_content: str, out_jpg: Path, scale_px: int = 1800, quality: int = 93) -> None:
    tmp_dir = Path(tempfile.mkdtemp(prefix="hg_off_render_"))
    try:
        html_file = tmp_dir / "poster.html"
        png_file = tmp_dir / "poster.png"
        html_file.write_text(html_content, encoding="utf-8")
        dsf = max(1.0, scale_px / CW)
        run_chrome(
            browser,
            [
                f"--window-size={CW},{CH}",
                f"--force-device-scale-factor={dsf:.4f}",
                "--virtual-time-budget=8000",
                f"--screenshot={png_file}",
                html_file.as_uri(),
            ],
            png_file,
        )
        with Image.open(png_file) as im:
            rgb = im.convert("RGB")
            if rgb.size != (scale_px, scale_px):
                rgb = rgb.resize((scale_px, scale_px), Image.Resampling.LANCZOS)
            out_jpg.parent.mkdir(parents=True, exist_ok=True)
            rgb.save(out_jpg, "JPEG", quality=quality, optimize=True, subsampling=0, dpi=(150 if scale_px >= 5400 else 96, 150 if scale_px >= 5400 else 96))
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def render_html_to_pdf(browser: str, html_content: str, out_pdf: Path) -> None:
    tmp_dir = Path(tempfile.mkdtemp(prefix="hg_off_pdf_"))
    try:
        html_file = tmp_dir / "poster.html"
        html_file.write_text(html_content, encoding="utf-8")
        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        run_chrome(
            browser,
            [
                "--virtual-time-budget=8000",
                "--no-pdf-header-footer",
                f"--print-to-pdf={out_pdf}",
                html_file.as_uri(),
            ],
            out_pdf,
        )
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--previews-only", action="store_true", help="Export 1800x1800 px JPEGs for founder approval")
    ap.add_argument("--print-pack", action="store_true", help="Export 1:10 Vector PDF + full-size high-res JPGs")
    ap.add_argument("--full-dpi", type=int, default=150, help="DPI for full-size 36x36 in print JPG")
    args = ap.parse_args()

    if not args.previews_only and not args.print_pack:
        args.previews_only = True

    content = json.loads(CONTENT_PATH.read_text(encoding="utf-8"))
    brand = {
        "name": "Hugs and Giggles",
        "phone": content["specs"]["footer"]["phone"],
    }
    logo_path = WORKSPACE_DIR / content["specs"]["logo_path"]
    art1_path = BASE_DIR / "artwork" / "office_1_feedback_hero.jpg"
    art2_path = BASE_DIR / "artwork" / "office_2_journey_hero.jpg"

    logo_uri = b64_uri(logo_path)
    art1_uri = b64_uri(art1_path)
    art2_uri = b64_uri(art2_path)
    browser = find_browser()

    p1 = content["posters"][0]
    p2 = content["posters"][1]

    if args.previews_only:
        out1 = PREVIEWS_DIR / "Office_Poster_1_Feedback_Is_Breakfast_PREVIEW.jpg"
        out2 = PREVIEWS_DIR / "Office_Poster_2_Childs_Journey_PREVIEW.jpg"
        print("Rendering Poster 1 preview JPEG...")
        render_html_to_jpeg(browser, build_poster_1_html(p1, brand, logo_uri, art1_uri, None), out1, scale_px=1800, quality=93)
        print(f"Saved: {out1} ({out1.stat().st_size // 1024} KB)")

        print("Rendering Poster 2 preview JPEG...")
        render_html_to_jpeg(browser, build_poster_2_html(p2, brand, logo_uri, art2_uri, None), out2, scale_px=1800, quality=93)
        print(f"Saved: {out2} ({out2.stat().st_size // 1024} KB)")

    if args.print_pack:
        full_px = 36 * args.full_dpi
        for idx, (p, builder, art_uri, slug) in enumerate(
            [
                (p1, build_poster_1_html, art1_uri, "Office_Poster_1_Feedback_Is_Breakfast_3x3ft"),
                (p2, build_poster_2_html, art2_uri, "Office_Poster_2_Childs_Journey_3x3ft"),
            ],
            start=1,
        ):
            pdf_out = PRINT_DIR / f"{slug}_PRINT_1to10.pdf"
            jpg_out = PRINT_DIR / f"{slug}_PRINT_{args.full_dpi}DPI.jpg"
            print(f"Rendering Poster {idx} print PDF (1:10 -> 3.6x3.6 in)...")
            render_html_to_pdf(browser, builder(p, brand, logo_uri, art_uri, (3.6, 3.6)), pdf_out)
            print(f"Saved: {pdf_out} ({pdf_out.stat().st_size // 1024} KB)")
            print(f"Rendering Poster {idx} full-size JPG ({full_px}x{full_px} px)...")
            render_html_to_jpeg(browser, builder(p, brand, logo_uri, art_uri, None), jpg_out, scale_px=full_px, quality=94)
            print(f"Saved: {jpg_out} ({jpg_out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

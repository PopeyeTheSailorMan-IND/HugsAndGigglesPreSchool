"""
Hugs and Giggles — Waiting Area 4-Theme Watercolor Editorial Poster Builder (3 x 3 ft Acrylic)

Usage:
  # 1. Previews first (recommended):
  python generate_waiting_area_4_themes.py --previews-only

  # 2. After founder approval — export Acrylic print-ready pack (1:10 Vector PDF + 150/300 DPI JPG):
  python generate_waiting_area_4_themes.py --full-dpi 150
  python generate_waiting_area_4_themes.py --full-dpi 300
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

ICON_SVGS = {
    # Poster 1
    "First Social World": '<circle cx="9" cy="9" r="3.2"/><path d="M3.5 19c0-2.9 2.5-5 5.5-5s5.5 2.1 5.5 5"/><circle cx="16.5" cy="10" r="2.5"/><path d="M15.8 14.2c2.5.2 4.7 2 4.7 4.8"/>',
    "Confidence Beyond Home": '<path d="M12 3l2.6 5.3 5.9.8-4.3 4.1 1 5.8L12 16.2 6.8 19l1-5.8L3.5 9.1l5.9-.8z"/>',
    "School Readiness": '<path d="M4 5.5C6.5 4.2 9.5 4.2 12 5.8c2.5-1.6 5.5-1.6 8-.3V19c-2.5-1.3-5.5-1.3-8 .3-2.5-1.6-5.5-1.6-8-.3z"/><path d="M12 5.8v13.5"/>',
    "Language & Expression": '<path d="M4 6a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-6l-4.5 3.5V16H6a2 2 0 0 1-2-2z"/><circle cx="9" cy="10" r="1"/><circle cx="12" cy="10" r="1"/><circle cx="15" cy="10" r="1"/>',
    "Healthy Daily Habits": '<path d="M12 21c-4.5 0-7.5-3.2-7.5-7.4C4.5 8.8 10 5 12 3c2 2 7.5 5.8 7.5 10.6 0 4.2-3 7.4-7.5 7.4z"/><path d="M9.5 14.5c.8 1.5 2.4 2 4 1.6"/>',
    # Poster 2
    "Language & Phonics": '<path d="M4 6a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-6l-4 3.5V16H6a2 2 0 0 1-2-2z"/><path d="M8.5 8.5h7M8.5 12h4.5"/>',
    "Early Maths & Logic": '<rect x="3.5" y="12.5" width="7" height="7" rx="1.5"/><circle cx="16.5" cy="16" r="3.5"/><polygon points="12,3.5 16,10.5 8,10.5"/>',
    "Motor Skills": '<path d="M18 4l2 2-9.5 9.5L7 16.5 8 13z"/><path d="M4 20h16"/>',
    "Sensory Discovery": '<circle cx="10.5" cy="10.5" r="5.5"/><path d="M15 15l5 5"/><path d="M10.5 7.5v6M7.5 10.5h6"/>',
    "Art & Creativity": '<path d="M12 3.5a8.5 8.5 0 0 0 0 17c1.6 0 2.3-1 2.3-2s-.7-1.7-.7-2.4c0-.9.8-1.6 2-1.6h2.2A2.7 2.7 0 0 0 20.5 12c0-4.7-3.8-8.5-8.5-8.5z"/><circle cx="8.5" cy="10.5" r="1"/><circle cx="11.5" cy="7.5" r="1"/><circle cx="15" cy="9" r="1"/>',
    "Values & Good Habits": '<path d="M12 20.2S4.5 15.2 4.5 9.5A4.2 4.2 0 0 1 12 7a4.2 4.2 0 0 1 7.5 2.5c0 5.7-7.5 10.7-7.5 10.7z"/>',
    # Poster 3
    "Hands-On Play": '<rect x="4" y="11" width="7" height="8" rx="1.5"/><rect x="13" y="5" width="7" height="7" rx="1.5"/><rect x="13" y="14" width="7" height="5" rx="1.5"/>',
    "Talk, Listen & Read": '<path d="M4 5.5C6.5 4.2 9.5 4.2 12 5.8c2.5-1.6 5.5-1.6 8-.3V18.5c-2.5-1.3-5.5-1.3-8 .3-2.5-1.6-5.5-1.6-8-.3z"/><path d="M12 5.8v13"/>',
    "Move & Balance": '<circle cx="12" cy="5.5" r="2.2"/><path d="M6 10.5l6-1.5 6 1.5M12 9v5.5l-4 5M12 14.5l4 5"/>',
    "Curiosity & Nature": '<path d="M12 21V11"/><path d="M12 13c-3.8 0-6.5-2.6-6.5-6.5 3.9 0 6.5 2.7 6.5 6.5z"/><path d="M12 11c0-3.8 2.6-6.5 6.5-6.5 0 3.9-2.7 6.5-6.5 6.5z"/>',
    "Screen-Free Connection": '<circle cx="12" cy="12" r="4"/><path d="M12 3.5v2.2M12 18.3v2.2M3.5 12h2.2M18.3 12h2.2M6 6l1.5 1.5M16.5 16.5L18 18M18 6l-1.5 1.5M7.5 16.5L6 18"/>',
    # Poster 4
    "Naming Feelings": '<circle cx="12" cy="12" r="8.5"/><path d="M8.5 14.2c1.1 1.7 5.9 1.7 7 0"/><circle cx="9.2" cy="10" r="1"/><circle cx="14.8" cy="10" r="1"/>',
    "Empathy & Kindness": '<path d="M12 20S4.5 15 4.5 9.4A4.1 4.1 0 0 1 12 7a4.1 4.1 0 0 1 7.5 2.4C19.5 15 12 20 12 20z"/>',
    "Self-Regulation": '<path d="M4 12c2.5-4.5 5.5-4.5 8 0s5.5 4.5 8 0"/><path d="M6.5 17c2-2.2 3.8-2.2 5.5 0s3.5 2.2 5.5 0"/>',
    "Self-Care & Hygiene": '<path d="M12 3.5C9.5 7 6.5 10.2 6.5 13.8a5.5 5.5 0 0 0 11 0c0-3.6-3-6.8-5.5-10.3z"/>',
    "Little Helpers": '<path d="M12 3.5l2.1 4.8L19 9.2l-3.7 3.5.9 5-4.2-2.4-4.2 2.4.9-5L5 9.2l4.9-.9z"/>',
    "Polite Manners": '<circle cx="12" cy="12" r="8.5"/><path d="M8.5 14s1.3 2 3.5 2 3.5-2 3.5-2"/><path d="M9 9.5h.01M15 9.5h.01"/><path d="M12 1.8v2.2M19.5 4.5l-1.5 1.5M4.5 4.5l1.5 1.5"/>',
}


def make_icon(title: str, color: str) -> str:
    paths = ICON_SVGS.get(title, '<circle cx="12" cy="12" r="6"/>')
    return (
        f'<svg viewBox="0 0 24 24" width="28" height="28" fill="none" '
        f'stroke="{color}" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">'
        f'{paths}</svg>'
    )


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
    for _ in range(2):
        profile = tempfile.mkdtemp(prefix="hg_wa4_chrome_")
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
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError):
            pass
        finally:
            shutil.rmtree(profile, ignore_errors=True)
    raise RuntimeError(f"Chrome render failed for {out_file.name}")


def render_points_html(poster: dict) -> str:
    pid = poster["id"]

    # Poster 4: balanced 2-column Heart & Practical Life split
    if "groups" in poster:
        blocks = []
        for g in poster["groups"]:
            rows = "".join(
                f"""
                <div class="p4-item" style="--c:{it['color']}">
                  <div class="icon-bubble" style="background:{it['color']}18; border-color:{it['color']}38">
                    {make_icon(it['title'], it['color'])}
                  </div>
                  <div>
                    <div class="pt-title">{html.escape(it['title'])}</div>
                    <div class="pt-text">{html.escape(it['text'])}</div>
                  </div>
                </div>
                """
                for it in g["items"]
            )
            blocks.append(
                f"""
                <div class="p4-col" style="--gc:{g['color']}">
                  <div class="group-pill" style="background:{g['color']}">{html.escape(g['label'])}</div>
                  <div class="group-rows">{rows}</div>
                </div>
                """
            )
        return f'<div class="groups-wrap">{"".join(blocks)}</div>'

    # Poster 2: airy 2x3 botanical learning tiles
    if pid == 2:
        cards = "".join(
            f"""
            <div class="p2-tile" style="--c:{pt['color']}">
              <div class="p2-top">
                <div class="icon-bubble" style="background:{pt['color']}1A; border-color:{pt['color']}40">
                  {make_icon(pt['title'], pt['color'])}
                </div>
                <span class="tile-num" style="color:{pt['color']}">0{i + 1}</span>
              </div>
              <div class="pt-title">{html.escape(pt['title'])}</div>
              <div class="pt-text">{html.escape(pt['text'])}</div>
            </div>
            """
            for i, pt in enumerate(poster["points"])
        )
        return f'<div class="p2-grid">{cards}</div>'

    # Poster 3: numbered wonder pathway with bright medallions
    if pid == 3:
        cards = "".join(
            f"""
            <div class="p3-row" style="--c:{pt['color']}">
              <div class="num-badge" style="background:{pt['color']}">0{i + 1}</div>
              <div class="p3-body">
                <div class="pt-title">{html.escape(pt['title'])}</div>
                <div class="pt-text">{html.escape(pt['text'])}</div>
              </div>
              <div class="icon-bubble soft-right" style="background:{pt['color']}16; border-color:{pt['color']}35">
                {make_icon(pt['title'], pt['color'])}
              </div>
            </div>
            """
            for i, pt in enumerate(poster["points"])
        )
        return f'<div class="p3-list">{cards}</div>'

    # Poster 1: editorial story ribbons
    cards = "".join(
        f"""
        <div class="p1-row" style="--c:{pt['color']}">
          <div class="icon-bubble lg" style="background:{pt['color']}1C; border-color:{pt['color']}44">
            {make_icon(pt['title'], pt['color'])}
          </div>
          <div class="p1-body">
            <div class="pt-title">{html.escape(pt['title'])}</div>
            <div class="pt-text">{html.escape(pt['text'])}</div>
          </div>
        </div>
        """
        for pt in poster["points"]
    )
    return f'<div class="p1-list">{cards}</div>'


def render_footer_html(brand: dict, footer_mode: str, qr_svg: str) -> str:
    minimal_strip = f"""
    <div class="footer-minimal">
      <span class="fm-brand">{html.escape(brand['name'])}</span>
      <span class="sep">•</span>
      <span>{html.escape(brand['tagline'])}</span>
    </div>
    """
    contact_bar = f"""
    <div class="footer-contact">
      <div class="fc-phone-wrap">
        <div class="fc-phone-icon">
          <svg viewBox="0 0 24 24" width="24" height="24" fill="#FFFFFF">
            <path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.24c1.12.37 2.33.57 3.6.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.27.2 2.48.57 3.6a1 1 0 0 1-.25 1z"/>
          </svg>
        </div>
        <div>
          <div class="fc-label">CALL OR WHATSAPP</div>
          <div class="fc-num">{html.escape(brand['phone'])}</div>
        </div>
      </div>
      <div class="fc-addr">
        <div><strong>{html.escape(brand['address_line1'])}</strong></div>
        <div>{html.escape(brand['address_line2'])}</div>
      </div>
      <div class="fc-qr">
        <div class="fc-qr-txt">Scan to chat<br/><span>on WhatsApp</span></div>
        <div class="fc-qr-box">{qr_svg}</div>
      </div>
    </div>
    """
    if footer_mode == "minimal":
        return minimal_strip
    if footer_mode == "both":
        return f'<div class="footer-both">{minimal_strip}{contact_bar}</div>'
    return contact_bar


def build_poster_html(
    poster: dict,
    brand: dict,
    preset: dict,
    footer_mode: str,
    logo_uri: str,
    boy_uri: str,
    girl_uri: str,
    hero_uri: str | None,
    pdf_size_in: tuple[float, float] | None = None,
) -> str:
    cw, ch = preset["canvas_px"]
    colors = brand["colors"]
    qr_svg = build_qr_svg(brand["whatsapp_url"], 78, colors["navy"]) if footer_mode in ("contact_qr", "both") else ""

    if pdf_size_in is not None:
        pw, ph = pdf_size_in
        page_css = f"@page {{ size: {pw}in {ph}in; margin: 0; }}"
        body_css = f"width: {pw}in; height: {ph}in; overflow: hidden;"
        scale_x = (pw * 96.0) / cw
        scale_y = (ph * 96.0) / ch
        canvas_transform = f"transform: scale({scale_x:.6f}, {scale_y:.6f}); transform-origin: top left;"
    else:
        page_css = ""
        body_css = f"width: {cw}px; height: {ch}px; overflow: hidden;"
        canvas_transform = ""

    hero_bg = f'<img class="hero-art" src="{hero_uri}" alt="watercolor illustration" />' if hero_uri else ""
    footnote_html = (
        f'<div class="footnote">{html.escape(poster["footnote"])}</div>'
        if poster.get("footnote")
        else ""
    )

    hl = html.escape(poster["headline_highlight_word"])
    l1 = html.escape(poster["headline_line1"])
    l2 = html.escape(poster["headline_line2"]).replace(
        hl, f'<span class="hl-accent">{hl}</span>'
    )

    # Slightly tighter spacing on Poster 3 (footnote) & Poster 4 (two groups)
    pid = poster["id"]
    head_mb = "18px" if pid in (1, 2) else "14px"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{html.escape(poster['slug'])}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet"/>
<style>
  {page_css}
  * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  html, body {{ {body_css} font-family: 'Inter', 'Segoe UI', Arial, sans-serif; background: {poster['bg_top']}; }}
  .canvas {{
    position: relative;
    width: {cw}px;
    height: {ch}px;
    {canvas_transform}
    background: linear-gradient(180deg, {poster['bg_top']} 0%, {poster['bg_bottom']} 100%);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
  }}
  .hero-art {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    opacity: 0.94;
    pointer-events: none;
    z-index: 0;
  }}
  /* Ultra-soft translucent veil ONLY in the central reading column so edges stay rich watercolor */
  .read-veil {{
    position: absolute;
    inset: 0;
    background: radial-gradient(ellipse 68% 62% at 50% 45%, rgba(255,255,255,0.62) 0%, rgba(255,255,255,0.22) 68%, rgba(255,255,255,0) 100%);
    z-index: 1;
    pointer-events: none;
  }}
  .content {{
    position: relative;
    z-index: 2;
    padding: 46px 86px 0;
    display: flex;
    flex-direction: column;
    flex: 1;
  }}
  .top-brand {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
  }}
  .logo {{ height: 60px; width: auto; display: block; }}
  .eyebrow {{
    background: {poster['accent']};
    color: #fff;
    font-size: 13.5px;
    font-weight: 800;
    letter-spacing: 1.5px;
    padding: 8px 18px;
    border-radius: 999px;
    border: 2.5px solid rgba(255,255,255,0.92);
    box-shadow: 0 6px 16px {poster['accent']}38;
  }}
  .hero-head {{
    text-align: center;
    margin-bottom: {head_mb};
  }}
  h1 {{
    font-size: 54px;
    font-weight: 900;
    line-height: 1.07;
    color: {colors['navy']};
    letter-spacing: -1.1px;
    margin-bottom: 9px;
  }}
  .hl-accent {{ color: {poster['accent']}; }}
  .subtitle {{
    font-size: 19.5px;
    font-weight: 600;
    line-height: 1.36;
    color: #334155;
    max-width: 840px;
    margin: 0 auto;
  }}

  /* Shared Icon & Text */
  .icon-bubble {{
    width: 52px;
    height: 52px;
    border-radius: 16px;
    border: 2px solid transparent;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .icon-bubble.lg {{ width: 58px; height: 58px; border-radius: 18px; }}
  .icon-bubble.soft-right {{ width: 50px; height: 50px; border-radius: 15px; }}
  .pt-title {{ font-size: 22.5px; font-weight: 800; color: {colors['navy']}; line-height: 1.18; letter-spacing: -0.2px; }}
  .pt-text {{ font-size: 17px; font-weight: 500; color: #334155; line-height: 1.32; margin-top: 3px; }}

  /* Poster 1: Editorial Story Ribbons */
  .p1-list {{ display: flex; flex-direction: column; gap: 15px; margin: auto 0; }}
  .p1-row {{
    background: rgba(255,255,255,0.88);
    backdrop-filter: blur(6px);
    border: 1.5px solid rgba(255,255,255,0.95);
    border-left: 7px solid var(--c);
    border-radius: 22px;
    padding: 18px 24px;
    box-shadow: 0 9px 24px rgba(13,43,107,0.068);
    display: flex;
    align-items: center;
    gap: 20px;
  }}
  .p1-body {{ flex: 1; }}

  /* Poster 2: Airy 2x3 Botanical Tiles */
  .p2-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; margin: auto 0; }}
  .p2-tile {{
    background: rgba(255,255,255,0.89);
    backdrop-filter: blur(6px);
    border: 1.5px solid rgba(255,255,255,0.95);
    border-top: 6px solid var(--c);
    border-radius: 24px;
    padding: 20px 22px 22px;
    min-height: 162px;
    box-shadow: 0 10px 24px rgba(13,43,107,0.068);
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 5px;
  }}
  .p2-top {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; }}
  .tile-num {{ font-size: 17px; font-weight: 900; letter-spacing: 0.5px; opacity: 0.68; }}

  /* Poster 3: Numbered Wonder Pathway */
  .p3-list {{ display: flex; flex-direction: column; gap: 15px; margin: auto 0; }}
  .p3-row {{
    background: rgba(255,255,255,0.89);
    backdrop-filter: blur(6px);
    border: 1.5px solid rgba(255,255,255,0.95);
    border-radius: 999px;
    padding: 15px 20px 15px 15px;
    box-shadow: 0 9px 22px rgba(13,43,107,0.068);
    display: flex;
    align-items: center;
    gap: 18px;
  }}
  .num-badge {{
    width: 56px;
    height: 56px;
    border-radius: 50%;
    color: #fff;
    font-size: 21px;
    font-weight: 900;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    box-shadow: 0 5px 14px rgba(13,43,107,0.16);
  }}
  .p3-body {{ flex: 1; }}

  /* Poster 4: Balanced 2-Column Heart & Life Split */
  .groups-wrap {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; margin: auto 0; align-items: stretch; }}
  .p4-col {{
    background: rgba(255,255,255,0.56);
    backdrop-filter: blur(5px);
    border: 2px solid color-mix(in srgb, var(--gc) 28%, white);
    border-radius: 26px;
    padding: 22px 18px 20px;
    display: flex;
    flex-direction: column;
  }}
  .group-pill {{
    align-self: flex-start;
    color: #fff;
    font-size: 13px;
    font-weight: 900;
    letter-spacing: 1px;
    padding: 7px 16px;
    border-radius: 999px;
    margin-bottom: 16px;
  }}
  .group-rows {{ display: flex; flex-direction: column; gap: 15px; flex: 1; }}
  .p4-item {{
    background: rgba(255,255,255,0.93);
    border-left: 6px solid var(--c);
    border-radius: 18px;
    padding: 16px 16px;
    min-height: 118px;
    flex: 1;
    box-shadow: 0 7px 18px rgba(13,43,107,0.06);
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .p4-item .icon-bubble {{ width: 48px; height: 48px; border-radius: 14px; }}
  .p4-item .pt-title {{ font-size: 20.5px; }}
  .p4-item .pt-text {{ font-size: 15.6px; line-height: 1.32; }}

  /* Bottom Mascots + Takeaway Strip */
  .bottom-stage {{
    position: relative;
    z-index: 2;
    margin-top: auto;
    padding: 8px 64px 4px;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 16px;
  }}
  .mascot-wrap {{
    position: relative;
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
  }}
  .mascot {{ height: 126px; width: auto; display: block; position: relative; z-index: 2; }}
  .mascot-shadow {{
    width: 96px;
    height: 12px;
    border-radius: 50%;
    background: rgba(13,43,107,0.14);
    margin-top: -6px;
    z-index: 1;
  }}
  .takeaway-wrap {{ flex: 1; margin-bottom: 18px; }}
  .takeaway {{
    background: rgba(255,255,255,0.95);
    border: 3.5px dashed {poster['accent']};
    border-radius: 999px;
    padding: 13px 22px;
    text-align: center;
    font-size: 18px;
    font-weight: 800;
    color: {colors['navy']};
    box-shadow: 0 8px 20px rgba(13,43,107,0.08);
    line-height: 1.25;
  }}
  .footnote {{
    text-align: center;
    font-size: 11.5px;
    color: #475569;
    margin-top: 5px;
    font-weight: 600;
    background: rgba(255,255,255,0.65);
    display: inline-block;
    padding: 2px 12px;
    border-radius: 999px;
  }}
  .fn-center {{ text-align: center; }}

  /* Combined Footer (Brand Motto + Full Navy Contact Bar + Acrylic Stud Safe Inset) */
  .footer-both {{ position: relative; z-index: 3; }}
  .footer-minimal {{
    background: rgba(255,255,255,0.92);
    border-top: 2px solid rgba(13,43,107,0.08);
    text-align: center;
    padding: 7px 24px;
    font-size: 16px;
    font-weight: 800;
    color: {colors['navy']};
    letter-spacing: 0.4px;
  }}
  .footer-minimal .fm-brand {{ color: {colors['orange']}; font-weight: 900; }}
  .footer-minimal .sep {{ color: {colors['orange']}; margin: 0 11px; }}
  .footer-contact {{
    background: {colors['navy']};
    border-top: 5px solid {colors['yellow']};
    color: #fff;
    padding: 15px 68px 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 18px;
  }}
  .fc-phone-wrap {{ display: flex; align-items: center; gap: 13px; }}
  .fc-phone-icon {{
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: {colors['orange']};
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .fc-label {{ font-size: 11px; font-weight: 700; color: #BAE6FD; letter-spacing: 0.9px; }}
  .fc-num {{ font-size: 27px; font-weight: 900; color: {colors['yellow']}; letter-spacing: 0.2px; line-height: 1.1; }}
  .fc-addr {{ font-size: 15px; color: #E0F2FE; line-height: 1.32; }}
  .fc-addr strong {{ color: #fff; font-weight: 800; }}
  .fc-qr {{ display: flex; align-items: center; gap: 11px; }}
  .fc-qr-txt {{ text-align: right; font-size: 13px; font-weight: 700; color: #BAE6FD; line-height: 1.25; }}
  .fc-qr-txt span {{ color: {colors['yellow']}; font-weight: 800; }}
  .fc-qr-box {{ background: #fff; padding: 8px; border-radius: 12px; line-height: 0; box-shadow: 0 4px 12px rgba(0,0,0,0.2); }}
</style>
</head>
<body>
  <div class="canvas">
    {hero_bg}
    <div class="read-veil"></div>
    <div class="content">
      <div class="top-brand">
        <img class="logo" src="{logo_uri}" alt="Hugs and Giggles" />
        <div class="eyebrow">{html.escape(poster['eyebrow'])}</div>
      </div>
      <div class="hero-head">
        <h1>{l1}<br/>{l2}</h1>
        <p class="subtitle">{html.escape(poster['subtitle'])}</p>
      </div>
      {render_points_html(poster)}
    </div>
    <div class="bottom-stage">
      <div class="mascot-wrap">
        <img class="mascot" src="{boy_uri}" alt="Boy mascot" />
        <div class="mascot-shadow"></div>
      </div>
      <div class="takeaway-wrap">
        <div class="takeaway">{html.escape(poster['takeaway'])}</div>
        <div class="fn-center">{footnote_html}</div>
      </div>
      <div class="mascot-wrap">
        <img class="mascot" src="{girl_uri}" alt="Girl mascot" />
        <div class="mascot-shadow"></div>
      </div>
    </div>
    {render_footer_html(brand, footer_mode, qr_svg)}
  </div>
</body>
</html>
"""


def write_review_html(posters: list[dict], size_key: str) -> Path:
    cards = "".join(
        f"""
        <div class="card">
          <div class="card-head">
            <span class="badge">Poster {p['id']} / 4</span>
            <h2>{html.escape(p['headline_line1'])} {html.escape(p['headline_line2'])}</h2>
          </div>
          <a href="previews/{p['slug']}_{size_key}_PREVIEW.png" target="_blank">
            <img src="previews/{p['slug']}_{size_key}_PREVIEW.png" alt="{html.escape(p['slug'])}" />
          </a>
        </div>
        """
        for p in posters
    )
    out = BASE_DIR / "OPEN_PREVIEWS.html"
    out.write_text(
        f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Hugs and Giggles — Waiting Area 4 Posters Preview (3×3 ft Acrylic)</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;800;900&display=swap" rel="stylesheet"/>
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:'Inter',Arial,sans-serif; background:#F1F5F9; color:#0F172A; padding:26px 20px 56px; }}
  .wrap {{ max-width:1360px; margin:0 auto; }}
  .top {{ background:#fff; border-radius:20px; padding:20px 26px; margin-bottom:24px; box-shadow:0 8px 24px rgba(13,43,107,0.06); display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px; }}
  .top h1 {{ font-size:22px; font-weight:900; color:#0D2B6B; }}
  .top p {{ font-size:13.5px; color:#475569; margin-top:3px; }}
  .pill {{ background:#DCFCE7; color:#166534; font-weight:800; font-size:12.5px; padding:7px 14px; border-radius:999px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(520px,1fr)); gap:22px; }}
  @media(max-width:600px){{ .grid {{ grid-template-columns:1fr; }} }}
  .card {{ background:#fff; border-radius:20px; padding:16px; box-shadow:0 10px 26px rgba(13,43,107,0.08); }}
  .card-head {{ display:flex; align-items:center; gap:10px; margin-bottom:12px; }}
  .badge {{ background:#0D2B6B; color:#FACC15; font-size:11.5px; font-weight:800; padding:4px 10px; border-radius:999px; white-space:nowrap; }}
  .card-head h2 {{ font-size:15.5px; font-weight:800; color:#0D2B6B; }}
  .card img {{ width:100%; height:auto; display:block; border-radius:12px; border:1px solid #E2E8F0; }}
  .tip {{ margin-top:22px; text-align:center; font-size:13px; color:#475569; }}
</style>
</head>
<body>
  <div class="wrap">
    <div class="top">
      <div>
        <h1>Waiting Area Posters — 4 Core Themes (Preview Set)</h1>
        <p>3 × 3 ft square • Illustrated Watercolor Editorial • English-only • Brand Motto + Contact Bar + WhatsApp QR • Acrylic Print Ready</p>
      </div>
      <div class="pill">Click any poster to zoom full size</div>
    </div>
    <div class="grid">{cards}</div>
    <p class="tip">Once you approve these previews, I will export the final <strong>Acrylic print pack</strong> (<code>1:10 Vector PDF</code> + <code>high-resolution full-size JPG</code>) for your printer.</p>
  </div>
</body>
</html>
""",
        encoding="utf-8",
    )
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--size", default="3x3ft", choices=["3x3ft", "2x3ft", "A2_portrait", "A3_portrait"])
    parser.add_argument("--footer", default="both", choices=["minimal", "contact_qr", "both"])
    parser.add_argument("--full-dpi", type=int, default=150, help="Export DPI for JPG (150 or 300 for acrylic)")
    parser.add_argument("--previews-only", action="store_true")
    parser.add_argument("--only", nargs="*", type=int, help="Optional poster IDs (1-4)")
    args = parser.parse_args()

    data = json.loads(CONTENT_PATH.read_text(encoding="utf-8"))
    brand = data["brand"]
    preset = data["locked_specs"]["available_presets"][args.size]
    cw, ch = preset["canvas_px"]
    pdf_w, pdf_h = preset["pdf_in_1to10"]
    full_dpi = args.full_dpi
    full_w, full_h = preset["acrylic_300dpi_px"] if (args.size == "3x3ft" and full_dpi == 300) else preset["full_px"]

    logo_uri = b64_uri(WORKSPACE_DIR / brand["logo_path"])
    boy_uri = b64_uri(WORKSPACE_DIR / brand["boy_mascot_path"])
    girl_uri = b64_uri(WORKSPACE_DIR / brand["girl_mascot_path"])

    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    PRINT_DIR.mkdir(parents=True, exist_ok=True)
    browser = find_browser()

    for poster in data["posters"]:
        if args.only and poster["id"] not in args.only:
            continue
        hero_path = BASE_DIR / poster["artwork_filename"]
        hero_uri = b64_uri(hero_path) if hero_path.exists() else None
        if hero_uri is None:
            print(f"[WARN] Missing {hero_path.name} — rendering gradient fallback.")

        slug = poster["slug"]
        tmp_html = BASE_DIR / f"_tmp_{slug}.html"
        html_text = build_poster_html(poster, brand, preset, args.footer, logo_uri, boy_uri, girl_uri, hero_uri)
        tmp_html.write_text(html_text, encoding="utf-8")

        preview_png = PREVIEWS_DIR / f"{slug}_{args.size}_PREVIEW.png"
        run_chrome(browser, [
            "--force-device-scale-factor=1",
            f"--window-size={cw},{ch}",
            "--virtual-time-budget=8000",
            f"--screenshot={preview_png}",
            tmp_html.as_uri(),
        ], preview_png)
        print(f"Saved preview: {preview_png.name}")

        if not args.previews_only:
            pdf_html = build_poster_html(
                poster, brand, preset, args.footer, logo_uri, boy_uri, girl_uri, hero_uri,
                pdf_size_in=(pdf_w, pdf_h),
            )
            tmp_pdf_html = BASE_DIR / f"_tmp_{slug}_pdf.html"
            tmp_pdf_html.write_text(pdf_html, encoding="utf-8")
            pdf_out = PRINT_DIR / f"{slug}_{args.size}_PRINT_1to10.pdf"
            run_chrome(browser, [
                "--no-pdf-header-footer",
                "--virtual-time-budget=8000",
                f"--print-to-pdf={pdf_out}",
                tmp_pdf_html.as_uri(),
            ], pdf_out)
            tmp_pdf_html.unlink(missing_ok=True)

            # Capture crisp high-res PNG (5400x5400 at scale 4.5? Use integer scale=5 -> 6000px then resize cleanly!)
            scale = 5 if full_w >= 5400 else max(2, round(full_w / cw))
            tmp_full_png = BASE_DIR / f"_tmp_{slug}_full.png"
            run_chrome(browser, [
                f"--force-device-scale-factor={scale}",
                f"--window-size={cw},{ch}",
                "--virtual-time-budget=12000",
                f"--screenshot={tmp_full_png}",
                tmp_html.as_uri(),
            ], tmp_full_png, timeout_s=180)
            im = Image.open(tmp_full_png).convert("RGB")
            if im.size != (full_w, full_h):
                im = im.resize((full_w, full_h), Image.Resampling.LANCZOS)
            jpg_out = PRINT_DIR / f"{slug}_{args.size}_{full_dpi}DPI_Acrylic.jpg"
            im.save(jpg_out, "JPEG", quality=93, dpi=(full_dpi, full_dpi))
            tmp_full_png.unlink(missing_ok=True)
            print(f"Saved print pack: {pdf_out.name} | {jpg_out.name} ({im.size})")

        tmp_html.unlink(missing_ok=True)

    review_html = write_review_html(data["posters"], args.size)
    print(f"Updated review page: {review_html.name}")


if __name__ == "__main__":
    main()

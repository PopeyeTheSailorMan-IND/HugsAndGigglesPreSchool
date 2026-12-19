"""
Hugs and Giggles — Waiting Area 4-Theme Poster Builder (Ready for Tomorrow Morning)

Usage (after generating artwork/*.png tomorrow morning):
  # Previews first (recommended):
  python generate_waiting_area_4_themes.py --size 3x3ft --footer minimal --previews-only

  # After founder approval (exports print-ready 1:10 PDF + full-size JPG):
  python generate_waiting_area_4_themes.py --size 3x3ft --footer minimal

Supported sizes:   3x3ft | 2x3ft | A2_portrait | A3_portrait
Supported footers: minimal | contact_qr | both (default: both)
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
    if "groups" in poster:
        blocks = []
        for g in poster["groups"]:
            rows = "".join(
                f"""
                <div class="point-card" style="border-left-color:{it['color']}">
                  <div class="dot" style="background:{it['color']}"></div>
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
                <div class="group-block">
                  <div class="group-pill" style="background:{g['color']}">{html.escape(g['label'])}</div>
                  <div class="group-rows">{rows}</div>
                </div>
                """
            )
        return f'<div class="groups-wrap">{"".join(blocks)}</div>'

    cols = "two-col" if len(poster["points"]) == 6 else "one-col"
    cards = "".join(
        f"""
        <div class="point-card" style="border-left-color:{pt['color']}">
          <div class="dot" style="background:{pt['color']}"></div>
          <div>
            <div class="pt-title">{html.escape(pt['title'])}</div>
            <div class="pt-text">{html.escape(pt['text'])}</div>
          </div>
        </div>
        """
        for pt in poster["points"]
    )
    return f'<div class="points-wrap {cols}">{cards}</div>'


def render_footer_html(brand: dict, footer_mode: str, qr_svg: str) -> str:
    minimal_strip = f"""
        <div class="footer-minimal">
          <span>{html.escape(brand['name'])}</span>
          <span class="sep">•</span>
          <span>{html.escape(brand['tagline'])}</span>
        </div>
        """
    contact_bar = f"""
    <div class="footer-contact">
      <div class="fc-phone">
        <div class="fc-label">CALL OR WHATSAPP</div>
        <div class="fc-num">{html.escape(brand['phone'])}</div>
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
    is_tall = ch > cw
    colors = brand["colors"]
    qr_svg = build_qr_svg(brand["whatsapp_url"], 90, colors["navy"]) if footer_mode in ("contact_qr", "both") else ""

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

    hero_bg = (
        f'<img class="hero-art" src="{hero_uri}" alt="illustration" />'
        if hero_uri
        else ""
    )
    footnote_html = (
        f'<div class="footnote">{html.escape(poster["footnote"])}</div>'
        if poster.get("footnote")
        else ""
    )
    hl = html.escape(poster["headline_highlight_word"])
    l1 = html.escape(poster["headline_line1"])
    l2 = html.escape(poster["headline_line2"]).replace(
        hl, f'<span style="color:{poster["accent"]}">{hl}</span>'
    )

    pad_top = 48 if is_tall else 36
    title_sz = 62 if is_tall else 56
    sub_sz = 23 if is_tall else 21
    mascot_h = 152 if is_tall else 128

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
  html, body {{ {body_css} font-family: 'Inter', Arial, sans-serif; }}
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
    opacity: 0.28;
    pointer-events: none;
    z-index: 0;
  }}
  .content {{
    position: relative;
    z-index: 2;
    padding: {pad_top}px 68px 0;
    display: flex;
    flex-direction: column;
    flex: 1;
  }}
  .top-brand {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: {'26px' if is_tall else '14px'};
  }}
  .logo {{ height: {'66px' if is_tall else '56px'}; width: auto; display: block; }}
  .eyebrow {{
    background: {poster['accent']};
    color: #fff;
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 1.4px;
    padding: 8px 18px;
    border-radius: 999px;
  }}
  h1 {{
    font-size: {title_sz}px;
    font-weight: 900;
    line-height: 1.07;
    color: {colors['navy']};
    letter-spacing: -1px;
    margin-bottom: 12px;
  }}
  .subtitle {{
    font-size: {sub_sz}px;
    font-weight: 500;
    line-height: 1.38;
    color: #334155;
    max-width: 960px;
    margin-bottom: {'28px' if is_tall else '18px'};
  }}
  .points-wrap {{ display: flex; flex-direction: column; gap: {'16px' if is_tall else '12px'}; }}
  .points-wrap.two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: {'18px' if is_tall else '14px'}; }}
  .groups-wrap {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; }}
  .group-pill {{
    display: inline-block;
    color: #fff;
    font-size: 13px;
    font-weight: 900;
    letter-spacing: 1px;
    padding: 6px 14px;
    border-radius: 999px;
    margin-bottom: 10px;
  }}
  .group-rows {{ display: flex; flex-direction: column; gap: 12px; }}
  .point-card {{
    background: rgba(255,255,255,0.90);
    backdrop-filter: blur(4px);
    border-radius: 20px;
    padding: {'18px 22px' if is_tall else '14px 20px'};
    border-left: 7px solid {poster['accent']};
    box-shadow: 0 8px 22px rgba(13,43,107,0.07);
    display: flex;
    align-items: center;
    gap: 16px;
  }}
  .dot {{ width: 16px; height: 16px; border-radius: 50%; flex-shrink: 0; }}
  .pt-title {{ font-size: {'24px' if is_tall else '22px'}; font-weight: 800; color: {colors['navy']}; line-height: 1.2; }}
  .pt-text {{ font-size: {'18px' if is_tall else '16.5px'}; font-weight: 500; color: #334155; line-height: 1.32; margin-top: 2px; }}
  .bottom-stage {{
    position: relative;
    z-index: 2;
    margin-top: auto;
    padding: {'20px 44px 16px' if is_tall else '12px 44px 10px'};
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 18px;
  }}
  .mascot {{ height: {mascot_h}px; width: auto; display: block; flex-shrink: 0; }}
  .takeaway-wrap {{ flex: 1; margin-bottom: {'26px' if is_tall else '18px'}; }}
  .takeaway {{
    background: rgba(255,255,255,0.96);
    border: 4px dashed {poster['accent']};
    border-radius: 999px;
    padding: 15px 26px;
    text-align: center;
    font-size: {'22px' if is_tall else '19px'};
    font-weight: 800;
    color: {colors['navy']};
    box-shadow: 0 8px 20px rgba(13,43,107,0.08);
  }}
  .footnote {{ text-align: center; font-size: 12px; color: #64748B; margin-top: 6px; font-weight: 500; }}
  .footer-minimal {{
    position: relative;
    z-index: 2;
    text-align: center;
    padding: 12px 24px 16px;
    font-size: 18px;
    font-weight: 800;
    color: {colors['navy']};
    letter-spacing: 0.4px;
    opacity: 0.95;
  }}
  .footer-both .footer-minimal {{
    background: rgba(255,255,255,0.88);
    border-top: 2px solid rgba(13,43,107,0.10);
    padding: 9px 24px;
    font-size: 17px;
  }}
  .footer-minimal .sep {{ color: {colors['orange']}; margin: 0 12px; }}
  .footer-contact {{
    position: relative;
    z-index: 2;
    background: {colors['navy']};
    border-top: 5px solid {colors['yellow']};
    color: #fff;
    padding: 16px 68px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
  }}
  .fc-label {{ font-size: 12px; font-weight: 700; color: #BAE6FD; letter-spacing: 0.8px; }}
  .fc-num {{ font-size: 30px; font-weight: 900; color: {colors['yellow']}; }}
  .fc-addr {{ font-size: 16px; color: #E0F2FE; line-height: 1.35; }}
  .fc-addr strong {{ color: #fff; font-weight: 800; }}
  .fc-qr {{ display: flex; align-items: center; gap: 12px; }}
  .fc-qr-txt {{ text-align: right; font-size: 14px; font-weight: 700; color: #BAE6FD; line-height: 1.25; }}
  .fc-qr-txt span {{ color: {colors['yellow']}; font-weight: 800; }}
  .fc-qr-box {{ background: #fff; padding: 7px; border-radius: 12px; line-height: 0; }}
</style>
</head>
<body>
  <div class="canvas">
    {hero_bg}
    <div class="content">
      <div class="top-brand">
        <img class="logo" src="{logo_uri}" alt="Hugs and Giggles" />
        <div class="eyebrow">{html.escape(poster['eyebrow'])}</div>
      </div>
      <h1>{l1}<br/>{l2}</h1>
      <p class="subtitle">{html.escape(poster['subtitle'])}</p>
      {render_points_html(poster)}
    </div>
    <div class="bottom-stage">
      <img class="mascot" src="{boy_uri}" alt="Boy mascot" />
      <div class="takeaway-wrap">
        <div class="takeaway">{html.escape(poster['takeaway'])}</div>
        {footnote_html}
      </div>
      <img class="mascot" src="{girl_uri}" alt="Girl mascot" />
    </div>
    {render_footer_html(brand, footer_mode, qr_svg)}
  </div>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--size", default="3x3ft", choices=["3x3ft", "2x3ft", "A2_portrait", "A3_portrait"])
    parser.add_argument("--footer", default="both", choices=["minimal", "contact_qr", "both"])
    parser.add_argument("--full-dpi", type=int, default=None, help="Override export DPI (e.g., 150 or 300 for acrylic)")
    parser.add_argument("--previews-only", action="store_true")
    parser.add_argument("--only", nargs="*", type=int, help="Optional poster IDs (1-4)")
    args = parser.parse_args()

    data = json.loads(CONTENT_PATH.read_text(encoding="utf-8"))
    brand = data["brand"]
    specs = data["locked_specs"]
    preset = specs["available_presets"][args.size]
    cw, ch = preset["canvas_px"]
    pdf_w, pdf_h = preset["pdf_in_1to10"]
    full_dpi = args.full_dpi or preset["full_dpi"]
    if args.size == "3x3ft" and full_dpi == 300:
        full_w, full_h = preset["acrylic_300dpi_px"]
    else:
        full_w, full_h = preset["full_px"]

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
            print(f"[NOTE] Missing {hero_path.name} — rendering with clean gradient fallback.")

        slug = poster["slug"]
        tmp_html = BASE_DIR / f"_tmp_{slug}.html"
        html_text = build_poster_html(poster, brand, preset, args.footer, logo_uri, boy_uri, girl_uri, hero_uri)
        tmp_html.write_text(html_text, encoding="utf-8")

        preview_png = PREVIEWS_DIR / f"{slug}_{args.size}_PREVIEW.png"
        run_chrome(browser, [
            "--force-device-scale-factor=1",
            f"--window-size={cw},{ch}",
            "--virtual-time-budget=6000",
            f"--screenshot={preview_png}",
            tmp_html.as_uri(),
        ], preview_png)
        print(f"Saved preview: {preview_png.name}")

        if not args.previews_only:
            # 1:10 (or exact A2/A3) Vector PDF
            pdf_html = build_poster_html(
                poster, brand, preset, args.footer, logo_uri, boy_uri, girl_uri, hero_uri,
                pdf_size_in=(pdf_w, pdf_h),
            )
            tmp_pdf_html = BASE_DIR / f"_tmp_{slug}_pdf.html"
            tmp_pdf_html.write_text(pdf_html, encoding="utf-8")
            pdf_out = PRINT_DIR / f"{slug}_{args.size}_PRINT.pdf"
            run_chrome(browser, [
                "--no-pdf-header-footer",
                "--virtual-time-budget=6000",
                f"--print-to-pdf={pdf_out}",
                tmp_pdf_html.as_uri(),
            ], pdf_out)
            tmp_pdf_html.unlink(missing_ok=True)

            # High-res JPG (cap Chrome capture scale to avoid memory spikes; resize cleanly for 300 DPI if requested)
            scale = min(5, max(1, round(full_w / cw)))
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
            jpg_out = PRINT_DIR / f"{slug}_{args.size}_{full_dpi}DPI.jpg"
            im.save(jpg_out, "JPEG", quality=92, dpi=(full_dpi, full_dpi))
            tmp_full_png.unlink(missing_ok=True)
            print(f"Saved print pack: {pdf_out.name} | {jpg_out.name} ({im.size})")

        tmp_html.unlink(missing_ok=True)


if __name__ == "__main__":
    main()

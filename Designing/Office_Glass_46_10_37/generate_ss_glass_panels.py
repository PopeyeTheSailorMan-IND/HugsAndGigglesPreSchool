"""
Hugs and Giggles — Office Glass Wall Panels (Exact SS1, SS2, SS3 Designs)
Sizes (Left -> Right, Edge-to-Edge Touching):
  - Glass 1 (SS1): 46 x 43 in
  - Glass 2 (SS2): 10 x 43 in
  - Glass 3 (SS3): 37 x 43 in  (Imagination gives Wings. panel)

Outputs (previews mode @ 40 px/in):
  - previews/Glass_1_SS1_46x43in_PREVIEW.jpg   (1840 x 1720 px)
  - previews/Glass_2_SS2_10x43in_PREVIEW.jpg   (400 x 1720 px)
  - previews/Glass_3_SS3_37x43in_PREVIEW.jpg   (1480 x 1720 px)
  - previews/COMBINED_WALL_93x43in_PREVIEW.jpg (3720 x 1720 px)
  - previews/PRESENTATION_BOARD_46_10_37.jpg   (with crisp dimension ruler bars outside the art)
  - previews/OPEN_PREVIEWS.html

Supports --print-dpi 150 (or 300) to export exact full-size JPGs + 1:10 Vector PDFs into print/.
"""

import argparse
import base64
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR.parent.parent
ART_DIR = BASE_DIR / "artwork"
PREVIEWS_DIR = BASE_DIR / "previews"
PRINT_DIR = BASE_DIR / "print"
LOGO_PATH = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"

BG_RGB = (252, 247, 231)
BG_HEX = "#FCF7E7"

# Base logical pixel scale: 40 px = 1 inch
BASE_PPI = 40
G1_W, G1_H = 46 * BASE_PPI, 43 * BASE_PPI   # 1840 x 1720
G2_W, G2_H = 10 * BASE_PPI, 43 * BASE_PPI   # 400 x 1720
G3_W, G3_H = 37 * BASE_PPI, 43 * BASE_PPI   # 1480 x 1720
TOT_W = G1_W + G2_W + G3_W                  # 3720 x 1720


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
    raise FileNotFoundError("Chrome or Edge not found.")


def prepare_seamless_png(src_name: str, out_name: str, trim_pad_pct: float = 0.02, preserve_bottom: bool = False, bg_cutoff: float = 12.0) -> Path:
    src = ART_DIR / src_name
    out = ART_DIR / out_name
    im = Image.open(src).convert("RGB")
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape

    # Sample top corners (always cream paper) + bottom if not edge-to-edge ground
    patches = [arr[:24, :24], arr[:24, w-24:]]
    if not preserve_bottom:
        patches += [arr[h-24:, :24], arr[h-24:, w-24:]]
    src_bg = np.median(np.concatenate([p.reshape(-1, 3) for p in patches], axis=0), axis=0)
    target_bg = np.array(BG_RGB, dtype=np.float32)
    scale = target_bg / np.maximum(src_bg, 1.0)
    arr_corr = np.clip(arr * scale, 0, 255)

    diff = np.linalg.norm(arr_corr - target_bg, axis=2)
    ys, xs = np.where(diff > max(bg_cutoff, 11.0))
    if len(ys) > 0:
        px = int((xs.max() - xs.min()) * trim_pad_pct)
        py = int((ys.max() - ys.min()) * trim_pad_pct)
        x0 = 0 if preserve_bottom else max(0, int(xs.min()) - px)
        x1 = w if preserve_bottom else min(w, int(xs.max()) + px)
        y0 = max(0, int(ys.min()) - py)
        y1 = h if preserve_bottom else min(h, int(ys.max()) + py)
    else:
        x0, y0, x1, y1 = 0, 0, w, h

    crop_rgb = arr_corr[y0:y1, x0:x1].astype(np.uint8)
    ch, cw, _ = crop_rgb.shape

    crop_diff = np.linalg.norm(crop_rgb.astype(np.float32) - target_bg, axis=2)
    alpha_paint = np.clip((crop_diff - bg_cutoff * 0.55) / (bg_cutoff * 1.65), 0.0, 1.0)
    alpha_img = Image.fromarray((alpha_paint * 255).astype(np.uint8), mode="L")
    alpha_solid = alpha_img.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(radius=3))
    alpha_final = np.maximum(np.array(alpha_img, dtype=np.float32), np.array(alpha_solid, dtype=np.float32) * 0.90)

    # Edge feather (skip bottom & sides when preserve_bottom=True so ground bleeds cleanly)
    fx = max(8, int(cw * 0.035))
    fy = max(8, int(ch * 0.04))
    ex = np.ones(cw, dtype=np.float32)
    ey = np.ones(ch, dtype=np.float32)
    if not preserve_bottom:
        ex[:fx] = np.linspace(0, 1, fx)
        ex[-fx:] = np.linspace(1, 0, fx)
        ey[-fy:] = np.linspace(1, 0, fy)
    ey[:fy] = np.linspace(0, 1, fy)

    alpha_u8 = np.clip(alpha_final * np.outer(ey, ex), 0, 255).astype(np.uint8)
    rgba = np.dstack([crop_rgb, alpha_u8])
    Image.fromarray(rgba, mode="RGBA").save(out)
    return out


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def render_html_to_jpg(browser: str, html_str: str, out_jpg: Path, width: int, height: int, dsf: float = 1.0, quality: int = 94, dpi: int | None = None) -> None:
    tmp_dir = Path(tempfile.mkdtemp(prefix="hg_ss_"))
    try:
        html_file = tmp_dir / "page.html"
        out_png = tmp_dir / "page.png"
        html_file.write_text(html_str, encoding="utf-8")
        profile = tempfile.mkdtemp(prefix="hg_chrome_")
        try:
            subprocess.run(
                [
                    browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                    f"--user-data-dir={profile}",
                    "--virtual-time-budget=15000",
                    f"--window-size={width},{height}",
                    f"--force-device-scale-factor={dsf}",
                    f"--screenshot={out_png}",
                    html_file.as_uri(),
                ],
                check=True, timeout=300,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        finally:
            shutil.rmtree(profile, ignore_errors=True)

        im = Image.open(out_png).convert("RGB")
        tw, th = int(round(width * dsf)), int(round(height * dsf))
        if im.size != (tw, th):
            raise RuntimeError(f"Expected {tw}x{th}, got {im.size}")
        save_kw = {"quality": quality, "optimize": True, "subsampling": 0}
        if dpi:
            save_kw["dpi"] = (dpi, dpi)
        im.save(out_jpg, **save_kw)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def render_html_to_pdf(browser: str, html_str: str, out_pdf: Path) -> None:
    tmp_dir = Path(tempfile.mkdtemp(prefix="hg_pdf_"))
    try:
        html_file = tmp_dir / "page.html"
        html_file.write_text(html_str, encoding="utf-8")
        profile = tempfile.mkdtemp(prefix="hg_chrome_")
        try:
            subprocess.run(
                [
                    browser, "--headless=new", "--disable-gpu",
                    "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                    f"--user-data-dir={profile}",
                    "--virtual-time-budget=12000",
                    "--print-to-pdf-no-header",
                    f"--print-to-pdf={out_pdf}",
                    html_file.as_uri(),
                ],
                check=True, timeout=180,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        finally:
            shutil.rmtree(profile, ignore_errors=True)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def fonts_import() -> str:
    return (
        "@import url('https://fonts.googleapis.com/css2?"
        "family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500;1,600;1,700"
        "&family=Great+Vibes"
        "&family=Inter:wght@500;600;700"
        "&family=Noto+Serif+Devanagari:wght@500;600;700"
        "&display=swap');"
    )


def lotus_divider_svg(width: int = 440) -> str:
    half = width / 2
    cx = half
    return f"""
    <svg width="{width}" height="32" viewBox="0 0 {width} 32" style="display:block;margin:0 auto;">
      <line x1="0" y1="16" x2="{cx - 34:.1f}" y2="16" stroke="#C89B42" stroke-width="1.6" stroke-opacity="0.72"/>
      <line x1="{cx + 34:.1f}" y1="16" x2="{width}" y2="16" stroke="#C89B42" stroke-width="1.6" stroke-opacity="0.72"/>
      <g transform="translate({cx:.1f}, 16)" fill="none" stroke="#C4912F" stroke-width="1.9" stroke-linejoin="round">
        <path d="M0 -11 C5 -6, 5 -2, 0 0 C-5 -2, -5 -6, 0 -11 Z"/>
        <path d="M0 11 C5 6, 5 2, 0 0 C-5 2, -5 6, 0 11 Z"/>
        <path d="M-12 0 C-7 -5, -2 -5, 0 0 C-2 5, -7 5, -12 0 Z"/>
        <path d="M12 0 C7 -5, 2 -5, 0 0 C2 5, 7 5, 12 0 Z"/>
        <circle cx="0" cy="0" r="2.2" fill="#C4912F"/>
      </g>
    </svg>"""


def indian_arch_svg(w: int, h: int, inset: int, arch_h: int, peak_shoulder: float = 0.22) -> str:
    """Crisp scalloped Mughal/Indian ogee lotus arch double-border SVG matching SS1 & SS2."""
    def path_d(pad: float) -> str:
        L = pad
        R = w - pad
        T = pad
        B = h - pad
        span = R - L
        cx = w / 2
        sy = T + arch_h
        # Graceful symmetric ogee cusp: peak -> concave sweep -> rounded shoulder -> gentle drop
        x_mid_l = cx - span * 0.16
        x_cusp_l = cx - span * 0.30
        x_sh_l = L + span * 0.055
        y_mid = T + arch_h * 0.34
        y_cusp = T + arch_h * 0.44
        y_sh = T + arch_h * 0.66
        x_mid_r = w - x_mid_l
        x_cusp_r = w - x_cusp_l
        x_sh_r = w - x_sh_l
        return (
            f"M {cx:.1f} {T:.1f} "
            f"C {cx - span*0.06:.1f} {T + arch_h*0.18:.1f}, {x_mid_l + span*0.04:.1f} {y_mid:.1f}, {x_cusp_l:.1f} {y_cusp:.1f} "
            f"C {x_cusp_l - span*0.08:.1f} {T + arch_h*0.49:.1f}, {x_sh_l:.1f} {T + arch_h*0.56:.1f}, {x_sh_l:.1f} {y_sh:.1f} "
            f"Q {L:.1f} {T + arch_h*0.76:.1f}, {L:.1f} {sy:.1f} "
            f"L {L:.1f} {B:.1f} "
            f"L {R:.1f} {B:.1f} "
            f"L {R:.1f} {sy:.1f} "
            f"Q {R:.1f} {T + arch_h*0.76:.1f}, {x_sh_r:.1f} {y_sh:.1f} "
            f"C {x_sh_r:.1f} {T + arch_h*0.56:.1f}, {x_cusp_r + span*0.08:.1f} {T + arch_h*0.49:.1f}, {x_cusp_r:.1f} {y_cusp:.1f} "
            f"C {x_mid_r - span*0.04:.1f} {y_mid:.1f}, {cx + span*0.06:.1f} {T + arch_h*0.18:.1f}, {cx:.1f} {T:.1f} Z"
        )

    return f"""
    <svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="position:absolute;inset:0;z-index:25;pointer-events:none;">
      <path d="{path_d(inset)}" fill="none" stroke="#C89B42" stroke-width="3.6" stroke-linejoin="round"/>
      <path d="{path_d(inset + 11)}" fill="none" stroke="#D5AE5D" stroke-width="1.6" stroke-linejoin="round" stroke-opacity="0.88"/>
    </svg>"""


def corner_leaf_sprig(flip: bool = False, scale: float = 1.0) -> str:
    sx = -scale if flip else scale
    return f"""
    <svg width="110" height="120" viewBox="0 0 110 120" style="transform:scale({sx},{scale});overflow:visible;">
      <g fill="none" stroke="#7A9454" stroke-width="2.1" stroke-linecap="round">
        <path d="M12 108 C22 72, 46 38, 86 14"/>
        <path d="M26 78 C6 68, 4 50, 18 46 C26 56, 28 66, 26 78 Z" fill="rgba(167,196,122,0.45)"/>
        <path d="M40 58 C56 58, 66 48, 62 36 C48 40, 40 48, 40 58 Z" fill="rgba(186,208,142,0.45)"/>
        <path d="M56 38 C42 24, 48 10, 62 12 C62 24, 60 32, 56 38 Z" fill="rgba(167,196,122,0.42)"/>
        <path d="M72 24 C86 30, 96 24, 96 12 C84 12, 76 16, 72 24 Z" fill="rgba(196,214,152,0.45)"/>
      </g>
    </svg>"""


def arch_vine_svg(w: int, h: int, inset: int, arch_h: int) -> str:
    """Delicate olive-green leaf garland hugging directly onto the inside of SS2's ogee arch."""
    cx = w / 2
    def leaf(x: float, y: float, angle: float, s: float = 1.0) -> str:
        return (
            f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle:.1f}) scale({s:.2f})">'
            f'<path d="M0 0 C-7 -10, -6 -22, 0 -28 C6 -22, 7 -10, 0 0 Z" '
            f'fill="rgba(154,188,108,0.62)" stroke="#6A8446" stroke-width="1.3"/></g>'
        )

    # Points hugging the curved vine
    pts_left = [
        (cx - 26, inset + 60, -112, 0.85),
        (cx - 22, inset + 64, -155, 0.78),
        (cx - 58, inset + 92, -108, 0.90),
        (cx - 56, inset + 96, -158, 0.82),
        (cx - 94, inset + 120, -102, 0.92),
        (cx - 94, inset + 124, -154, 0.82),
        (cx - 128, inset + 150, -96, 0.88),
        (cx - 128, inset + 154, -148, 0.78),
        (inset + 42, inset + 186, -86, 0.82),
    ]
    leaves = []
    for x, y, ang, sc in pts_left:
        leaves.append(leaf(x, y, ang, sc))
        leaves.append(leaf(w - x, y, -ang, sc))
    return f"""
    <svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="position:absolute;inset:0;z-index:12;pointer-events:none;">
      <path d="M {cx:.1f} {inset+28} C {cx-32:.1f} {inset+78}, {cx-90:.1f} {inset+112}, {inset+40:.1f} {inset+192}"
            fill="none" stroke="#6A8446" stroke-width="1.9" stroke-linecap="round"/>
      <path d="M {cx:.1f} {inset+28} C {cx+32:.1f} {inset+78}, {cx+90:.1f} {inset+112}, {w-inset-40:.1f} {inset+192}"
            fill="none" stroke="#6A8446" stroke-width="1.9" stroke-linecap="round"/>
      {''.join(leaves)}
    </svg>"""


def paper_grain_svg() -> str:
    return """
    <svg style="position:absolute;inset:0;width:100%;height:100%;opacity:0.032;pointer-events:none;z-index:30;" xmlns="http://www.w3.org/2000/svg">
      <filter id="pg"><feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="3" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
      <rect width="100%" height="100%" filter="url(#pg)"/>
    </svg>"""


def page_wrapper(w: int, h: int, inner_html: str, pdf_size_in: tuple[float, float] | None = None) -> str:
    if pdf_size_in is not None:
        pw, ph = pdf_size_in
        page_css = f"@page {{ size: {pw}in {ph}in; margin: 0; }}"
        body_css = f"width: {pw}in; height: {ph}in; overflow: hidden;"
        scale = (pw * 96.0) / w
        transform_css = f"transform: scale({scale:.6f}); transform-origin: top left;"
    else:
        page_css = ""
        body_css = f"width: {w}px; height: {h}px; overflow: hidden;"
        transform_css = ""

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  {fonts_import()}
  {page_css}
  * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  html, body {{
    {body_css}
    background: {BG_HEX};
    color: #3E301F;
    -webkit-font-smoothing: antialiased;
  }}
  .stage {{
    position: relative;
    width: {w}px;
    height: {h}px;
    background: {BG_HEX};
    overflow: hidden;
    {transform_css}
  }}
  .wash {{ position: absolute; border-radius: 50%; pointer-events: none; }}
</style></head>
<body><div class="stage">{inner_html}{paper_grain_svg()}</div></body></html>"""


# ---------------- PANEL 1: SS1 (46 x 43 in) ----------------
def build_glass1_inner(logo_uri: str, rainbow_uri: str, lotus_uri: str) -> str:
    return f"""
    <!-- Soft warm watercolor glow matching SS1 -->
    <div class="wash" style="top:-120px;left:160px;width:1500px;height:900px;background:radial-gradient(circle,rgba(250,218,140,0.14) 0%,rgba(252,247,231,0) 70%);"></div>
    <div class="wash" style="top:380px;right:-160px;width:900px;height:750px;background:radial-gradient(circle,rgba(249,179,122,0.10) 0%,rgba(252,247,231,0) 70%);"></div>

    <!-- Bottom lotus & sage hills full width -->
    <img src="{lotus_uri}" style="position:absolute;left:32px;bottom:26px;width:{G1_W - 64}px;height:auto;z-index:4;pointer-events:none;">

    <!-- Delicate upper corner olive-green leaf sprigs inside arch -->
    <div style="position:absolute;top:245px;left:86px;z-index:8;">{corner_leaf_sprig(flip=False, scale=1.35)}</div>
    <div style="position:absolute;top:245px;right:86px;z-index:8;">{corner_leaf_sprig(flip=True, scale=1.35)}</div>

    <!-- Centered SS1 Stack -->
    <div style="position:absolute;top:102px;left:0;width:{G1_W}px;display:flex;flex-direction:column;align-items:center;z-index:10;text-align:center;">
      <img src="{logo_uri}" alt="Hugs and Giggles" style="height:122px;width:auto;display:block;">
      <div style="margin-top:16px;">{lotus_divider_svg(480)}</div>
      <div style="margin-top:14px;font-family:'Cormorant Garamond',Georgia,serif;font-size:33px;font-weight:700;letter-spacing:0.24em;color:#4B3A26;text-transform:uppercase;">
        DREAM &bull; LEARN &bull; EXPLORE &bull; GROW
      </div>

      <!-- Pastel Rainbow Watercolor Hero -->
      <img src="{rainbow_uri}" style="width:940px;height:auto;margin-top:18px;display:block;pointer-events:none;">

      <!-- Quote Block -->
      <div style="margin-top:14px;font-family:'Cormorant Garamond',Georgia,serif;font-size:44px;font-weight:700;letter-spacing:0.22em;color:#4A3824;text-transform:uppercase;">
        A PLACE WHERE
      </div>
      <div style="font-family:'Great Vibes',cursive;font-size:158px;line-height:0.96;color:#63431B;margin-top:12px;">
        Little Dreams
      </div>
      <div style="font-family:'Cormorant Garamond',Georgia,serif;font-size:39px;font-weight:700;letter-spacing:0.24em;color:#4A3824;text-transform:uppercase;margin-top:6px;">
        TAKE A
      </div>
      <div style="position:relative;font-family:'Great Vibes',cursive;font-size:158px;line-height:0.96;color:#63431B;margin-top:4px;padding-bottom:10px;">
        Bright Flight
        <svg width="560" height="30" viewBox="0 0 560 30" style="display:block;margin:-8px auto 0;">
          <path d="M 18 15 Q 280 2, 542 17" fill="none" stroke="#D29D3C" stroke-width="5" stroke-linecap="round" stroke-opacity="0.78"/>
        </svg>
      </div>

      <!-- Golden Divider -->
      <div style="margin-top:12px;">{lotus_divider_svg(560)}</div>

      <!-- Sanskrit (properly spelled!) + Transliteration -->
      <div style="margin-top:14px;font-family:'Noto Serif Devanagari',serif;font-size:66px;font-weight:600;color:#40301E;letter-spacing:0.02em;line-height:1.25;">
        &#2360;&#2381;&#2357;&#2346;&#2381;&#2344;&#2366;&#2344;&#2381; &#2360;&#2366;&#2325;&#2366;&#2352;&#2351;&#2366;&#2350;&#2307; &#2404;
      </div>
      <div style="margin-top:4px;font-family:'Cormorant Garamond',Georgia,serif;font-style:italic;font-size:40px;font-weight:600;color:#4E3C28;letter-spacing:0.03em;">
        Svapn&#257;n S&#257;k&#257;ray&#257;ma&#7717;
      </div>
    </div>

    {indian_arch_svg(G1_W, G1_H, inset=30, arch_h=245, peak_shoulder=0.22)}
    """


# ---------------- PANEL 2: SS2 (10 x 43 in) ----------------
def build_glass2_inner(logo_uri: str, om_uri: str, tree_uri: str, flowers_uri: str) -> str:
    return f"""
    <div class="wash" style="top:120px;left:-60px;width:520px;height:520px;background:radial-gradient(circle,rgba(250,210,110,0.16) 0%,rgba(252,247,231,0) 70%);"></div>

    <!-- Bottom wildflower cluster inside arch base -->
    <img src="{flowers_uri}" style="position:absolute;left:22px;bottom:22px;width:{G2_W - 44}px;height:auto;z-index:5;pointer-events:none;">

    <!-- Vine garland hugging arch top -->
    {arch_vine_svg(G2_W, G2_H, inset=18, arch_h=170)}

    <!-- Top Om + Hanging Brass Temple Bells -->
    <img src="{om_uri}" style="position:absolute;top:160px;left:22px;width:{G2_W - 44}px;height:auto;z-index:10;pointer-events:none;">

    <!-- Pastel Colored-Pencil Book Tree -->
    <img src="{tree_uri}" style="position:absolute;top:418px;left:18px;width:{G2_W - 36}px;height:auto;z-index:10;pointer-events:none;">

    <!-- Centered Typography Stack -->
    <div style="position:absolute;top:818px;left:26px;right:26px;text-align:center;z-index:12;display:flex;flex-direction:column;align-items:center;">
      <!-- Eyebrow -->
      <div style="display:flex;align-items:center;gap:10px;width:100%;justify-content:center;">
        <span style="flex:1;height:1.5px;background:#C89B42;opacity:0.75;"></span>
        <span style="font-family:'Cormorant Garamond',Georgia,serif;font-size:16.5px;font-weight:700;letter-spacing:0.10em;color:#3E301F;white-space:nowrap;">THE POWER OF LEARNING</span>
        <span style="flex:1;height:1.5px;background:#C89B42;opacity:0.75;"></span>
      </div>

      <!-- Sanskrit Line -->
      <div style="margin-top:26px;font-family:'Noto Serif Devanagari',serif;font-size:33px;font-weight:700;color:#3C2E1E;line-height:1.35;">
        &#2357;&#2367;&#2342;&#2381;&#2351;&#2366; &#2360;&#2371;&#2332;&#2344;&#2306;<br>&#2357;&#2352;&#2381;&#2343;&#2344;&#2306; &#2330; &#2404;
      </div>
      <div style="margin-top:8px;font-family:'Cormorant Garamond',Georgia,serif;font-style:italic;font-size:24px;font-weight:600;color:#4B3B28;">
        Vidy&#257; S&#7771;jana&#7747; Vardhana&#7747; Ca
      </div>

      <div style="margin-top:26px;">{lotus_divider_svg(300)}</div>

      <!-- Quote (exact SS2 accent colors: olive green & warm amber) -->
      <div style="margin-top:28px;font-family:'Cormorant Garamond',Georgia,serif;font-size:34px;line-height:1.34;font-weight:600;color:#3C2E1E;">
        <div style="font-style:italic;color:#557238;font-size:40px;font-weight:700;">Learning</div>
        <div>fuels <span style="font-style:italic;color:#B86F1F;font-weight:700;">Creativity,</span></div>
        <div>nurtures <span style="font-style:italic;color:#557238;font-weight:700;">Growth,</span></div>
        <div style="font-size:30px;margin-top:4px;">and brings out</div>
        <div style="font-size:30px;">the best in every</div>
        <div style="font-style:italic;color:#B86F1F;font-size:42px;font-weight:700;margin-top:2px;">Child.</div>
      </div>

      <!-- Small leaf sprig -->
      <svg width="80" height="24" viewBox="0 0 80 24" style="margin-top:34px;">
        <path d="M12 16 Q40 12, 68 8" fill="none" stroke="#6D8749" stroke-width="1.8" stroke-linecap="round"/>
        <ellipse cx="28" cy="11" rx="8" ry="4" transform="rotate(-24 28 11)" fill="rgba(148,184,104,0.65)" stroke="#6D8749" stroke-width="1.2"/>
        <ellipse cx="44" cy="16" rx="8" ry="4" transform="rotate(18 44 16)" fill="rgba(148,184,104,0.65)" stroke="#6D8749" stroke-width="1.2"/>
        <ellipse cx="56" cy="7" rx="7" ry="3.5" transform="rotate(-30 56 7)" fill="rgba(148,184,104,0.65)" stroke="#6D8749" stroke-width="1.2"/>
      </svg>

      <!-- H&G Logo bottom -->
      <img src="{logo_uri}" alt="Hugs and Giggles" style="width:236px;height:auto;margin-top:26px;display:block;">
    </div>

    {indian_arch_svg(G2_W, G2_H, inset=18, arch_h=170, peak_shoulder=0.25)}
    """


# ---------------- PANEL 3: SS3 (37 x 43 in — Imagination gives Wings.) ----------------
def build_glass3_inner(logo_uri: str, tree_uri: str, flowers_uri: str) -> str:
    return f"""
    <div class="wash" style="top:-100px;left:80px;width:1320px;height:820px;background:radial-gradient(circle,rgba(250,218,140,0.13) 0%,rgba(252,247,231,0) 70%);"></div>
    <div class="wash" style="bottom:80px;right:-100px;width:780px;height:780px;background:radial-gradient(circle,rgba(249,115,22,0.08) 0%,rgba(252,247,231,0) 70%);"></div>

    <!-- Delicate upper corner olive-green leaf sprigs matching Glass 1 -->
    <div style="position:absolute;top:245px;left:86px;z-index:8;">{corner_leaf_sprig(flip=False, scale=1.35)}</div>
    <div style="position:absolute;top:245px;right:86px;z-index:8;">{corner_leaf_sprig(flip=True, scale=1.35)}</div>

    <!-- Centered Header Stack matching Glass 1 EXACTLY (Logo + Lotus Divider + Motto) -->
    <div style="position:absolute;top:102px;left:0;width:{G3_W}px;display:flex;flex-direction:column;align-items:center;z-index:12;text-align:center;">
      <img src="{logo_uri}" alt="Hugs and Giggles" style="height:122px;width:auto;display:block;">
      <div style="margin-top:16px;">{lotus_divider_svg(480)}</div>
      <div style="margin-top:14px;font-family:'Cormorant Garamond',Georgia,serif;font-size:33px;font-weight:700;letter-spacing:0.24em;color:#4B3A26;text-transform:uppercase;">
        DREAM &bull; LEARN &bull; EXPLORE &bull; GROW
      </div>
    </div>

    <!-- Delicate wildflower strip tucked cleanly inside the golden arch base -->
    <img src="{flowers_uri}" style="position:absolute;left:34px;bottom:32px;width:{G3_W - 68}px;height:auto;opacity:0.78;z-index:5;pointer-events:none;">

    <!-- Vibrant Colored-Pencil Tree positioned prominently on LEFT (matching SS3!) -->
    <img src="{tree_uri}" style="position:absolute;left:38px;bottom:164px;width:935px;height:auto;z-index:8;pointer-events:none;mix-blend-mode:multiply;">

    <!-- Right-side Sanskrit + Imagination gives Wings. Block -->
    <div style="position:absolute;right:74px;top:495px;width:440px;text-align:center;z-index:12;display:flex;flex-direction:column;align-items:center;">
      <div style="font-family:'Noto Serif Devanagari',serif;font-size:66px;font-weight:700;color:#2E251B;line-height:1.28;">
        &#2325;&#2354;&#2381;&#2346;&#2344;&#2366;<br>&#2358;&#2325;&#2381;&#2340;&#2367;&#2342;&#2366;&#2351;&#2367;&#2344;&#2368; &#2404;
      </div>
      <div style="margin-top:20px;font-family:'Cormorant Garamond',Georgia,serif;font-style:italic;font-size:46px;font-weight:600;color:#443728;line-height:1.22;">
        Kalpan&#257;<br>&#346;aktid&#257;yin&#299;
      </div>

      <div style="margin:36px 0;">{lotus_divider_svg(320)}</div>

      <div style="font-family:'Cormorant Garamond',Georgia,serif;font-size:74px;font-weight:700;color:#2E251B;line-height:1.12;letter-spacing:-0.01em;">
        Imagination
      </div>
      <div style="font-family:'Cormorant Garamond',Georgia,serif;font-size:64px;font-weight:600;color:#2E251B;line-height:1.16;margin-top:6px;">
        gives
      </div>
      <div style="font-family:'Great Vibes',cursive;font-size:150px;color:#DE761E;line-height:0.95;margin-top:4px;">
        Wings.
      </div>
    </div>

    <!-- Exact matching golden scalloped Indian arch double-border (same height as Glass 1!) -->
    {indian_arch_svg(G3_W, G3_H, inset=30, arch_h=245, peak_shoulder=0.22)}
    """


def build_combined_inner(g1_inner: str, g2_inner: str, g3_inner: str) -> str:
    return f"""
      <div style="position:absolute;left:0;top:0;width:{G1_W}px;height:{G1_H}px;overflow:hidden;">{g1_inner}</div>
      <div style="position:absolute;left:{G1_W}px;top:0;width:{G2_W}px;height:{G2_H}px;overflow:hidden;">{g2_inner}</div>
      <div style="position:absolute;left:{G1_W + G2_W}px;top:0;width:{G3_W}px;height:{G3_H}px;overflow:hidden;">{g3_inner}</div>
    """


def build_presentation_board(browser: str, combined_path: Path, out_path: Path) -> None:
    bw, bh = 2500, 1520
    uri = b64_uri(combined_path)
    html_str = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {bw}px; height: {bh}px; overflow: hidden;
    background: #F4EFE3;
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
    color: #0D2B6B;
    padding: 58px 72px;
  }}
  .top {{
    display: flex; align-items: flex-end; justify-content: space-between;
    padding-bottom: 24px; margin-bottom: 34px;
    border-bottom: 2px solid rgba(13,43,107,0.12);
  }}
  h1 {{ font-size: 44px; font-weight: 800; letter-spacing: -0.02em; }}
  .sub {{ font-size: 22px; color: #4A6084; margin-top: 8px; font-weight: 500; }}
  .pill {{ background: #0D2B6B; color: #fff; padding: 14px 26px; border-radius: 999px; font-size: 20px; font-weight: 700; }}
  .card {{
    background: #fff; border-radius: 24px; padding: 34px 40px 38px;
    box-shadow: 0 18px 46px rgba(13,43,107,0.08);
    border: 1.5px solid rgba(13,43,107,0.07);
  }}
  .dims {{ display: flex; width: 100%; height: 38px; margin-bottom: 10px; font-size: 18px; font-weight: 700; color: #3D5275; }}
  .dims div {{
    display: flex; align-items: center; justify-content: center;
    background: #F8FAFC; border: 1.5px solid #94A3B8; margin: 0 -0.75px;
  }}
  .wall {{
    position: relative; width: 100%; overflow: hidden;
    border-radius: 6px; border: 1.5px solid rgba(13,43,107,0.16);
    box-shadow: 0 8px 26px rgba(13,43,107,0.10);
  }}
  .wall img {{ width: 100%; height: auto; display: block; }}
  .seam {{ position: absolute; top: 0; bottom: 0; width: 0; border-left: 2px dashed rgba(13,43,107,0.36); }}
  .legend {{ display: flex; justify-content: space-between; margin-top: 22px; font-size: 20px; color: #334155; font-weight: 500; }}
  .legend strong {{ color: #0D2B6B; }}
</style></head>
<body>
  <div class="top">
    <div>
      <h1>Hugs and Giggles — Office Glass Wall Final Layout</h1>
      <div class="sub">Exact SS1 (46&Prime;) &bull; SS2 (10&Prime;) &bull; SS3 Imagination (37&Prime;) &bull; Height 43&Prime; &bull; Edge-to-Edge Touching</div>
    </div>
    <div class="pill">TOTAL: 93&Prime; &times; 43&Prime; (7.75 &times; 3.58 ft)</div>
  </div>
  <div class="card">
    <div class="dims">
      <div style="width:49.462%">GLASS 1 (SS1) &bull; 46&Prime; &times; 43&Prime;</div>
      <div style="width:10.753%;background:#FFF7ED;color:#C2410C">10&Prime;</div>
      <div style="width:39.785%">GLASS 3 (SS3) &bull; 37&Prime; &times; 43&Prime;</div>
    </div>
    <div class="wall">
      <img src="{uri}">
      <div class="seam" style="left:49.462%;"></div>
      <div class="seam" style="left:60.215%;"></div>
    </div>
    <div class="legend">
      <div><strong>Glass 1 (46&Prime; &times; 43&Prime;):</strong> Little Dreams Take a Bright Flight &bull; स्वप्नान् साकारयामः</div>
      <div><strong>Glass 2 (10&Prime; &times; 43&Prime;):</strong> Om, Bells, Book Tree &bull; The Power of Learning</div>
      <div><strong>Glass 3 (37&Prime; &times; 43&Prime;):</strong> Imagination gives Wings &bull; कल्पना शक्तिदायिनी</div>
    </div>
  </div>
</body></html>"""
    render_html_to_jpg(browser, html_str, out_path, bw, bh)


def write_open_previews_html() -> None:
    content = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Hugs and Giggles — Office Glass Wall (46 | 10 | 37 x 43 in)</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800&display=swap');
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Inter', 'Segoe UI', Arial, sans-serif; background: #F4EFE3; color: #0D2B6B; padding: 34px 40px 60px; max-width: 1480px; margin: 0 auto; }
  h1 { font-size: 28px; font-weight: 800; }
  .sub { font-size: 14px; color: #4A6084; margin: 6px 0 24px; }
  .card { background: #fff; border-radius: 18px; padding: 24px; margin-bottom: 26px; box-shadow: 0 12px 30px rgba(13,43,107,0.07); }
  .card h2 { font-size: 19px; font-weight: 800; margin-bottom: 12px; }
  .grid { display: grid; grid-template-columns: 46fr 10fr 37fr; gap: 18px; align-items: start; }
  img { width: 100%; height: auto; border-radius: 8px; border: 1px solid rgba(13,43,107,0.14); display: block; }
  a { color: #D96518; font-weight: 600; font-size: 13px; text-decoration: none; display: inline-block; margin-top: 8px; }
  a:hover { text-decoration: underline; }
</style>
</head>
<body>
  <h1>Hugs and Giggles — Office Glass Wall Previews</h1>
  <div class="sub">SS1 (46&Prime; &times; 43&Prime;) &bull; SS2 (10&Prime; &times; 43&Prime;) &bull; SS3 Imagination (37&Prime; &times; 43&Prime;) &bull; Edge-to-Edge Touching</div>

  <div class="card">
    <h2>Combined Wall Preview (93&Prime; &times; 43&Prime; — Presentation Board)</h2>
    <img src="PRESENTATION_BOARD_46_10_37.jpg" alt="Combined Presentation Board">
    <a href="COMBINED_WALL_93x43in_PREVIEW.jpg" target="_blank">Open Clean Combined 93&Prime;&times;43&Prime; JPG &rarr;</a>
  </div>

  <div class="card">
    <h2>3 Individual Glass Panels (Exact Proportions)</h2>
    <div class="grid">
      <div>
        <img src="Glass_1_SS1_46x43in_PREVIEW.jpg" alt="Glass 1">
        <a href="Glass_1_SS1_46x43in_PREVIEW.jpg" target="_blank">Glass 1 (46&Prime;&times;43&Prime;) Full View &rarr;</a>
      </div>
      <div>
        <img src="Glass_2_SS2_10x43in_PREVIEW.jpg" alt="Glass 2">
        <a href="Glass_2_SS2_10x43in_PREVIEW.jpg" target="_blank">Glass 2 (10&Prime;&times;43&Prime;) &rarr;</a>
      </div>
      <div>
        <img src="Glass_3_SS3_37x43in_PREVIEW.jpg" alt="Glass 3">
        <a href="Glass_3_SS3_37x43in_PREVIEW.jpg" target="_blank">Glass 3 (37&Prime;&times;43&Prime;) Full View &rarr;</a>
      </div>
    </div>
  </div>
</body></html>"""
    (PREVIEWS_DIR / "OPEN_PREVIEWS.html").write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--print-dpi", type=int, default=0, help="Export full-size print JPGs + 1:10 PDFs at given DPI (e.g. 150)")
    args = parser.parse_args()

    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    browser = find_browser()

    print("Preparing seamless watercolor assets...")
    rainbow = prepare_seamless_png("ss1_rainbow.jpg", "ss1_rainbow_clean.png", 0.03, False)
    lotus = prepare_seamless_png("ss1_lotus_hills.jpg", "ss1_lotus_hills_clean.png", 0.01, True)
    om = prepare_seamless_png("ss2_om_bells.jpg", "ss2_om_bells_clean.png", 0.02, False)
    book_tree = prepare_seamless_png("ss2_pencil_book_tree.jpg", "ss2_pencil_book_tree_clean.png", 0.02, False)
    flowers = prepare_seamless_png("ss2_bottom_flowers.jpg", "ss2_bottom_flowers_clean.png", 0.01, True)
    ss3_tree = prepare_seamless_png("ss3_pencil_tree.jpg", "ss3_pencil_tree_clean.png", 0.02, False, bg_cutoff=19.0)

    logo_uri = b64_uri(LOGO_PATH)
    g1_inner = build_glass1_inner(logo_uri, b64_uri(rainbow), b64_uri(lotus))
    g2_inner = build_glass2_inner(logo_uri, b64_uri(om), b64_uri(book_tree), b64_uri(flowers))
    g3_inner = build_glass3_inner(logo_uri, b64_uri(ss3_tree), b64_uri(flowers))
    comb_inner = build_combined_inner(g1_inner, g2_inner, g3_inner)

    if args.print_dpi > 0:
        PRINT_DIR.mkdir(parents=True, exist_ok=True)
        dsf = args.print_dpi / BASE_PPI
        print(f"Exporting PRINT PACK at {args.print_dpi} DPI (dsf={dsf:.3f})...")
        specs = [
            ("Glass_1_SS1_46x43in", G1_W, G1_H, 46, 43, g1_inner),
            ("Glass_2_SS2_10x43in", G2_W, G2_H, 10, 43, g2_inner),
            ("Glass_3_SS3_37x43in", G3_W, G3_H, 37, 43, g3_inner),
        ]
        for name, w, h, w_in, h_in, inner in specs:
            out_jpg = PRINT_DIR / f"{name}_PRINT_{args.print_dpi}DPI.jpg"
            out_pdf = PRINT_DIR / f"{name}_PRINT_1to10.pdf"
            print(f"  Rendering {out_pdf.name} ({w_in/10} x {h_in/10} in vector PDF)...")
            render_html_to_pdf(browser, page_wrapper(w, h, inner, pdf_size_in=(w_in/10, h_in/10)), out_pdf)
            print(f"  Rendering {out_jpg.name} ({int(w_in*args.print_dpi)} x {int(h_in*args.print_dpi)} px @ {args.print_dpi} DPI)...")
            render_html_to_jpg(browser, page_wrapper(w, h, inner), out_jpg, w, h, dsf=dsf, quality=92, dpi=args.print_dpi)
        print("PRINT PACK DONE!")
        return

    print("Rendering previews (40 px/in)...")
    render_html_to_jpg(browser, page_wrapper(G1_W, G1_H, g1_inner), PREVIEWS_DIR / "Glass_1_SS1_46x43in_PREVIEW.jpg", G1_W, G1_H)
    render_html_to_jpg(browser, page_wrapper(G2_W, G2_H, g2_inner), PREVIEWS_DIR / "Glass_2_SS2_10x43in_PREVIEW.jpg", G2_W, G2_H)
    render_html_to_jpg(browser, page_wrapper(G3_W, G3_H, g3_inner), PREVIEWS_DIR / "Glass_3_SS3_37x43in_PREVIEW.jpg", G3_W, G3_H)
    comb_path = PREVIEWS_DIR / "COMBINED_WALL_93x43in_PREVIEW.jpg"
    render_html_to_jpg(browser, page_wrapper(TOT_W, G1_H, comb_inner), comb_path, TOT_W, G1_H)
    build_presentation_board(browser, comb_path, PREVIEWS_DIR / "PRESENTATION_BOARD_46_10_37.jpg")
    write_open_previews_html()
    print("PREVIEWS DONE!")


if __name__ == "__main__":
    main()

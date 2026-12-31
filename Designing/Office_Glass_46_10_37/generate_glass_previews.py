"""
Hugs and Giggles — Office Glass Wall Triptych Previews (46 | 10 | 37 x 43 in, Edge-to-Edge Touching)

Generates to-scale Warm Editorial Watercolor previews for founder review:
  1. previews/Option_A_PLAY_EXPLORE_LEARN_PREVIEW.jpg       (3720 x 1720 px, clean seamless)
  2. previews/Option_A_PLAY_EXPLORE_LEARN_WITH_SEAMS.jpg    (with subtle glass-joint guide overlay)
  3. previews/Option_B_PLAY_EXPLORE_GROW_LEARN_PREVIEW.jpg  (3720 x 1720 px, clean seamless)
  4. previews/Option_B_PLAY_EXPLORE_GROW_LEARN_WITH_SEAMS.jpg
  5. previews/BOTH_OPTIONS_COMPARISON_BOARD.jpg             (side-by-side / stacked architectural board)
  6. previews/OPEN_PREVIEWS.html                            (1-click interactive viewer with seam toggle)
"""

import base64
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR.parent.parent
ART_DIR = BASE_DIR / "artwork"
PREVIEWS_DIR = BASE_DIR / "previews"
LOGO_PATH = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"

# Exact physical geometry: 40 px = 1 inch
SCALE = 40
W_LEFT = 46 * SCALE    # 1840 px
W_MID = 10 * SCALE     # 400 px
W_RIGHT = 37 * SCALE   # 1480 px
CW = W_LEFT + W_MID + W_RIGHT  # 3720 px (93 in)
CH = 43 * SCALE        # 1720 px (43 in)

# Unified warm cream paper matched to generated watercolors
BG_RGB = (252, 248, 232)
BG_HEX = "#FCF8E8"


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


def prepare_seamless_art(src_name: str, out_name: str, trim_pad_pct: float = 0.03) -> tuple[Path, tuple[int, int]]:
    """
    1. Color-normalizes corner cream tint cleanly to exact BG_RGB (#FCF8E8).
    2. Auto-crops excessive blank cream margins while keeping a soft breathing margin.
    3. Adds a feathered alpha edge so there is ZERO visible rectangular seam.
    """
    src = ART_DIR / src_name
    out = ART_DIR / out_name
    im = Image.open(src).convert("RGB")
    arr = np.array(im, dtype=np.float32)

    # Sample actual paper corners
    h, w, _ = arr.shape
    patches = [
        arr[:24, :24], arr[:24, w-24:],
        arr[h-24:, :24], arr[h-24:, w-24:]
    ]
    src_bg = np.median(np.concatenate([p.reshape(-1, 3) for p in patches], axis=0), axis=0)

    # Gentle per-channel white-point shift so paper matches BG_RGB without clipping watercolor tones
    target_bg = np.array(BG_RGB, dtype=np.float32)
    scale = target_bg / np.maximum(src_bg, 1.0)
    arr_corr = np.clip(arr * scale, 0, 255)

    # Detect ink/paint pixels by distance from BG_RGB
    diff = np.linalg.norm(arr_corr - target_bg, axis=2)
    mask_paint = diff > 10.0
    ys, xs = np.where(mask_paint)
    if len(ys) > 0:
        pad_x = int((xs.max() - xs.min()) * trim_pad_pct)
        pad_y = int((ys.max() - ys.min()) * trim_pad_pct)
        x0 = max(0, int(xs.min()) - pad_x)
        y0 = max(0, int(ys.min()) - pad_y)
        x1 = min(w, int(xs.max()) + pad_x)
        y1 = min(h, int(ys.max()) + pad_y)
    else:
        x0, y0, x1, y1 = 0, 0, w, h

    crop_rgb = arr_corr[y0:y1, x0:x1].astype(np.uint8)
    ch, cw, _ = crop_rgb.shape

    # Convert very-near-background cream smoothly toward transparent (preserves delicate pigment)
    crop_diff = np.linalg.norm(crop_rgb.astype(np.float32) - target_bg, axis=2)
    # Soft ramp: diff <= 4 -> 0 alpha, diff >= 22 -> 255 alpha
    alpha_paint = np.clip((crop_diff - 3.5) / 18.5, 0.0, 1.0)
    # Smoothly keep interior of bright objects (e.g. cream book pages / white balloon stripes) opaque
    # by computing a blurred mask of painted regions + edge feather
    alpha_img = Image.fromarray((alpha_paint * 255).astype(np.uint8), mode="L")
    alpha_solid = alpha_img.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(radius=4))
    alpha_final = np.maximum(np.array(alpha_img, dtype=np.float32), np.array(alpha_solid, dtype=np.float32) * 0.92)
    alpha_final = np.clip(alpha_final, 0, 255)

    # Hard-feather outermost 2.5% border so zero rectangle edge can ever appear
    edge_x = np.ones(cw, dtype=np.float32)
    edge_y = np.ones(ch, dtype=np.float32)
    fx = max(6, int(cw * 0.025))
    fy = max(6, int(ch * 0.025))
    ramp_x = np.linspace(0.0, 1.0, fx)
    ramp_y = np.linspace(0.0, 1.0, fy)
    edge_x[:fx] = ramp_x
    edge_x[-fx:] = ramp_x[::-1]
    edge_y[:fy] = ramp_y
    edge_y[-fy:] = ramp_y[::-1]
    edge_mask = np.outer(edge_y, edge_x)

    alpha_u8 = np.clip(alpha_final * edge_mask, 0, 255).astype(np.uint8)
    # Actually keep full RGB where paper matched, only feather alpha softly
    rgba = np.dstack([crop_rgb, alpha_u8])
    Image.fromarray(rgba, mode="RGBA").save(out)
    return out, (cw, ch)


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def render_html_to_jpg(browser: str, html_str: str, out_jpg: Path, width: int, height: int) -> None:
    tmp_dir = Path(tempfile.mkdtemp(prefix="hg_glass_"))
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
                    "--virtual-time-budget=8000",
                    f"--window-size={width},{height}",
                    "--force-device-scale-factor=1",
                    f"--screenshot={out_png}",
                    html_file.as_uri(),
                ],
                check=True, timeout=120,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        finally:
            shutil.rmtree(profile, ignore_errors=True)

        im = Image.open(out_png).convert("RGB")
        if im.size != (width, height):
            im = im.crop((0, 0, min(width, im.width), min(height, im.height)))
            if im.size != (width, height):
                padded = Image.new("RGB", (width, height), BG_RGB)
                padded.paste(im, (0, 0))
                im = padded
        im.save(out_jpg, quality=94, optimize=True)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def shared_styles() -> str:
    return f"""
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: {CW}px;
      height: {CH}px;
      overflow: hidden;
      background: {BG_HEX};
      font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
      color: #0D2B6B;
      -webkit-font-smoothing: antialiased;
    }}
    .canvas {{
      position: relative;
      width: {CW}px;
      height: {CH}px;
      background: {BG_HEX};
      overflow: hidden;
    }}
    /* Seamless ambient watercolor washes spanning all 3 glasses */
    .wash {{
      position: absolute;
      border-radius: 50%;
      pointer-events: none;
    }}
    .wash-sun-left {{
      top: -260px; left: -120px;
      width: 1500px; height: 1100px;
      background: radial-gradient(circle, rgba(250, 204, 21, 0.12) 0%, rgba(249, 115, 22, 0.05) 38%, rgba(252, 248, 232, 0) 70%);
    }}
    .wash-sky-mid {{
      top: 120px; left: 1320px;
      width: 1380px; height: 1050px;
      background: radial-gradient(circle, rgba(14, 165, 233, 0.09) 0%, rgba(186, 230, 253, 0.05) 42%, rgba(252, 248, 232, 0) 70%);
    }}
    .wash-peach-right {{
      top: -200px; right: -160px;
      width: 1280px; height: 1050px;
      background: radial-gradient(circle, rgba(249, 115, 22, 0.08) 0%, rgba(250, 204, 21, 0.06) 40%, rgba(252, 248, 232, 0) 72%);
    }}
    .wash-meadow-band {{
      position: absolute;
      left: -80px; right: -80px; bottom: -160px;
      height: 520px;
      background: radial-gradient(ellipse 62% 75% at 24% 72%, rgba(134, 189, 126, 0.17) 0%, rgba(252, 248, 232, 0) 72%),
                  radial-gradient(ellipse 52% 65% at 56% 78%, rgba(148, 197, 140, 0.15) 0%, rgba(252, 248, 232, 0) 72%),
                  radial-gradient(ellipse 60% 78% at 82% 72%, rgba(134, 189, 126, 0.16) 0%, rgba(252, 248, 232, 0) 72%);
      pointer-events: none;
    }}
    /* Delicate cotton paper texture across full seamless triptych */
    .paper-grain {{
      position: absolute; inset: 0;
      opacity: 0.038;
      pointer-events: none;
      z-index: 20;
    }}
    /* Delicate top botanical corner line */
    .subtle-frame-top {{
      position: absolute;
      top: 56px; left: 72px; right: 72px;
      height: 1px;
      background: linear-gradient(90deg, rgba(13,43,107,0) 0%, rgba(13,43,107,0.11) 18%, rgba(249,115,22,0.14) 52%, rgba(22,163,74,0.12) 82%, rgba(13,43,107,0) 100%);
      pointer-events: none;
      z-index: 3;
    }}
    .subtle-frame-bottom {{
      display: none;
    }}
    .art-img {{
      position: absolute;
      pointer-events: none;
      mix-blend-mode: multiply;
    }}
    .eyebrow {{
      font-size: 21px;
      font-weight: 700;
      letter-spacing: 0.28em;
      text-transform: uppercase;
      display: inline-flex;
      align-items: center;
      gap: 14px;
    }}
    .eyebrow-dot {{
      width: 9px; height: 9px; border-radius: 50%;
    }}
    .hero-word {{
      font-weight: 800;
      letter-spacing: -0.025em;
      line-height: 0.96;
      color: #0D2B6B;
    }}
    .subtitle {{
      font-size: 36px;
      font-weight: 500;
      color: #3E547A;
      letter-spacing: 0.005em;
    }}
    .accent-rule {{
      width: 92px; height: 5px; border-radius: 99px;
      margin: 22px auto 20px;
    }}
    .footer-line {{
      position: absolute;
      bottom: 42px;
      z-index: 15;
      display: flex;
      align-items: center;
      gap: 20px;
      font-size: 24px;
      font-weight: 600;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      color: #4A6084;
    }}
    .footer-logo {{
      height: 58px;
      width: auto;
      display: block;
    }}
    /* Subtle glass-joint preview overlay (ONLY on _WITH_SEAMS versions) */
    .seam-line {{
      position: absolute;
      top: 0; bottom: 0;
      width: 0;
      border-left: 2.5px dashed rgba(13, 43, 107, 0.32);
      z-index: 50;
      pointer-events: none;
    }}
    .seam-gloss {{
      position: absolute;
      top: 0; bottom: 0;
      width: 6px;
      margin-left: -3px;
      background: linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.55) 50%, rgba(13,43,107,0.08) 100%);
      z-index: 49;
      pointer-events: none;
    }}
    .seam-tag {{
      position: absolute;
      top: 18px;
      padding: 6px 14px;
      border-radius: 999px;
      background: rgba(13, 43, 107, 0.78);
      color: #fff;
      font-size: 16px;
      font-weight: 700;
      letter-spacing: 0.08em;
      transform: translateX(-50%);
      z-index: 55;
      white-space: nowrap;
    }}
    """


def grain_svg() -> str:
    return """
    <svg class="paper-grain" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <filter id="paperNoise">
        <feTurbulence type="fractalNoise" baseFrequency="0.68" numOctaves="3" stitchTiles="stitch"/>
        <feColorMatrix type="saturate" values="0"/>
      </filter>
      <rect width="100%" height="100%" filter="url(#paperNoise)"/>
    </svg>
    """


def seams_overlay(show_seams: bool) -> str:
    if not show_seams:
        return ""
    return f"""
      <div class="seam-gloss" style="left:{W_LEFT}px;"></div>
      <div class="seam-line" style="left:{W_LEFT}px;"></div>
      <div class="seam-gloss" style="left:{W_LEFT + W_MID}px;"></div>
      <div class="seam-line" style="left:{W_LEFT + W_MID}px;"></div>
      <div class="seam-tag" style="left:{W_LEFT // 2}px;">GLASS 1 &bull; 46 &times; 43&quot;</div>
      <div class="seam-tag" style="left:{W_LEFT + W_MID // 2}px;">GLASS 2 &bull; 10 &times; 43&quot;</div>
      <div class="seam-tag" style="left:{W_LEFT + W_MID + W_RIGHT // 2}px;">GLASS 3 &bull; 37 &times; 43&quot;</div>
    """


def build_option_a_html(art_play_uri: str, art_balloon_uri: str, art_learn_uri: str, logo_uri: str, show_seams: bool) -> str:
    """Option A: PLAY | EXPLORE (vertical + balloon/telescope) | LEARN"""
    stacked_explore = "".join(
        f'<span style="color:{"#E06D1C" if ch == "O" else "#0D2B6B"};">{ch}</span>'
        for ch in "EXPLORE"
    )
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{shared_styles()}
  .panel-hdr {{
    position: absolute;
    top: 122px;
    text-align: center;
    z-index: 12;
  }}
  .explore-spine {{
    position: absolute;
    left: {W_LEFT}px;
    width: {W_MID}px;
    top: 96px;
    display: flex;
    flex-direction: column;
    align-items: center;
    z-index: 12;
  }}
  .explore-stack {{
    display: flex;
    flex-direction: column;
    align-items: center;
    line-height: 1.00;
    font-size: 62px;
    font-weight: 800;
    letter-spacing: 0.04em;
    margin-top: 14px;
  }}
  .explore-whisper {{
    position: absolute;
    left: {W_LEFT}px;
    width: {W_MID}px;
    bottom: 54px;
    text-align: center;
    font-size: 20px;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #51688D;
    z-index: 12;
  }}
</style></head>
<body>
<div class="canvas">
  <div class="wash wash-sun-left"></div>
  <div class="wash wash-sky-mid"></div>
  <div class="wash wash-peach-right"></div>
  <div class="wash-meadow-band"></div>
  <div class="subtle-frame-top"></div>
  <div class="subtle-frame-bottom"></div>

  <!-- Continuous Golden Breeze & Paper-Plane Flight Path Crossing ALL 3 Glasses -->
  <svg width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}" style="position:absolute;inset:0;z-index:6;pointer-events:none;">
    <defs>
      <linearGradient id="breezeGradA" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#F59E0B" stop-opacity="0.10"/>
        <stop offset="30%" stop-color="#F97316" stop-opacity="0.40"/>
        <stop offset="56%" stop-color="#0EA5E9" stop-opacity="0.42"/>
        <stop offset="85%" stop-color="#F59E0B" stop-opacity="0.34"/>
        <stop offset="100%" stop-color="#16A34A" stop-opacity="0.12"/>
      </linearGradient>
    </defs>
    <!-- Sweeping dashed flight trail across 46|10 seam and 10|37 seam -->
    <path d="M 1378 688 C 1595 628, 1735 748, 1935 768 C 2160 790, 2245 645, 2450 675 C 2610 698, 2725 815, 2835 842"
          fill="none" stroke="url(#breezeGradA)" stroke-width="5.5" stroke-dasharray="14 14" stroke-linecap="round"/>
    <!-- Second ultra-soft drifting wind ribbon crossing bottom horizon -->
    <path d="M 180 1552 Q 960 1525, 1840 1550 T 3540 1546"
          fill="none" stroke="rgba(116,168,108,0.22)" stroke-width="4" stroke-linecap="round"/>
    <!-- Soft tiny sparkles drifting across seams -->
    <g fill="#F4B740" opacity="0.72">
      <path d="M1745 712 l5 13 13 5 -13 5 -5 13 -5 -13 -13 -5 13 -5 z"/>
      <path d="M1895 725 l3.5 9 9 3.5 -9 3.5 -3.5 9 -3.5 -9 -9 -3.5 9 -3.5 z" fill="#38BDF8"/>
      <path d="M2295 692 l5 13 13 5 -13 5 -5 13 -5 -13 -13 -5 13 -5 z"/>
      <path d="M2385 605 l3.5 9 9 3.5 -9 3.5 -3.5 9 -3.5 -9 -9 -3.5 9 -3.5 z" fill="#F97316" opacity="0.65"/>
      <circle cx="1520" cy="672" r="4.5" fill="#F59E0B" opacity="0.65"/>
      <circle cx="1802" cy="792" r="5" fill="#F97316" opacity="0.55"/>
      <circle cx="1862" cy="762" r="4" fill="#F59E0B" opacity="0.65"/>
      <circle cx="2212" cy="726" r="5.5" fill="#38BDF8" opacity="0.55"/>
      <circle cx="2268" cy="770" r="4" fill="#16A34A" opacity="0.45"/>
      <circle cx="2560" cy="645" r="4.5" fill="#F59E0B" opacity="0.55"/>
    </g>
    <!-- Soft floating translucent bubbles on PLAY side -->
    <circle cx="1635" cy="735" r="22" fill="rgba(14,165,233,0.06)" stroke="rgba(14,165,233,0.28)" stroke-width="2.5"/>
    <circle cx="1628" cy="727" r="5" fill="rgba(255,255,255,0.65)"/>
    <circle cx="1690" cy="690" r="13" fill="rgba(249,115,22,0.05)" stroke="rgba(249,115,22,0.24)" stroke-width="2"/>
    <!-- Floating warm golden dust near LEARN -->
    <circle cx="2430" cy="790" r="11" fill="rgba(250,204,21,0.12)" stroke="rgba(245,158,11,0.28)" stroke-width="1.8"/>
    <!-- Subtle delicate botanical leaf sprig near top corners (keeps gallery elegance) -->
    <g transform="translate(88, 128)" opacity="0.48" stroke="#76A56E" stroke-width="2.5" fill="none">
      <path d="M0 90 Q 12 40, 48 8"/>
      <path d="M16 56 Q 3 44, 10 30 Q 26 36, 16 56 Z" fill="rgba(134,189,126,0.35)"/>
      <path d="M28 36 Q 48 36, 52 20 Q 34 18, 28 36 Z" fill="rgba(134,189,126,0.35)"/>
    </g>
    <g transform="translate(3632, 128) scale(-1,1)" opacity="0.48" stroke="#76A56E" stroke-width="2.5" fill="none">
      <path d="M0 90 Q 12 40, 48 8"/>
      <path d="M16 56 Q 3 44, 10 30 Q 26 36, 16 56 Z" fill="rgba(134,189,126,0.35)"/>
      <path d="M28 36 Q 48 36, 52 20 Q 34 18, 28 36 Z" fill="rgba(134,189,126,0.35)"/>
    </g>
  </svg>

  <!-- Watercolor Hero Artworks -->
  <!-- Glass 1 (46"): PLAY world resting on shared horizon -->
  <img class="art-img" src="{art_play_uri}" style="left:210px; bottom:112px; width:1360px; height:auto; z-index:8;">
  <!-- Glass 2 (10"): EXPLORE hot-air balloon & telescope (fits cleanly inside slim 400px strip!) -->
  <img class="art-img" src="{art_balloon_uri}" style="left:{W_LEFT + 4}px; bottom:120px; width:392px; height:auto; z-index:8;">
  <!-- Glass 3 (37"): LEARN storybook, globe & brushes resting on shared horizon -->
  <img class="art-img" src="{art_learn_uri}" style="left:{W_LEFT + W_MID + 140}px; bottom:114px; width:1180px; height:auto; z-index:8;">

  <!-- Glass 1 Header: PLAY -->
  <div class="panel-hdr" style="left:0; width:{W_LEFT}px;">
    <div class="eyebrow" style="color:#D96518;">
      <span class="eyebrow-dot" style="background:#F97316;"></span>
      Wonder &amp; Joy
      <span class="eyebrow-dot" style="background:#F97316;"></span>
    </div>
    <div class="hero-word" style="font-size:196px; margin-top:16px;">PLAY</div>
    <div class="accent-rule" style="background:linear-gradient(90deg,#FACC15,#F97316);"></div>
    <div class="subtitle">Where every little story begins</div>
  </div>

  <!-- Glass 2 Vertical Spine: EXPLORE -->
  <div class="explore-spine">
    <svg width="34" height="34" viewBox="0 0 36 36">
      <path d="M18 2 L21.5 14.5 L34 18 L21.5 21.5 L18 34 L14.5 21.5 L2 18 L14.5 14.5 Z" fill="#F59E0B" opacity="0.88"/>
    </svg>
    <div class="explore-stack">{stacked_explore}</div>
    <div style="width:44px;height:4px;border-radius:99px;background:linear-gradient(90deg,#0EA5E9,#F97316);margin-top:20px;"></div>
  </div>
  <div class="explore-whisper">Curiosity Leads</div>

  <!-- Glass 3 Header: LEARN -->
  <div class="panel-hdr" style="left:{W_LEFT + W_MID}px; width:{W_RIGHT}px;">
    <div class="eyebrow" style="color:#1E824C;">
      <span class="eyebrow-dot" style="background:#16A34A;"></span>
      Minds in Bloom
      <span class="eyebrow-dot" style="background:#16A34A;"></span>
    </div>
    <div class="hero-word" style="font-size:196px; margin-top:16px;">LEARN</div>
    <div class="accent-rule" style="background:linear-gradient(90deg,#0EA5E9,#16A34A);"></div>
    <div class="subtitle">Growing curious, kind &amp; confident</div>
  </div>

  <!-- Quiet Minimal Office Branding (clear of every glass seam!) -->
  <div class="footer-line" style="left:88px;">
    <span>Play &bull; Learn &bull; Explore &bull; Grow</span>
  </div>
  <div class="footer-line" style="right:88px; gap:16px;">
    <img class="footer-logo" src="{logo_uri}" alt="Hugs and Giggles">
  </div>

  {grain_svg()}
  {seams_overlay(show_seams)}
</div>
</body></html>"""


def build_option_b_html(art_play_uri: str, art_stem_uri: str, art_learn_uri: str, logo_uri: str, show_seams: bool) -> str:
    """Option B: PLAY • EXPLORE | H&G Logo + GROW (botanical sunflower spine) | LEARN"""
    stacked_grow = "".join(
        f'<span style="color:{"#1F7A48" if i in (0,2) else "#0D2B6B"};">{ch}</span>'
        for i, ch in enumerate("GROW")
    )
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{shared_styles()}
  .panel-hdr {{
    position: absolute;
    top: 136px;
    text-align: center;
    z-index: 12;
  }}
  .grow-spine {{
    position: absolute;
    left: {W_LEFT}px;
    width: {W_MID}px;
    top: 94px;
    display: flex;
    flex-direction: column;
    align-items: center;
    z-index: 12;
  }}
  .spine-logo {{
    width: 244px;
    height: auto;
    display: block;
    margin-bottom: 24px;
  }}
  .spine-divider {{
    width: 68px;
    height: 2px;
    background: linear-gradient(90deg, rgba(249,115,22,0), rgba(249,115,22,0.55), rgba(22,163,74,0));
    margin-bottom: 26px;
  }}
  .grow-stack {{
    display: flex;
    flex-direction: column;
    align-items: center;
    line-height: 1.08;
    font-size: 64px;
    font-weight: 800;
    letter-spacing: 0.06em;
  }}
  .grow-whisper {{
    position: absolute;
    left: {W_LEFT}px;
    width: {W_MID}px;
    bottom: 48px;
    text-align: center;
    font-size: 16.5px;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #46705A;
    z-index: 12;
  }}
  .pair-dot {{
    display: inline-block;
    width: 26px; height: 26px;
    border-radius: 50%;
    background: #F97316;
    margin: 0 28px;
    vertical-align: middle;
    transform: translateY(-10px);
  }}
</style></head>
<body>
<div class="canvas">
  <div class="wash wash-sun-left"></div>
  <div class="wash wash-sky-mid"></div>
  <div class="wash wash-peach-right"></div>
  <div class="wash-meadow-band"></div>
  <div class="subtle-frame-top"></div>
  <div class="subtle-frame-bottom"></div>

  <!-- Continuous Golden Breeze & Pollen Arc Crossing ALL 3 Glasses -->
  <svg width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}" style="position:absolute;inset:0;z-index:6;pointer-events:none;">
    <defs>
      <linearGradient id="breezeGradB" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#F59E0B" stop-opacity="0.10"/>
        <stop offset="30%" stop-color="#F97316" stop-opacity="0.38"/>
        <stop offset="56%" stop-color="#16A34A" stop-opacity="0.40"/>
        <stop offset="85%" stop-color="#0EA5E9" stop-opacity="0.34"/>
        <stop offset="100%" stop-color="#F59E0B" stop-opacity="0.12"/>
      </linearGradient>
    </defs>
    <!-- Soft golden pollen arc flowing from PLAY paper plane -> GROW sunflower butterflies -> LEARN birds -->
    <path d="M 1378 688 C 1595 635, 1745 752, 1955 772 C 2170 792, 2245 675, 2450 688 C 2615 698, 2725 798, 2835 838"
          fill="none" stroke="url(#breezeGradB)" stroke-width="5.5" stroke-dasharray="14 14" stroke-linecap="round"/>
    <!-- Shared soft meadow horizon line -->
    <path d="M 180 1552 Q 960 1525, 1840 1550 T 3540 1546"
          fill="none" stroke="rgba(116,168,108,0.24)" stroke-width="4" stroke-linecap="round"/>
    <!-- Soft golden pollen dots & tiny sparkles -->
    <g fill="#F4B740" opacity="0.72">
      <path d="M1748 808 l5 13 13 5 -13 5 -5 13 -5 -13 -13 -5 13 -5 z"/>
      <path d="M2292 678 l5 13 13 5 -13 5 -5 13 -5 -13 -13 -5 13 -5 z"/>
      <path d="M2388 618 l3.5 9 9 3.5 -9 3.5 -3.5 9 -3.5 -9 -9 -3.5 9 -3.5 z" fill="#38BDF8"/>
      <circle cx="1802" cy="910" r="5" fill="#F97316" opacity="0.55"/>
      <circle cx="1862" cy="842" r="4" fill="#16A34A" opacity="0.45"/>
      <circle cx="2220" cy="760" r="5" fill="#F59E0B" opacity="0.60"/>
      <circle cx="2268" cy="792" r="4" fill="#0EA5E9" opacity="0.48"/>
    </g>
    <!-- Soft floating translucent bubbles on PLAY•EXPLORE side -->
    <circle cx="1635" cy="730" r="22" fill="rgba(14,165,233,0.06)" stroke="rgba(14,165,233,0.28)" stroke-width="2.5"/>
    <circle cx="1628" cy="722" r="5" fill="rgba(255,255,255,0.65)"/>
    <circle cx="1690" cy="685" r="13" fill="rgba(249,115,22,0.05)" stroke="rgba(249,115,22,0.24)" stroke-width="2"/>
    <!-- Subtle botanical corner flourishes -->
    <g transform="translate(88, 128)" opacity="0.48" stroke="#76A56E" stroke-width="2.5" fill="none">
      <path d="M0 90 Q 12 40, 48 8"/>
      <path d="M16 56 Q 3 44, 10 30 Q 26 36, 16 56 Z" fill="rgba(134,189,126,0.35)"/>
      <path d="M28 36 Q 48 36, 52 20 Q 34 18, 28 36 Z" fill="rgba(134,189,126,0.35)"/>
    </g>
    <g transform="translate(3632, 128) scale(-1,1)" opacity="0.48" stroke="#76A56E" stroke-width="2.5" fill="none">
      <path d="M0 90 Q 12 40, 48 8"/>
      <path d="M16 56 Q 3 44, 10 30 Q 26 36, 16 56 Z" fill="rgba(134,189,126,0.35)"/>
      <path d="M28 36 Q 48 36, 52 20 Q 34 18, 28 36 Z" fill="rgba(134,189,126,0.35)"/>
    </g>
  </svg>

  <!-- Watercolor Hero Artworks -->
  <img class="art-img" src="{art_play_uri}" style="left:210px; bottom:112px; width:1360px; height:auto; z-index:8;">
  <img class="art-img" src="{art_stem_uri}" style="left:{W_LEFT - 12}px; bottom:108px; width:424px; height:auto; z-index:8;">
  <img class="art-img" src="{art_learn_uri}" style="left:{W_LEFT + W_MID + 140}px; bottom:114px; width:1180px; height:auto; z-index:8;">

  <!-- Glass 1 Header: PLAY • EXPLORE -->
  <div class="panel-hdr" style="left:0; width:{W_LEFT}px;">
    <div class="eyebrow" style="color:#D96518;">
      <span class="eyebrow-dot" style="background:#F97316;"></span>
      Joy &amp; Curiosity
      <span class="eyebrow-dot" style="background:#0EA5E9;"></span>
    </div>
    <div class="hero-word" style="font-size:132px; margin-top:24px; white-space:nowrap;">
      PLAY<span class="pair-dot"></span>EXPLORE
    </div>
    <div class="accent-rule" style="background:linear-gradient(90deg,#FACC15,#F97316,#0EA5E9); width:128px;"></div>
    <div class="subtitle">Where little hands discover a big, wonderful world</div>
  </div>

  <!-- Glass 2 Center Spine: H&G Logo + GROW + Sunflower Stem -->
  <div class="grow-spine">
    <img class="spine-logo" src="{logo_uri}" alt="Hugs and Giggles">
    <div class="spine-divider"></div>
    <div class="grow-stack">{stacked_grow}</div>
  </div>
  <div class="grow-whisper">A Little Taller Every Day</div>

  <!-- Glass 3 Header: LEARN -->
  <div class="panel-hdr" style="left:{W_LEFT + W_MID}px; width:{W_RIGHT}px;">
    <div class="eyebrow" style="color:#1E824C;">
      <span class="eyebrow-dot" style="background:#16A34A;"></span>
      Minds in Bloom
      <span class="eyebrow-dot" style="background:#16A34A;"></span>
    </div>
    <div class="hero-word" style="font-size:132px; margin-top:24px;">LEARN</div>
    <div class="accent-rule" style="background:linear-gradient(90deg,#0EA5E9,#16A34A); width:110px;"></div>
    <div class="subtitle">Growing curious, kind &amp; confident</div>
  </div>

  <!-- Subtle minimal motto balanced on left & right bottom edges -->
  <div class="footer-line" style="left:88px; font-size:21px; color:#536B8E;">
    <span>Play &bull; Learn &bull; Explore &bull; Grow</span>
  </div>
  <div class="footer-line" style="right:88px; font-size:21px; color:#536B8E;">
    <span>Hugs and Giggles</span>
  </div>

  {grain_svg()}
  {seams_overlay(show_seams)}
</div>
</body></html>"""


def build_comparison_board(browser: str, opt_a_path: Path, opt_b_path: Path, out_path: Path) -> None:
    """Stacked architectural comparison board with exact 46 | 10 | 37 dimension bars."""
    bw, bh = 2400, 2760
    a_uri = b64_uri(opt_a_path)
    b_uri = b64_uri(opt_b_path)
    html_str = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {bw}px; height: {bh}px; overflow: hidden;
    background: #F4EFE3;
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
    color: #0D2B6B;
    padding: 58px 72px;
  }}
  .top-bar {{
    display: flex; align-items: flex-end; justify-content: space-between;
    margin-bottom: 38px;
    padding-bottom: 24px;
    border-bottom: 2px solid rgba(13,43,107,0.12);
  }}
  .title {{ font-size: 46px; font-weight: 800; letter-spacing: -0.02em; }}
  .sub {{ font-size: 22px; font-weight: 500; color: #4A6084; margin-top: 8px; }}
  .spec-pill {{
    background: #0D2B6B; color: #fff;
    padding: 14px 26px; border-radius: 999px;
    font-size: 20px; font-weight: 700; letter-spacing: 0.04em;
  }}
  .card {{
    background: #FFFFFF;
    border-radius: 26px;
    padding: 34px 40px 36px;
    margin-bottom: 42px;
    box-shadow: 0 18px 46px rgba(13,43,107,0.08);
    border: 1.5px solid rgba(13,43,107,0.07);
  }}
  .card-hdr {{
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 20px;
  }}
  .badge {{
    display: inline-block; padding: 8px 18px; border-radius: 999px;
    font-size: 16px; font-weight: 800; letter-spacing: 0.1em; text-transform: uppercase;
    margin-right: 16px; vertical-align: middle;
  }}
  .card-title {{ font-size: 32px; font-weight: 800; vertical-align: middle; }}
  .card-note {{ font-size: 20px; font-weight: 500; color: #4A6084; }}
  .dim-bar {{
    display: flex; width: 100%; height: 34px; margin-bottom: 8px;
    font-size: 16px; font-weight: 700; color: #3D5275; letter-spacing: 0.05em;
  }}
  .dim-seg {{
    display: flex; align-items: center; justify-content: center;
    border-bottom: 2px solid #94A3B8;
    border-left: 1.5px solid #94A3B8;
    border-right: 1.5px solid #94A3B8;
    margin: 0 -0.75px;
    background: #F8FAFC;
  }}
  .img-wrap {{
    position: relative;
    width: 100%;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 6px 24px rgba(13,43,107,0.10);
    border: 1.5px solid rgba(13,43,107,0.14);
  }}
  .img-wrap img {{ width: 100%; height: auto; display: block; }}
  .glass-seam {{
    position: absolute; top: 0; bottom: 0; width: 0;
    border-left: 2px dashed rgba(13,43,107,0.34);
  }}
  .card-footer {{
    display: flex; gap: 36px; margin-top: 22px; font-size: 20px; color: #334155; font-weight: 500;
  }}
  .card-footer strong {{ color: #0D2B6B; font-weight: 700; }}
</style></head>
<body>
  <div class="top-bar">
    <div>
      <div class="title">Hugs and Giggles — Office Glass Wall Concepts</div>
      <div class="sub">Warm Editorial Watercolor &bull; Edge-to-Edge Touching &bull; Exact 46 : 10 : 37 Ratio (Single-Side Print)</div>
    </div>
    <div class="spec-pill">TOTAL: 93&Prime; &times; 43&Prime; (7.75 &times; 3.58 ft)</div>
  </div>

  <!-- OPTION A -->
  <div class="card">
    <div class="card-hdr">
      <div>
        <span class="badge" style="background:#FFF0E5;color:#D96518;">Option A</span>
        <span class="card-title">PLAY &nbsp;|&nbsp; EXPLORE &nbsp;|&nbsp; LEARN</span>
      </div>
      <div class="card-note">Exact 3-word concept &bull; Hot-air balloon vertical center hero</div>
    </div>
    <div class="dim-bar">
      <div class="dim-seg" style="width:49.462%;">46&Prime; &times; 43&Prime; &nbsp;(Left)</div>
      <div class="dim-seg" style="width:10.753%;background:#FFF7ED;color:#C2410C;">10&Prime;</div>
      <div class="dim-seg" style="width:39.785%;">37&Prime; &times; 43&Prime; &nbsp;(Right)</div>
    </div>
    <div class="img-wrap">
      <img src="{a_uri}">
      <div class="glass-seam" style="left:49.462%;"></div>
      <div class="glass-seam" style="left:60.215%;"></div>
    </div>
    <div class="card-footer">
      <div><strong>Why pick A:</strong> Exact <em>Play &rarr; Explore &rarr; Learn</em> story sequence</div>
      <div><strong>10&Prime; strip:</strong> Vertical stacked <em>EXPLORE</em> + rising hot-air balloon &amp; spyglass</div>
      <div><strong>Branding:</strong> Small H&amp;G logo tucked quietly at bottom-right</div>
    </div>
  </div>

  <!-- OPTION B -->
  <div class="card" style="margin-bottom:0;">
    <div class="card-hdr">
      <div>
        <span class="badge" style="background:#E8F7EE;color:#1E7A48;">Option B</span>
        <span class="card-title">PLAY &bull; EXPLORE &nbsp;|&nbsp; GROW &nbsp;|&nbsp; LEARN</span>
      </div>
      <div class="card-note">Full H&amp;G Motto &bull; Botanical sunflower growth spine</div>
    </div>
    <div class="dim-bar">
      <div class="dim-seg" style="width:49.462%;">46&Prime; &times; 43&Prime; &nbsp;(Left)</div>
      <div class="dim-seg" style="width:10.753%;background:#F0FDF4;color:#166534;">10&Prime;</div>
      <div class="dim-seg" style="width:39.785%;">37&Prime; &times; 43&Prime; &nbsp;(Right)</div>
    </div>
    <div class="img-wrap">
      <img src="{b_uri}">
      <div class="glass-seam" style="left:49.462%;"></div>
      <div class="glass-seam" style="left:60.215%;"></div>
    </div>
    <div class="card-footer">
      <div><strong>Why pick B:</strong> Architectural symmetry between wide 46&Prime; &amp; 37&Prime; glasses</div>
      <div><strong>10&Prime; strip:</strong> H&amp;G Logo + vertical <em>GROW</em> + blooming sunflower vine</div>
      <div><strong>Bonus:</strong> Uses all 4 official motto words seamlessly</div>
    </div>
  </div>
</body></html>"""
    render_html_to_jpg(browser, html_str, out_path, bw, bh)


def write_open_previews_html() -> None:
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Hugs and Giggles — Office Glass Wall Previews (46 | 10 | 37 x 43 in)</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
    background: #F4EFE3; color: #0D2B6B;
    padding: 36px 40px 60px; max-width: 1480px; margin: 0 auto;
  }
  header {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px;
    padding-bottom: 20px; border-bottom: 2px solid rgba(13,43,107,0.12); margin-bottom: 28px;
  }
  h1 { font-size: 28px; font-weight: 800; }
  .sub { font-size: 14px; color: #4A6084; margin-top: 4px; }
  .toggle-btn {
    background: #0D2B6B; color: #fff; border: none; padding: 12px 20px;
    border-radius: 999px; font-weight: 700; font-size: 14px; cursor: pointer;
    box-shadow: 0 4px 12px rgba(13,43,107,0.18);
  }
  .toggle-btn.off { background: #fff; color: #0D2B6B; border: 2px solid #0D2B6B; }
  .card {
    background: #fff; border-radius: 18px; padding: 24px 26px; margin-bottom: 28px;
    box-shadow: 0 12px 32px rgba(13,43,107,0.07);
  }
  .card h2 { font-size: 20px; font-weight: 800; margin-bottom: 4px; }
  .card p { font-size: 14px; color: #4A6084; margin-bottom: 14px; }
  .dims { display: flex; font-size: 12px; font-weight: 700; color: #475569; margin-bottom: 4px; }
  .dims div { text-align: center; background: #F8FAFC; border: 1px solid #CBD5E1; padding: 4px 0; }
  img { width: 100%; height: auto; border-radius: 8px; border: 1px solid rgba(13,43,107,0.14); display: block; }
  .links { margin-top: 10px; font-size: 13px; }
  .links a { color: #D96518; font-weight: 600; text-decoration: none; margin-right: 18px; }
  .links a:hover { text-decoration: underline; }
</style>
</head>
<body>
  <header>
    <div>
      <h1>Hugs and Giggles — Office Glass Wall Previews</h1>
      <div class="sub">Left &rarr; Right: <b>46&Prime; | 10&Prime; | 37&Prime;</b> &times; 43&Prime; tall (Total 93&Prime; &times; 43&Prime;) &bull; Edge-to-Edge Touching &bull; Warm Editorial Watercolor</div>
    </div>
    <button id="seamToggle" class="toggle-btn" onclick="toggleSeams()">Showing Glass Seam Guides (Click for Clean View)</button>
  </header>

  <div class="card">
    <h2>Option A — PLAY | EXPLORE | LEARN</h2>
    <p>Exact 3-word concept with vertical stacked <b>EXPLORE</b> + rising hot-air balloon &amp; spyglass in the 10&Prime; middle strip.</p>
    <div class="dims">
      <div style="width:49.462%">46&Prime; &times; 43&Prime;</div>
      <div style="width:10.753%;background:#FFF7ED;color:#C2410C">10&Prime;</div>
      <div style="width:39.785%">37&Prime; &times; 43&Prime;</div>
    </div>
    <img id="imgA" src="Option_A_PLAY_EXPLORE_LEARN_WITH_SEAMS.jpg" alt="Option A">
    <div class="links">
      <a href="Option_A_PLAY_EXPLORE_LEARN_PREVIEW.jpg" target="_blank">Open Clean Full-Res JPG</a>
      <a href="Option_A_PLAY_EXPLORE_LEARN_WITH_SEAMS.jpg" target="_blank">Open With Seam Guides</a>
    </div>
  </div>

  <div class="card">
    <h2>Option B — PLAY &bull; EXPLORE | GROW | LEARN</h2>
    <p>Balanced 2-wide + botanical spine layout featuring H&amp;G logo + vertical <b>GROW</b> + blooming sunflower stem in the 10&Prime; middle strip.</p>
    <div class="dims">
      <div style="width:49.462%">46&Prime; &times; 43&Prime;</div>
      <div style="width:10.753%;background:#F0FDF4;color:#166534">10&Prime;</div>
      <div style="width:39.785%">37&Prime; &times; 43&Prime;</div>
    </div>
    <img id="imgB" src="Option_B_PLAY_EXPLORE_GROW_LEARN_WITH_SEAMS.jpg" alt="Option B">
    <div class="links">
      <a href="Option_B_PLAY_EXPLORE_GROW_LEARN_PREVIEW.jpg" target="_blank">Open Clean Full-Res JPG</a>
      <a href="Option_B_PLAY_EXPLORE_GROW_LEARN_WITH_SEAMS.jpg" target="_blank">Open With Seam Guides</a>
    </div>
  </div>

  <div class="card">
    <h2>Comparison Board (Single Shareable Image)</h2>
    <p>Both options stacked with exact architectural dimensions for easy WhatsApp sharing &amp; quick approval.</p>
    <img src="BOTH_OPTIONS_COMPARISON_BOARD.jpg" alt="Comparison Board">
  </div>

<script>
  let show = true;
  function toggleSeams() {
    show = !show;
    document.getElementById('imgA').src = show ? 'Option_A_PLAY_EXPLORE_LEARN_WITH_SEAMS.jpg' : 'Option_A_PLAY_EXPLORE_LEARN_PREVIEW.jpg';
    document.getElementById('imgB').src = show ? 'Option_B_PLAY_EXPLORE_GROW_LEARN_WITH_SEAMS.jpg' : 'Option_B_PLAY_EXPLORE_GROW_LEARN_PREVIEW.jpg';
    const btn = document.getElementById('seamToggle');
    btn.textContent = show ? 'Showing Glass Seam Guides (Click for Clean View)' : 'Showing Clean Seamless View (Click for Seams)';
    btn.classList.toggle('off', !show);
  }
</script>
</body></html>"""
    (PREVIEWS_DIR / "OPEN_PREVIEWS.html").write_text(html_content, encoding="utf-8")


def main() -> None:
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    print("Preparing seamless feathered watercolors...")
    play_png, play_sz = prepare_seamless_art("art_play_world.jpg", "art_play_world_clean.png", 0.03)
    bal_png, bal_sz = prepare_seamless_art("art_explore_balloon.jpg", "art_explore_balloon_clean.png", 0.025)
    stem_png, stem_sz = prepare_seamless_art("art_grow_stem.jpg", "art_grow_stem_clean.png", 0.025)
    learn_png, learn_sz = prepare_seamless_art("art_learn_world.jpg", "art_learn_world_clean.png", 0.03)
    print(f"  play: {play_sz}, balloon: {bal_sz}, stem: {stem_sz}, learn: {learn_sz}")

    play_uri = b64_uri(play_png)
    bal_uri = b64_uri(bal_png)
    stem_uri = b64_uri(stem_png)
    learn_uri = b64_uri(learn_png)
    logo_uri = b64_uri(LOGO_PATH)

    opt_a_clean = PREVIEWS_DIR / "Option_A_PLAY_EXPLORE_LEARN_PREVIEW.jpg"
    opt_a_seams = PREVIEWS_DIR / "Option_A_PLAY_EXPLORE_LEARN_WITH_SEAMS.jpg"
    opt_b_clean = PREVIEWS_DIR / "Option_B_PLAY_EXPLORE_GROW_LEARN_PREVIEW.jpg"
    opt_b_seams = PREVIEWS_DIR / "Option_B_PLAY_EXPLORE_GROW_LEARN_WITH_SEAMS.jpg"
    comp_board = PREVIEWS_DIR / "BOTH_OPTIONS_COMPARISON_BOARD.jpg"

    print("Rendering Option A (clean + seams)...")
    render_html_to_jpg(browser, build_option_a_html(play_uri, bal_uri, learn_uri, logo_uri, False), opt_a_clean, CW, CH)
    render_html_to_jpg(browser, build_option_a_html(play_uri, bal_uri, learn_uri, logo_uri, True), opt_a_seams, CW, CH)

    print("Rendering Option B (clean + seams)...")
    render_html_to_jpg(browser, build_option_b_html(play_uri, stem_uri, learn_uri, logo_uri, False), opt_b_clean, CW, CH)
    render_html_to_jpg(browser, build_option_b_html(play_uri, stem_uri, learn_uri, logo_uri, True), opt_b_seams, CW, CH)

    print("Rendering Comparison Board...")
    build_comparison_board(browser, opt_a_clean, opt_b_clean, comp_board)

    write_open_previews_html()
    print("ALL DONE!")


if __name__ == "__main__":
    main()

"""Generate Round 2 low-resolution preview mockups for ALL 7 new
Hugs and Giggles Main Front Glass Door Vinyl Themes (2 × 3×7 ft, inward opening)
across ALL 4 distinct styles:
  - Style A: Bold Modern Color-Block Pastel
  - Style B: Layered Paper-Cut / Rich Mural
  - Style C: Premium Academy / Minimalist Chic
  - Style D: Soft Brand-Color Pastel

Outputs in Designing/Front_Glass_Doors_3x7ft/round2_previews/:
  - Opt1_HugsGiggles_Joy_StyleD_PREVIEW.jpg
  - Opt2_HugsGiggles_Wisdom_StyleA_PREVIEW.jpg
  - Opt3_HugsGiggles_OneWord_StyleC_PREVIEW.jpg
  - Opt4_Complete_HUGS_AND_GIGGLES_StyleB_PREVIEW.jpg
  - Opt5_Tree_Of_Wisdom_StyleB_PREVIEW.jpg
  - Opt6_WISDOM_LEARN_StyleA_PREVIEW.jpg
  - Opt7_Keys_To_Wisdom_StyleC_PREVIEW.jpg
  - ALL_7_ROUND2_COMPARISON.jpg
And updates Designing/Front_Glass_Doors_3x7ft/OPEN_PREVIEWS.html
"""

import base64
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "round2_previews"
WORKSPACE = BASE_DIR.parent.parent

LOGO_PATH = WORKSPACE / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"
BOY_PATH = WORKSPACE / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_boy_clean.png"
GIRL_PATH = WORKSPACE / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_girl_clean.png"
INTER_FONT = Path(r"C:\Users\Dell\AppData\Local\Microsoft\Windows\Fonts\Inter-VariableFont_opsz,wght.ttf")

CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def find_browser() -> str:
    for p in CHROME_PATHS:
        if Path(p).exists():
            return p
    raise FileNotFoundError("Chrome/Edge not found.")


def b64_uri(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "ttf": "font/ttf"}[ext]
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


# ── Compact crisp Lucide-style SVG icons (currentColor stroke) ──
ICONS = {
    "bulb": '<path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.2 1 2v.3h6v-.3c0-.8.4-1.5 1-2A7 7 0 0 0 12 2z"/>',
    "heart": '<path d="M12 20.5s-7.5-4.7-9.2-9C1.5 8 3.6 4.5 7 4.5c2 0 3.7 1.1 5 2.9 1.3-1.8 3-2.9 5-2.9 3.4 0 5.5 3.5 4.2 7-1.7 4.3-9.2 9-9.2 9z"/>',
    "book": '<path d="M2 5.5A2.5 2.5 0 0 1 4.5 3H12v17H4.5A2.5 2.5 0 0 0 2 22.5V5.5zM22 5.5A2.5 2.5 0 0 0 19.5 3H12v17h7.5a2.5 2.5 0 0 1 2.5 2.5V5.5z"/>',
    "compass": '<circle cx="12" cy="12" r="9"/><polygon points="15.5,8.5 13.5,13.5 8.5,15.5 10.5,10.5"/>',
    "star": '<polygon points="12,2.5 14.9,8.7 21.7,9.5 16.7,14.2 18,21 12,17.7 6,21 7.3,14.2 2.3,9.5 9.1,8.7"/>',
    "sprout": '<path d="M12 21V11M12 14c-4.5 0-7-3-7-7 4 0 7 2.5 7 7zM12 12c4.5 0 7-3 7-7-4 0-7 2.5-7 7z"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "hand": '<path d="M18 11V6a1.5 1.5 0 0 0-3 0v4M15 10V4a1.5 1.5 0 0 0-3 0v6M12 10V5a1.5 1.5 0 0 0-3 0v7M9 12V8a1.5 1.5 0 0 0-3 0v6a6 6 0 0 0 12 0v-3a1.5 1.5 0 0 0-3 0"/>',
    "shield": '<path d="M12 2.5 4.5 6v5.5c0 4.9 3.2 9.1 7.5 10.5 4.3-1.4 7.5-5.6 7.5-10.5V6L12 2.5z"/><path d="m9 12.2 2 2 4-4"/>',
    "spark": '<path d="M12 2v4M12 18v4M4.9 4.9l2.8 2.8M16.3 16.3l2.8 2.8M2 12h4M18 12h4M4.9 19.1l2.8-2.8M16.3 7.7l2.8-2.8"/>',
    "eye": '<path d="M2 12s3.8-6.5 10-6.5S22 12 22 12s-3.8 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="2.8"/>',
    "ear": '<path d="M7 10a5 5 0 0 1 10 0c0 3.2-2.2 4.3-3.2 6-.7 1.2-1 2.8-2.5 3.3-1.4.4-2.8-.4-2.8-2"/><path d="M10.5 10a2 2 0 0 1 3.7-1"/>',
    "chat": '<path d="M21 12a8 8 0 0 1-11.8 7L4 20.5 5.4 16A8 8 0 1 1 21 12z"/>',
    "award": '<circle cx="12" cy="9" r="6"/><path d="m8.8 14.2-1.3 7 4.5-2.6 4.5 2.6-1.3-7"/>',
    "key": '<circle cx="8" cy="15" r="4.5"/><path d="m11.3 11.7 8.7-8.7M16.5 6.5l3 3M19 4l2.2 2.2"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "brush": '<path d="M18.5 2.5a2.8 2.8 0 0 1 4 4L11 18l-5 1.5L7.5 14 18.5 2.5z"/><path d="m16 5 3 3"/>',
}


def icon(name: str, color: str, size: int = 24, sw: float = 2.1) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" '
        f'style="flex-shrink:0;">{ICONS[name]}</svg>'
    )


def build_door_shell(
    *,
    font_uri: str,
    title: str,
    subtitle: str,
    style_tag: str,
    style_color: str,
    bg_layer_html: str,
    left_html: str,
    right_html: str,
    center_overlay_html: str = "",
    push_css: str = "background:rgba(255,255,255,0.88);color:#2F4568;border:1.5px solid rgba(13,43,107,0.18);",
) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  @font-face {{
    font-family: 'Inter';
    src: url('{font_uri}') format('truetype');
    font-weight: 100 900;
    font-style: normal;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1360px; height: 1580px; overflow: hidden;
    font-family: 'Inter', sans-serif;
    background: #F1EFEA; color: #0D2B6B;
  }}
  .sheet {{
    width: 1360px; height: 1580px; padding: 24px 66px 20px;
    display: flex; flex-direction: column; align-items: center;
    background:
      radial-gradient(circle at 10% 10%, rgba(255,248,238,0.9), transparent 42%),
      radial-gradient(circle at 90% 90%, rgba(228,242,250,0.85), transparent 42%),
      #F1EFEA;
  }}
  .top-header {{
    width: 1228px; display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;
  }}
  .hdr-title {{ font-size: 26px; font-weight: 850; color: #0D2B6B; letter-spacing: -0.02em; }}
  .hdr-sub {{ font-size: 13.8px; font-weight: 500; color: #5A6A80; margin-top: 3px; }}
  .hdr-pill {{
    font-size: 12px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase;
    padding: 8px 16px; border-radius: 999px; background: #FFF; color: {style_color};
    border: 1.5px solid {style_color}44; box-shadow: 0 3px 10px rgba(13,43,107,0.06);
    white-space: nowrap;
  }}
  .door-frame {{
    position: relative; width: 1228px; height: 1424px; padding: 12px; border-radius: 10px;
    background: linear-gradient(145deg, #D9DDE2, #C4CBD3 55%, #B6BEC8);
    box-shadow: 0 22px 52px rgba(24,39,68,0.20), 0 4px 12px rgba(24,39,68,0.10);
  }}
  .door-viewport {{
    position: relative; width: 1204px; height: 1400px; overflow: hidden; border-radius: 4px; background: #FFFDF9;
  }}
  .bg-layer {{ position: absolute; inset: 0; width: 1204px; height: 1400px; }}
  .panels {{ position: relative; z-index: 12; display: flex; width: 1204px; height: 1400px; }}
  .door-panel {{
    position: relative; width: 595px; height: 1400px;
    padding: 46px 40px 36px; display: flex; flex-direction: column; align-items: center;
  }}
  .door-spacer {{ width: 14px; height: 1400px; flex-shrink: 0; }}
  .center-overlay {{ position: absolute; inset: 0; pointer-events: none; z-index: 22; }}
  .center-seam {{
    position: absolute; top: 0; bottom: 0; left: 50%; width: 14px; transform: translateX(-50%);
    background: linear-gradient(90deg, rgba(155,166,180,0.92), rgba(235,239,244,0.96) 46%, rgba(140,152,166,0.94));
    box-shadow: 0 0 8px rgba(0,0,0,0.18); z-index: 32;
  }}
  .glass-sheen {{
    position: absolute; inset: 0; pointer-events: none; z-index: 28;
    background: linear-gradient(115deg, rgba(255,255,255,0.18) 0%, transparent 28%, transparent 66%, rgba(255,255,255,0.12) 82%, transparent 96%);
  }}
  .handle-left, .handle-right {{
    position: absolute; top: 682px; width: 13px; height: 162px; border-radius: 7px;
    background: linear-gradient(90deg, rgba(208,214,222,0.52), rgba(255,255,255,0.78) 45%, rgba(155,164,176,0.52));
    border: 1px dashed rgba(82,96,118,0.44); box-shadow: 2px 4px 10px rgba(0,0,0,0.12); z-index: 36;
  }}
  .handle-left {{ left: 548px; }}
  .handle-right {{ right: 548px; }}
  .push-left, .push-right {{
    position: absolute; top: 862px; font-size: 11.5px; font-weight: 800; letter-spacing: 0.22em;
    padding: 6px 14px; border-radius: 999px; {push_css} z-index: 34; backdrop-filter: blur(4px);
  }}
  .push-left {{ left: 514px; }}
  .push-right {{ right: 514px; }}
  .mascot {{ display: block; filter: drop-shadow(0 10px 18px rgba(24,42,74,0.14)); }}
  .logo {{ display: block; filter: drop-shadow(0 5px 12px rgba(13,43,107,0.08)); }}
  .motto {{ font-size: 16.5px; font-weight: 800; letter-spacing: 0.05em; color: #0D2B6B; }}
  .motto .dot {{ color: #E87D36; margin: 0 6px; }}
  .footer-bar {{
    width: 1228px; margin-top: 12px; display: flex; justify-content: space-between; align-items: center;
    font-size: 12.5px; font-weight: 600; color: #66758B; letter-spacing: 0.03em;
  }}
  .footer-mid {{ font-size: 12px; font-weight: 500; color: #7E8B9E; letter-spacing: 0; }}
</style>
</head>
<body>
<div class="sheet">
  <div class="top-header">
    <div>
      <div class="hdr-title">{title}</div>
      <div class="hdr-sub">{subtitle}</div>
    </div>
    <div class="hdr-pill">{style_tag}</div>
  </div>
  <div class="door-frame">
    <div class="door-viewport">
      <div class="bg-layer">{bg_layer_html}</div>
      <div class="panels">
        <div class="door-panel">{left_html}</div>
        <div class="door-spacer"></div>
        <div class="door-panel">{right_html}</div>
      </div>
      <div class="center-overlay">{center_overlay_html}</div>
      <div class="glass-sheen"></div>
      <div class="center-seam"></div>
      <div class="handle-left"></div>
      <div class="handle-right"></div>
      <div class="push-left">PUSH</div>
      <div class="push-right">PUSH</div>
    </div>
  </div>
  <div class="footer-bar">
    <span>← LEFT DOOR (3 × 7 ft • Opens Inward)</span>
    <span class="footer-mid">OUTSIDE VIEW (PUSH) &nbsp;•&nbsp; Inside Print = PULL &nbsp;•&nbsp; Dotted bars = Handle guide (not printed)</span>
    <span>RIGHT DOOR (3 × 7 ft • Opens Inward) →</span>
  </div>
</div>
</body>
</html>"""


def render_jpg(browser: str, html: str, out_jpg: Path, w: int = 1360, h: int = 1580):
    with tempfile.TemporaryDirectory() as tmp:
        hp = Path(tmp) / "p.html"
        pp = Path(tmp) / "s.png"
        hp.write_text(html, encoding="utf-8")
        cmd = [
            browser, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
            f"--window-size={w},{h}", "--force-device-scale-factor=1",
            "--virtual-time-budget=5000", f"--screenshot={pp}", hp.as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        im = Image.open(pp).convert("RGB")
        if im.size != (w, h):
            im = im.crop((0, 0, min(w, im.width), min(h, im.height)))
        im.save(out_jpg, "JPEG", quality=88, optimize=True)
        print(f"Saved {out_jpg.name} ({out_jpg.stat().st_size // 1024} KB)")


def build_opt1_html(font_uri, logo_uri, boy_uri, girl_uri):
    """OPT 1: HUGS & GIGGLES — Joy & Heart Values | STYLE D: Soft Brand-Color Pastel."""
    bg = """
    <svg viewBox="0 0 1204 1400" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;">
      <rect width="1204" height="1400" fill="#FFFDF7"/>
      <!-- Soft pastel brand washes -->
      <path d="M0,0 L595,0 L595,1400 L0,1400 Z" fill="#F2F7FD"/>
      <path d="M609,0 L1204,0 L1204,1400 L609,1400 Z" fill="#FFF7EE"/>
      <!-- Joyful soft geometric corner ribbons in H&G pastel brand palette -->
      <circle cx="0" cy="0" r="245" fill="#FFE7CC" opacity="0.72"/>
      <circle cx="1204" cy="0" r="245" fill="#D5ECFA" opacity="0.78"/>
      <path d="M0,1080 Q280,1020 595,1120 L595,1400 L0,1400 Z" fill="#DFF3E4"/>
      <path d="M609,1120 Q920,1020 1204,1080 L1204,1400 L609,1400 Z" fill="#FFF0C6"/>
      <path d="M0,1190 Q320,1140 595,1225 L595,1400 L0,1400 Z" fill="#CBEBD4" opacity="0.65"/>
      <path d="M609,1225 Q880,1140 1204,1190 L1204,1400 L609,1400 Z" fill="#FFE3A3" opacity="0.65"/>
      <!-- Subtle confetti dots -->
      <circle cx="72" cy="310" r="10" fill="#FDBA74" opacity="0.45"/>
      <circle cx="525" cy="240" r="8" fill="#7DD3FC" opacity="0.55"/>
      <circle cx="672" cy="215" r="9" fill="#FDE047" opacity="0.65"/>
      <circle cx="1132" cy="355" r="11" fill="#86EFAC" opacity="0.52"/>
      <circle cx="62" cy="880" r="14" fill="#93C5FD" opacity="0.40"/>
      <circle cx="1142" cy="915" r="14" fill="#FDBA74" opacity="0.42"/>
      <rect x="44" y="42" width="510" height="1316" rx="34" fill="none" stroke="#0D2B6B" stroke-opacity="0.06" stroke-width="2"/>
      <rect x="650" y="42" width="510" height="1316" rx="34" fill="none" stroke="#F97316" stroke-opacity="0.08" stroke-width="2"/>
    </svg>"""

    hugs_rows = [
        ("H", "Happy Hearts", "Warm smiles every morning", "#F97316", "#FFF0E2"),
        ("U", "Unique Little Minds", "Celebrated as they are", "#0EA5E9", "#E5F5FD"),
        ("G", "Growing Together", "Friends, teachers & parents", "#16A34A", "#E6F7EC"),
        ("S", "Safe & Supportive Space", "Care, trust & comfort", "#0D2B6B", "#E6ECF7"),
    ]
    left_rows_html = "".join(
        f"""<div style="display:flex;align-items:center;gap:16px;width:458px;padding:15px 18px;border-radius:22px;background:#FFFFFF;box-shadow:0 6px 18px rgba(13,43,107,0.06);border:2px solid {bgc};">
          <div style="width:68px;height:68px;border-radius:18px;background:{bgc};color:{col};display:flex;align-items:center;justify-content:center;font-size:42px;font-weight:900;flex-shrink:0;">{ltr}</div>
          <div style="text-align:left;">
            <div style="font-size:24px;font-weight:850;color:#0D2B6B;line-height:1.15;">{word}</div>
            <div style="font-size:14.5px;font-weight:500;color:#586A82;margin-top:3px;">{sub}</div>
          </div>
        </div>"""
        for ltr, word, sub, col, bgc in hugs_rows
    )

    giggles_rows = [
        ("G", "Great Beginnings", "#16A34A", "#E6F7EC"),
        ("I", "Imagination Unleashed", "#0EA5E9", "#E5F5FD"),
        ("G", "Gentle Guidance", "#F59E0B", "#FEF6DB"),
        ("G", "Good Habits & Values", "#F97316", "#FFF0E2"),
        ("L", "Learning Through Play", "#0D2B6B", "#E6ECF7"),
        ("E", "Exploring Every Day", "#16A34A", "#E6F7EC"),
        ("S", "Smiling, Confident Kids", "#F97316", "#FFF0E2"),
    ]
    right_rows_html = "".join(
        f"""<div style="display:flex;align-items:center;gap:14px;width:458px;padding:10px 16px;border-radius:18px;background:#FFFFFF;box-shadow:0 4px 14px rgba(13,43,107,0.05);border:1.8px solid {bgc};">
          <div style="width:52px;height:52px;border-radius:14px;background:{bgc};color:{col};display:flex;align-items:center;justify-content:center;font-size:32px;font-weight:900;flex-shrink:0;">{ltr}</div>
          <div style="font-size:22px;font-weight:800;color:#0D2B6B;text-align:left;line-height:1.15;">{word}</div>
        </div>"""
        for ltr, word, col, bgc in giggles_rows
    )

    left_html = f"""
      <div style="margin-top:26px;align-self:center;margin-right:22px;">
        <img class="logo" src="{logo_uri}" style="width:356px;" alt="Logo">
      </div>
      <div style="margin-top:44px;margin-right:22px;padding:8px 22px;border-radius:999px;background:#0D2B6B;color:#FFF;font-size:13.5px;font-weight:800;letter-spacing:0.20em;">
        WHAT <span style="color:#FACC15;">HUGS</span> STANDS FOR
      </div>
      <div style="margin-top:28px;margin-right:24px;display:flex;flex-direction:column;gap:18px;">
        {left_rows_html}
      </div>
      <div style="margin-top:auto;margin-bottom:24px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot" src="{boy_uri}" style="width:276px;margin-bottom:16px;" alt="Boy">
        <div style="padding:8px 20px;border-radius:999px;background:rgba(255,255,255,0.88);font-size:15px;font-weight:800;color:#1D5935;">
          Every Hug Builds Confidence
        </div>
      </div>
    """
    right_html = f"""
      <div style="margin-top:116px;margin-left:22px;padding:8px 22px;border-radius:999px;background:#F97316;color:#FFF;font-size:13.5px;font-weight:800;letter-spacing:0.20em;">
        AND <span style="color:#FEF08A;">GIGGLES</span> STANDS FOR
      </div>
      <div style="margin-top:26px;margin-left:24px;display:flex;flex-direction:column;gap:13px;">
        {right_rows_html}
      </div>
      <div style="margin-top:auto;margin-bottom:24px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot" src="{girl_uri}" style="width:268px;margin-bottom:16px;" alt="Girl">
        <div style="padding:9px 22px;border-radius:999px;background:rgba(255,255,255,0.92);box-shadow:0 4px 12px rgba(13,43,107,0.06);">
          <span class="motto">Play<span class="dot">•</span>Learn<span class="dot">•</span>Explore<span class="dot">•</span>Grow</span>
        </div>
      </div>
    """
    bridge = ""
    return build_door_shell(
        font_uri=font_uri,
        title="Option 1 — HUGS & GIGGLES Full Form (Joy & Heart Values)",
        subtitle="Warm joyful acrostic in soft pastel tints of H&G’s own Navy, Orange, Yellow, Green & Sky Blue",
        style_tag="STYLE D • SOFT BRAND PASTEL",
        style_color="#EA580C",
        bg_layer_html=bg,
        left_html=left_html,
        right_html=right_html,
        center_overlay_html=bridge,
    )


def build_opt2_html(font_uri, logo_uri, boy_uri, girl_uri):
    """OPT 2: HUGS & GIGGLES — Wisdom & Knowledge Focus | STYLE A: Bold Modern Color-Block Pastel."""
    bg = """
    <svg viewBox="0 0 1204 1400" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;">
      <rect width="1204" height="1400" fill="#FAF8F4"/>
      <!-- Bold architectural pastel color blocks -->
      <rect x="0" y="0" width="595" height="225" fill="#DCECF5"/>
      <rect x="609" y="0" width="595" height="225" fill="#FBE6D4"/>
      <rect x="0" y="1068" width="595" height="332" fill="#E4F0E5"/>
      <rect x="609" y="1068" width="595" height="332" fill="#EEE7F6"/>
      <!-- Subtle angled geometric shapes -->
      <polygon points="0,225 595,180 595,225" fill="#FAF8F4"/>
      <polygon points="609,180 1204,225 609,225" fill="#FAF8F4"/>
      <circle cx="520" cy="90" r="95" fill="#FFF" opacity="0.34"/>
      <circle cx="684" cy="110" r="85" fill="#FFF" opacity="0.34"/>
      <!-- Clean subtle accent stripe along far outer edges -->
      <rect x="0" y="225" width="16" height="843" fill="#B9DAEC"/>
      <rect x="1188" y="225" width="16" height="843" fill="#F6CCA8"/>
    </svg>"""

    hugs_w = [
        ("H", "Hands-On Discovery", "hand", "#CE6A36", "#FCEAE0"),
        ("U", "Understanding with Love", "heart", "#2B7A9E", "#E1F2FA"),
        ("G", "Guiding Young Thinkers", "compass", "#497E58", "#E3F2E7"),
        ("S", "Strong Foundations", "shield", "#6C5696", "#EFE9F8"),
    ]
    left_blocks = "".join(
        f"""<div style="display:flex;align-items:center;width:468px;height:132px;border-radius:18px;overflow:hidden;background:{bgc};box-shadow:0 5px 14px rgba(13,43,107,0.05);">
          <div style="width:108px;height:132px;background:{col};color:#FFF;display:flex;align-items:center;justify-content:center;font-size:74px;font-weight:900;flex-shrink:0;">{ltr}</div>
          <div style="flex:1;padding:0 18px;display:flex;align-items:center;justify-content:space-between;gap:10px;">
            <div style="font-size:24px;font-weight:850;color:#0D2B6B;line-height:1.18;text-align:left;">{word}</div>
            <div style="width:42px;height:42px;border-radius:12px;background:rgba(255,255,255,0.75);display:flex;align-items:center;justify-content:center;flex-shrink:0;">{icon(ic, col, 22, 2.2)}</div>
          </div>
        </div>"""
        for ltr, word, ic, col, bgc in hugs_w
    )

    giggles_w = [
        ("G", "Genius in the Making", "spark", "#B78328", "#FDF3D7"),
        ("I", "Inquiring Minds", "search", "#2B7A9E", "#E1F2FA"),
        ("G", "Growth with Grace", "sprout", "#497E58", "#E3F2E7"),
        ("G", "Grasping New Ideas", "bulb", "#CE6A36", "#FCEAE0"),
        ("L", "Love for Learning", "book", "#0D2B6B", "#E6ECF6"),
        ("E", "Every Child Matters", "heart", "#A85678", "#F9E7EE"),
        ("S", "Spark of Wisdom", "star", "#6C5696", "#EFE9F8"),
    ]
    right_blocks = "".join(
        f"""<div style="display:flex;align-items:center;width:468px;height:82px;border-radius:14px;overflow:hidden;background:{bgc};box-shadow:0 4px 12px rgba(13,43,107,0.04);">
          <div style="width:74px;height:82px;background:{col};color:#FFF;display:flex;align-items:center;justify-content:center;font-size:48px;font-weight:900;flex-shrink:0;">{ltr}</div>
          <div style="flex:1;padding:0 16px;display:flex;align-items:center;justify-content:space-between;gap:8px;">
            <div style="font-size:21.5px;font-weight:820;color:#0D2B6B;line-height:1.15;text-align:left;">{word}</div>
            {icon(ic, col, 21, 2.2)}
          </div>
        </div>"""
        for ltr, word, ic, col, bgc in giggles_w
    )

    left_html = f"""
      <div style="margin-top:12px;margin-right:16px;">
        <img class="logo" src="{logo_uri}" style="width:348px;" alt="Logo">
      </div>
      <div style="margin-top:86px;margin-right:18px;font-size:15px;font-weight:800;letter-spacing:0.22em;color:#2B7A9E;">
        WISDOM &amp; KNOWLEDGE • H–U–G–S
      </div>
      <div style="margin-top:26px;margin-right:22px;display:flex;flex-direction:column;gap:22px;">
        {left_blocks}
      </div>
      <div style="margin-top:auto;margin-bottom:20px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot" src="{boy_uri}" style="width:274px;margin-bottom:14px;" alt="Boy">
        <div style="font-size:15.5px;font-weight:800;color:#3B6647;letter-spacing:0.06em;">CURIOUS MINDS • KIND HEARTS</div>
      </div>
    """
    right_html = f"""
      <div style="margin-top:34px;margin-left:18px;text-align:center;">
        <div style="font-size:13.5px;font-weight:800;letter-spacing:0.22em;color:#B85E2F;">OUR PROMISE</div>
        <div style="font-size:40px;font-weight:900;color:#0D2B6B;letter-spacing:-0.03em;margin-top:6px;">Think. Play. Grow.</div>
      </div>
      <div style="margin-top:82px;margin-left:18px;font-size:15px;font-weight:800;letter-spacing:0.22em;color:#B85E2F;">
        WISDOM &amp; KNOWLEDGE • G–I–G–G–L–E–S
      </div>
      <div style="margin-top:22px;margin-left:22px;display:flex;flex-direction:column;gap:14px;">
        {right_blocks}
      </div>
      <div style="margin-top:auto;margin-bottom:20px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot" src="{girl_uri}" style="width:266px;margin-bottom:14px;" alt="Girl">
        <div style="padding:8px 20px;border-radius:999px;background:rgba(255,255,255,0.85);">
          <span class="motto">Play<span class="dot">•</span>Learn<span class="dot">•</span>Explore<span class="dot">•</span>Grow</span>
        </div>
      </div>
    """
    return build_door_shell(
        font_uri=font_uri,
        title="Option 2 — HUGS & GIGGLES (Wisdom & Knowledge Focus)",
        subtitle="Bold oversized pastel color-block acrostic letters paired with crisp Wisdom & Knowledge line icons",
        style_tag="STYLE A • MODERN COLOR-BLOCK",
        style_color="#2B7A9E",
        bg_layer_html=bg,
        left_html=left_html,
        right_html=right_html,
    )


def build_opt3_html(font_uri, logo_uri, boy_uri, girl_uri):
    """OPT 3: One-Word Classic Values | STYLE C: Premium Academy / Minimalist Chic."""
    bg = """
    <svg viewBox="0 0 1204 1400" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;">
      <rect width="1204" height="1400" fill="#FBF9F4"/>
      <!-- Soft subtle pastel side tint panels -->
      <rect x="0" y="0" width="595" height="1400" fill="#F7F8F5"/>
      <rect x="609" y="0" width="595" height="1400" fill="#FBF8F2"/>
      <!-- Fine Academy Double-Hairline Frames on each door -->
      <rect x="34" y="34" width="527" height="1332" rx="18" fill="none" stroke="#C5B089" stroke-width="2" opacity="0.62"/>
      <rect x="44" y="44" width="507" height="1312" rx="13" fill="none" stroke="#5E7B6D" stroke-width="1" opacity="0.34"/>
      <rect x="643" y="34" width="527" height="1332" rx="18" fill="none" stroke="#C5B089" stroke-width="2" opacity="0.62"/>
      <rect x="653" y="44" width="507" height="1312" rx="13" fill="none" stroke="#C47D55" stroke-width="1" opacity="0.34"/>
      <!-- Delicate frosted sage & champagne corner arcs -->
      <circle cx="595" cy="1400" r="210" fill="#E6EFE9" opacity="0.55"/>
      <circle cx="609" cy="1400" r="210" fill="#F8ECE0" opacity="0.58"/>
    </svg>"""

    left_words = [
        ("H", "Harmony", "#4F7563"),
        ("U", "Understanding", "#2C5E8A"),
        ("G", "Gratitude", "#B57A42"),
        ("S", "Safety", "#14315B"),
    ]
    lw_html = "".join(
        f"""<div style="display:flex;align-items:baseline;gap:22px;width:430px;padding:24px 0;border-bottom:1.5px solid rgba(197,176,137,0.45);">
          <span style="font-size:84px;font-weight:900;color:{col};line-height:0.86;width:72px;text-align:center;flex-shrink:0;">{ltr}</span>
          <span style="font-size:38px;font-weight:700;color:#14315B;letter-spacing:-0.02em;">{word}</span>
        </div>"""
        for ltr, word, col in left_words
    )

    right_words = [
        ("G", "Growth", "#4F7563"),
        ("I", "Imagination", "#2C5E8A"),
        ("G", "Goodness", "#B57A42"),
        ("G", "Gentleness", "#9C6076"),
        ("L", "Laughter", "#C9723F"),
        ("E", "Exploration", "#4F7563"),
        ("S", "Shine", "#14315B"),
    ]
    rw_html = "".join(
        f"""<div style="display:flex;align-items:baseline;gap:18px;width:430px;padding:12.5px 0;border-bottom:1.2px solid rgba(197,176,137,0.40);">
          <span style="font-size:52px;font-weight:900;color:{col};line-height:0.88;width:54px;text-align:center;flex-shrink:0;">{ltr}</span>
          <span style="font-size:31px;font-weight:700;color:#14315B;letter-spacing:-0.02em;">{word}</span>
        </div>"""
        for ltr, word, col in right_words
    )

    left_html = f"""
      <div style="margin-top:42px;margin-right:18px;">
        <img class="logo" src="{logo_uri}" style="width:338px;" alt="Logo">
      </div>
      <div style="margin-top:46px;margin-right:18px;font-size:13.5px;font-weight:800;letter-spacing:0.32em;color:#8D754A;">
        CORE VALUES • H U G S
      </div>
      <div style="margin-top:16px;margin-right:22px;display:flex;flex-direction:column;">
        {lw_html}
      </div>
      <div style="margin-top:auto;margin-bottom:28px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot" src="{boy_uri}" style="width:262px;margin-bottom:14px;" alt="Boy">
        <div style="font-size:13.5px;font-weight:700;letter-spacing:0.22em;color:#5E7B6D;">ROOTED IN LOVE</div>
      </div>
    """
    right_html = f"""
      <div style="margin-top:106px;margin-left:18px;font-size:13.5px;font-weight:800;letter-spacing:0.32em;color:#A56B45;">
        CORE VALUES • G I G G L E S
      </div>
      <div style="margin-top:14px;margin-left:22px;display:flex;flex-direction:column;">
        {rw_html}
      </div>
      <div style="margin-top:auto;margin-bottom:28px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot" src="{girl_uri}" style="width:256px;margin-bottom:14px;" alt="Girl">
        <div style="padding:8px 20px;border-radius:999px;background:rgba(255,255,255,0.82);border:1px solid rgba(197,176,137,0.5);">
          <span class="motto" style="font-size:15.5px;">Play<span class="dot" style="color:#B57A42;">•</span>Learn<span class="dot" style="color:#B57A42;">•</span>Explore<span class="dot" style="color:#B57A42;">•</span>Grow</span>
        </div>
      </div>
    """
    return build_door_shell(
        font_uri=font_uri,
        title="Option 3 — One-Word Classic Values (Minimalist Chic)",
        subtitle="Ultra-clean Montessori academy typography — huge readable single words framed with fine gold hairlines",
        style_tag="STYLE C • PREMIUM ACADEMY",
        style_color="#8D754A",
        bg_layer_html=bg,
        left_html=left_html,
        right_html=right_html,
    )


def build_opt4_html(font_uri, logo_uri, boy_uri, girl_uri):
    """OPT 4: Complete HUGS AND GIGGLES (A-N-D Included!) | STYLE B: Layered Paper-Cut / Rich Mural."""
    bg = """
    <svg viewBox="0 0 1204 1400" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;">
      <defs>
        <filter id="ps" x="-10%" y="-10%" width="120%" height="125%">
          <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#4B5563" flood-opacity="0.12"/>
        </filter>
      </defs>
      <rect width="1204" height="1400" fill="#FBF4EC"/>
      <!-- Rich layered paper-cut rainbow arches across top -->
      <path d="M-40,340 Q602,-90 1244,340 L1244,0 L-40,0 Z" fill="#F7D7C4" filter="url(#ps)"/>
      <path d="M-40,260 Q602,-130 1244,260 L1244,0 L-40,0 Z" fill="#DCECF5" filter="url(#ps)"/>
      <path d="M-40,180 Q602,-155 1244,180 L1244,0 L-40,0 Z" fill="#EAE2F5" filter="url(#ps)"/>
      <!-- Bottom layered paper-cut hills -->
      <path d="M-20,1090 Q280,1010 602,1105 T1224,1085 L1224,1420 L-20,1420 Z" fill="#D4E8D6" filter="url(#ps)"/>
      <path d="M-20,1175 Q320,1105 602,1190 T1224,1165 L1224,1420 L-20,1420 Z" fill="#F9EBC8" filter="url(#ps)"/>
      <path d="M-20,1268 Q300,1215 602,1262 T1224,1248 L1224,1420 L-20,1420 Z" fill="#C4E0C9" filter="url(#ps)"/>
      <!-- Subtle paper-cut leaf sprigs left/right -->
      <g fill="#B9D7BE" opacity="0.65">
        <ellipse cx="26" cy="520" rx="22" ry="44" transform="rotate(-24 26 520)"/>
        <ellipse cx="22" cy="595" rx="18" ry="38" transform="rotate(18 22 595)"/>
        <ellipse cx="1178" cy="520" rx="22" ry="44" transform="rotate(24 1178 520)"/>
        <ellipse cx="1182" cy="595" rx="18" ry="38" transform="rotate(-18 1182 595)"/>
      </g>
    </svg>"""

    hugs_c = [
        ("H", "Honesty", "#C66B3D", "#FCEAE0"),
        ("U", "Unity", "#2E78A0", "#E2F2FA"),
        ("G", "Gratitude", "#4A7D56", "#E3F2E7"),
        ("S", "Smiles", "#9B6D2B", "#FDF3D7"),
    ]
    left_h = "".join(
        f"""<div style="display:flex;align-items:center;gap:14px;width:426px;padding:12px 16px;border-radius:999px;background:#FFF;box-shadow:0 8px 18px rgba(45,55,72,0.08);">
          <div style="width:58px;height:58px;border-radius:999px;background:{col};color:#FFF;display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:900;flex-shrink:0;">{ltr}</div>
          <div style="font-size:28px;font-weight:800;color:#0D2B6B;">{word}</div>
        </div>"""
        for ltr, word, col, bgc in hugs_c
    )

    giggles_c = [
        ("G", "Growth", "#4A7D56"),
        ("I", "Imagination", "#2E78A0"),
        ("G", "Gentleness", "#9C5B76"),
        ("G", "Good Habits", "#C66B3D"),
        ("L", "Learning", "#0D2B6B"),
        ("E", "Empathy", "#7D5CA3"),
        ("S", "Self-Belief", "#9B6D2B"),
    ]
    right_h = "".join(
        f"""<div style="display:flex;align-items:center;gap:12px;width:426px;padding:8px 14px;border-radius:999px;background:#FFF;box-shadow:0 6px 14px rgba(45,55,72,0.07);">
          <div style="width:46px;height:46px;border-radius:999px;background:{col};color:#FFF;display:flex;align-items:center;justify-content:center;font-size:27px;font-weight:900;flex-shrink:0;">{ltr}</div>
          <div style="font-size:23px;font-weight:800;color:#0D2B6B;">{word}</div>
        </div>"""
        for ltr, word, col in giggles_c
    )

    left_html = f"""
      <div style="margin-top:16px;margin-right:10px;">
        <img class="logo" src="{logo_uri}" style="width:342px;" alt="Logo">
      </div>
      <div style="margin-top:108px;margin-right:26px;font-size:15px;font-weight:850;letter-spacing:0.24em;color:#C66B3D;">H • U • G • S</div>
      <div style="margin-top:18px;margin-right:28px;display:flex;flex-direction:column;gap:16px;">
        {left_h}
      </div>
      <!-- A-N-D ribbon tucked neatly below HUGS inside left panel (safe above mascot!) -->
      <div style="margin-top:34px;margin-right:28px;width:426px;padding:18px 20px;border-radius:26px;background:rgba(255,255,255,0.92);box-shadow:0 10px 22px rgba(45,55,72,0.08);border:2px dashed #E4B999;">
        <div style="font-size:13px;font-weight:850;letter-spacing:0.26em;color:#B5723D;margin-bottom:10px;text-align:center;">+ &nbsp;A • N • D&nbsp; +</div>
        <div style="display:flex;flex-direction:column;gap:6px;align-items:center;font-size:20px;font-weight:800;color:#0D2B6B;">
          <div><span style="color:#C66B3D;font-weight:900;">A</span>bility &nbsp;•&nbsp; <span style="color:#2E78A0;font-weight:900;">N</span>urturing</div>
          <div><span style="color:#4A7D56;font-weight:900;">D</span>iscovery</div>
        </div>
      </div>
      <div style="margin-top:auto;margin-bottom:18px;">
        <img class="mascot" src="{boy_uri}" style="width:270px;" alt="Boy">
      </div>
    """
    right_html = f"""
      <div style="margin-top:42px;margin-left:14px;text-align:center;">
        <div style="font-size:13px;font-weight:850;letter-spacing:0.24em;color:#6D578F;">OUR FULL STORY</div>
        <div style="font-size:32px;font-weight:900;color:#0D2B6B;margin-top:4px;line-height:1.1;">Hugs <span style="color:#C66B3D;">and</span> Giggles</div>
      </div>
      <div style="margin-top:114px;margin-left:26px;font-size:15px;font-weight:850;letter-spacing:0.24em;color:#4A7D56;">G • I • G • G • L • E • S</div>
      <div style="margin-top:18px;margin-left:28px;display:flex;flex-direction:column;gap:13px;">
        {right_h}
      </div>
      <div style="margin-top:auto;margin-bottom:18px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot" src="{girl_uri}" style="width:264px;margin-bottom:12px;" alt="Girl">
        <div style="padding:8px 20px;border-radius:999px;background:rgba(255,255,255,0.92);box-shadow:0 4px 12px rgba(13,43,107,0.08);">
          <span class="motto">Play<span class="dot">•</span>Learn<span class="dot">•</span>Explore<span class="dot">•</span>Grow</span>
        </div>
      </div>
    """
    return build_door_shell(
        font_uri=font_uri,
        title="Option 4 — Complete HUGS AND GIGGLES (A • N • D Included!)",
        subtitle="Layered paper-cut pastel arches & rounded pills — every single letter of the school name has meaning",
        style_tag="STYLE B • LAYERED PAPER-CUT",
        style_color="#7D5CA3",
        bg_layer_html=bg,
        left_html=left_html,
        right_html=right_html,
    )


def build_opt5_html(font_uri, logo_uri, boy_uri, girl_uri):
    """OPT 5: Tree of Wisdom & Values | STYLE B: Layered Paper-Cut / Rich Connected Mural."""
    bg = """
    <svg viewBox="0 0 1204 1400" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;">
      <defs>
        <filter id="tsh" x="-12%" y="-12%" width="124%" height="128%">
          <feDropShadow dx="0" dy="7" stdDeviation="10" flood-color="#3E5448" flood-opacity="0.14"/>
        </filter>
        <linearGradient id="tSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#E3F2FA"/>
          <stop offset="65%" stop-color="#FAF7F0"/>
          <stop offset="100%" stop-color="#F7EFE4"/>
        </linearGradient>
      </defs>
      <rect width="1204" height="1400" fill="url(#tSky)"/>
      <!-- Soft sunlit aura behind canopy -->
      <circle cx="602" cy="520" r="470" fill="#FFF8E2" opacity="0.65"/>
      <!-- Rolling paper-cut meadow -->
      <path d="M-20,1085 Q300,1020 602,1075 T1224,1065 L1224,1420 L-20,1420 Z" fill="#D5E9D3" filter="url(#tsh)"/>
      <path d="M-20,1180 Q320,1125 602,1182 T1224,1168 L1224,1420 L-20,1420 Z" fill="#C4DFC4"/>
      <path d="M-20,1275 Q290,1235 602,1275 T1224,1260 L1224,1420 L-20,1420 Z" fill="#B2D2B4"/>
      <!-- Connected Paper-Cut Tree Trunk & Roots straddling center seam -->
      <g filter="url(#tsh)">
        <path d="M548,1135 C556,960 554,790 540,680 L470,565 L515,540 L578,635 L602,520 L626,635 L689,540 L734,565 L664,680 C650,790 648,960 656,1135 C695,1175 745,1198 785,1208 L419,1208 C459,1198 509,1175 548,1135 Z" fill="#C49A74"/>
        <!-- Subtle wood grain highlight -->
        <path d="M585,1120 Q590,940 584,740" stroke="#D9B694" stroke-width="6" fill="none" stroke-linecap="round" opacity="0.55"/>
        <path d="M622,1115 Q616,950 622,780" stroke="#A67D59" stroke-width="5" fill="none" stroke-linecap="round" opacity="0.45"/>
      </g>
      <!-- Lush Multi-Layer Pastel Canopy spanning BOTH doors -->
      <g filter="url(#tsh)">
        <circle cx="300" cy="495" r="215" fill="#BCDFC5"/>
        <circle cx="904" cy="495" r="215" fill="#CDE5C4"/>
        <circle cx="465" cy="360" r="210" fill="#A9D4BA"/>
        <circle cx="739" cy="360" r="210" fill="#C0DDB4"/>
        <circle cx="602" cy="300" r="210" fill="#D9EAC8"/>
        <circle cx="205" cy="605" r="145" fill="#D5EBCE"/>
        <circle cx="999" cy="605" r="145" fill="#E3EECA"/>
        <circle cx="445" cy="560" r="175" fill="#CBE6CD"/>
        <circle cx="759" cy="560" r="175" fill="#D9EBC5"/>
      </g>
      <!-- Soft pastel golden blossoms tucked around canopy -->
      <circle cx="155" cy="425" r="12" fill="#FDE6A8"/>
      <circle cx="1055" cy="435" r="12" fill="#F9C9C9"/>
      <circle cx="520" cy="195" r="10" fill="#F9C9C9"/>
      <circle cx="690" cy="188" r="11" fill="#FDE6A8"/>
      <circle cx="235" cy="705" r="9" fill="#FFF"/>
      <circle cx="968" cy="700" r="9" fill="#FFF"/>
    </svg>"""

    left_pills = [
        ("Kindness", "#FBE4DF", "#B45646"),
        ("Honesty", "#FFF4D1", "#A6771B"),
        ("Respect", "#E2F2FB", "#2A7298"),
        ("Courage", "#EFE6FA", "#6F4E99"),
        ("Empathy", "#FDE8F1", "#A64B73"),
        ("Gratitude", "#FFFFFF", "#3B6A4C"),
    ]
    lp_html = "".join(
        f"""<div style="padding:12px 22px;border-radius:999px;background:{bgc};color:{col};font-size:21px;font-weight:850;box-shadow:0 5px 12px rgba(32,54,42,0.10);">{w}</div>"""
        for w, bgc, col in left_pills
    )

    right_pills = [
        ("Curiosity", "#E2F2FB", "#2A7298"),
        ("Wisdom", "#FFF4D1", "#A6771B"),
        ("Reading", "#EFE6FA", "#6F4E99"),
        ("Creativity", "#FBE4DF", "#B45646"),
        ("Wonder", "#FDE8F1", "#A64B73"),
        ("Confidence", "#FFFFFF", "#3B6A4C"),
    ]
    rp_html = "".join(
        f"""<div style="padding:12px 22px;border-radius:999px;background:{bgc};color:{col};font-size:21px;font-weight:850;box-shadow:0 5px 12px rgba(32,54,42,0.10);">{w}</div>"""
        for w, bgc, col in right_pills
    )

    left_html = f"""
      <div style="margin-top:14px;margin-right:34px;">
        <img class="logo" src="{logo_uri}" style="width:334px;" alt="Logo">
      </div>
      <div style="margin-top:86px;margin-right:42px;padding:7px 20px;border-radius:999px;background:rgba(255,255,255,0.92);font-size:13.5px;font-weight:850;letter-spacing:0.20em;color:#3E6B4D;">
        ROOTS OF VALUES
      </div>
      <div style="margin-top:26px;margin-right:46px;display:flex;flex-wrap:wrap;justify-content:center;gap:16px;max-width:400px;">
        {lp_html}
      </div>
      <div style="margin-top:106px;margin-right:48px;max-width:390px;padding:18px 24px;border-radius:24px;background:rgba(255,255,255,0.88);box-shadow:0 8px 20px rgba(32,54,42,0.08);">
        <div style="font-size:32px;font-weight:900;color:#0D2B6B;line-height:1.18;">Roots of<br><span style="color:#3E6B4D;">Values.</span></div>
      </div>
      <div style="margin-top:auto;margin-bottom:20px;margin-right:44px;">
        <img class="mascot" src="{boy_uri}" style="width:270px;" alt="Boy">
      </div>
    """
    right_html = f"""
      <div style="margin-top:164px;margin-left:42px;padding:7px 20px;border-radius:999px;background:rgba(255,255,255,0.92);font-size:13.5px;font-weight:850;letter-spacing:0.20em;color:#A6771B;">
        WINGS OF WISDOM
      </div>
      <div style="margin-top:26px;margin-left:46px;display:flex;flex-wrap:wrap;justify-content:center;gap:16px;max-width:400px;">
        {rp_html}
      </div>
      <div style="margin-top:106px;margin-left:48px;max-width:390px;padding:18px 24px;border-radius:24px;background:rgba(255,255,255,0.88);box-shadow:0 8px 20px rgba(32,54,42,0.08);">
        <div style="font-size:32px;font-weight:900;color:#0D2B6B;line-height:1.18;">Wings of<br><span style="color:#C66E36;">Wisdom.</span></div>
      </div>
      <div style="margin-top:auto;margin-bottom:20px;margin-left:44px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot" src="{girl_uri}" style="width:264px;margin-bottom:14px;" alt="Girl">
        <div style="padding:8px 20px;border-radius:999px;background:rgba(255,255,255,0.92);box-shadow:0 4px 12px rgba(13,43,107,0.08);">
          <span class="motto">Play<span class="dot">•</span>Learn<span class="dot">•</span>Explore<span class="dot">•</span>Grow</span>
        </div>
      </div>
    """
    return build_door_shell(
        font_uri=font_uri,
        title="Option 5 — Tree of Wisdom & Values (Connected Mural)",
        subtitle="One layered paper-cut tree spanning both doors — Values on the left, Knowledge & Wisdom on the right",
        style_tag="STYLE B • LAYERED PAPER-CUT",
        style_color="#3E6B4D",
        bg_layer_html=bg,
        left_html=left_html,
        right_html=right_html,
    )


def build_opt6_html(font_uri, logo_uri, boy_uri, girl_uri):
    """OPT 6: WISDOM + LEARN Power Acrostics | STYLE A: Bold Modern Color-Block Pastel."""
    bg = """
    <svg viewBox="0 0 1204 1400" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;">
      <rect width="1204" height="1400" fill="#F8F9FB"/>
      <!-- Clean vertical pastel bands on top/bottom -->
      <rect x="0" y="0" width="595" height="205" fill="#EDE6F7"/>
      <rect x="609" y="0" width="595" height="205" fill="#DFEFF9"/>
      <rect x="0" y="1090" width="595" height="310" fill="#FDF1DF"/>
      <rect x="609" y="1090" width="595" height="310" fill="#E3F2E7"/>
      <rect x="0" y="205" width="595" height="10" fill="#CFC0EA"/>
      <rect x="609" y="205" width="595" height="10" fill="#B2D7EE"/>
    </svg>"""

    wisdom_rows = [
        ("W", "Wonder", "spark", "#6F4E99", "#F0EAF9"),
        ("I", "Imagine", "star", "#2A7298", "#E3F2FA"),
        ("S", "Share", "heart", "#C46338", "#FDEBE2"),
        ("D", "Discover", "search", "#417B56", "#E5F3E9"),
        ("O", "Observe", "eye", "#A6771B", "#FDF3D7"),
        ("M", "Master", "award", "#0D2B6B", "#E6ECF6"),
    ]
    w_html = "".join(
        f"""<div style="display:flex;align-items:center;width:458px;height:96px;border-radius:16px;overflow:hidden;background:{bgc};box-shadow:0 4px 12px rgba(13,43,107,0.05);">
          <div style="width:86px;height:96px;background:{col};color:#FFF;display:flex;align-items:center;justify-content:center;font-size:54px;font-weight:900;flex-shrink:0;">{ltr}</div>
          <div style="flex:1;padding:0 20px;display:flex;align-items:center;justify-content:space-between;">
            <span style="font-size:32px;font-weight:850;color:#0D2B6B;letter-spacing:-0.02em;">{word}</span>
            {icon(ic, col, 26, 2.2)}
          </div>
        </div>"""
        for ltr, word, ic, col, bgc in wisdom_rows
    )

    learn_rows = [
        ("L", "Listen", "ear", "#2A7298", "#E3F2FA"),
        ("E", "Explore", "compass", "#417B56", "#E5F3E9"),
        ("A", "Ask", "chat", "#C46338", "#FDEBE2"),
        ("R", "Read", "book", "#6F4E99", "#F0EAF9"),
        ("N", "Nurture", "sprout", "#A6771B", "#FDF3D7"),
    ]
    l_html = "".join(
        f"""<div style="display:flex;align-items:center;width:458px;height:114px;border-radius:18px;overflow:hidden;background:{bgc};box-shadow:0 5px 14px rgba(13,43,107,0.05);">
          <div style="width:94px;height:114px;background:{col};color:#FFF;display:flex;align-items:center;justify-content:center;font-size:62px;font-weight:900;flex-shrink:0;">{ltr}</div>
          <div style="flex:1;padding:0 22px;display:flex;align-items:center;justify-content:space-between;">
            <span style="font-size:35px;font-weight:850;color:#0D2B6B;letter-spacing:-0.02em;">{word}</span>
            {icon(ic, col, 28, 2.2)}
          </div>
        </div>"""
        for ltr, word, ic, col, bgc in learn_rows
    )

    left_html = f"""
      <div style="margin-top:20px;margin-right:18px;">
        <img class="logo" src="{logo_uri}" style="width:342px;" alt="Logo">
      </div>
      <div style="margin-top:68px;margin-right:22px;font-size:15px;font-weight:850;letter-spacing:0.26em;color:#6F4E99;">
        THE PATH TO • WISDOM
      </div>
      <div style="margin-top:22px;margin-right:24px;display:flex;flex-direction:column;gap:16px;">
        {w_html}
      </div>
      <div style="margin-top:auto;margin-bottom:22px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot" src="{boy_uri}" style="width:270px;margin-bottom:14px;" alt="Boy">
        <div style="font-size:15.5px;font-weight:800;color:#9B6523;letter-spacing:0.08em;">EVERY DAY, WE GROW WISER</div>
      </div>
    """
    right_html = f"""
      <div style="margin-top:34px;margin-left:18px;text-align:center;">
        <div style="font-size:13.5px;font-weight:850;letter-spacing:0.24em;color:#2A7298;">STEP INSIDE TO</div>
        <div style="font-size:44px;font-weight:900;color:#0D2B6B;letter-spacing:-0.03em;margin-top:2px;">Discover Joy</div>
      </div>
      <div style="margin-top:64px;margin-left:22px;font-size:15px;font-weight:850;letter-spacing:0.26em;color:#2A7298;">
        HOW WE • LEARN
      </div>
      <div style="margin-top:26px;margin-left:24px;display:flex;flex-direction:column;gap:20px;">
        {l_html}
      </div>
      <div style="margin-top:auto;margin-bottom:22px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot" src="{girl_uri}" style="width:264px;margin-bottom:14px;" alt="Girl">
        <div style="padding:8px 20px;border-radius:999px;background:rgba(255,255,255,0.9);">
          <span class="motto">Play<span class="dot">•</span>Learn<span class="dot">•</span>Explore<span class="dot">•</span>Grow</span>
        </div>
      </div>
    """
    return build_door_shell(
        font_uri=font_uri,
        title="Option 6 — WISDOM + LEARN Power Acrostics",
        subtitle="Ultra-punchy, huge readable pastel color-block tiles — visible from across the floor",
        style_tag="STYLE A • MODERN COLOR-BLOCK",
        style_color="#6F4E99",
        bg_layer_html=bg,
        left_html=left_html,
        right_html=right_html,
    )


def build_opt7_html(font_uri, logo_uri, boy_uri, girl_uri):
    """OPT 7: Keys to Wisdom (Open Storybook / Discovery) | STYLE C: Premium Academy / Minimalist Chic."""
    bg = """
    <svg viewBox="0 0 1204 1400" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;">
      <rect width="1204" height="1400" fill="#FCF9F2"/>
      <!-- Soft arched frosted-linen alcoves -->
      <path d="M52,1350 L52,320 A245,245 0 0 1 542,320 L542,1350 Z" fill="#F2F6F4" stroke="#C9B792" stroke-width="2" opacity="0.88"/>
      <path d="M662,1350 L662,320 A245,245 0 0 1 1152,320 L1152,1350 Z" fill="#FCF5EC" stroke="#C9B792" stroke-width="2" opacity="0.88"/>
      <!-- Decorative delicate open storybook illustration straddling lower-center behind mascots -->
      <g opacity="0.22" fill="none" stroke="#9A8357" stroke-width="2.5" stroke-linecap="round">
        <path d="M370,960 Q486,918 602,960 Q718,918 834,960 L834,1045 Q718,1005 602,1045 Q486,1005 370,1045 Z" fill="#FFFDF6"/>
        <line x1="602" y1="960" x2="602" y2="1045"/>
        <line x1="406" y1="985" x2="554" y2="972"/>
        <line x1="406" y1="1008" x2="554" y2="995"/>
        <line x1="650" y1="972" x2="798" y2="985"/>
        <line x1="650" y1="995" x2="798" y2="1008"/>
      </g>
      <!-- Tiny golden sun sparkles at arch crowns -->
      <g fill="#D7B26B" opacity="0.65">
        <circle cx="297" cy="126" r="5"/>
        <circle cx="907" cy="126" r="5"/>
        <path d="M297,86 l2.5,7.5 l7.5,2.5 l-7.5,2.5 l-2.5,7.5 l-2.5,-7.5 l-7.5,-2.5 l7.5,-2.5 z"/>
        <path d="M907,86 l2.5,7.5 l7.5,2.5 l-7.5,2.5 l-2.5,7.5 l-2.5,-7.5 l-7.5,-2.5 l7.5,-2.5 z"/>
      </g>
    </svg>"""

    left_icons = [
        ("book", "Stories", "#4F7563"),
        ("sprout", "Kindness", "#4F7563"),
        ("heart", "Values", "#B96953"),
    ]
    li_html = "".join(
        f"""<div style="display:flex;flex-direction:column;align-items:center;gap:10px;">
          <div style="width:74px;height:74px;border-radius:999px;background:#FFF;border:1.8px solid rgba(197,176,137,0.55);display:flex;align-items:center;justify-content:center;box-shadow:0 5px 14px rgba(13,43,107,0.05);">{icon(ic, col, 32, 1.9)}</div>
          <span style="font-size:15px;font-weight:750;color:#3E554B;letter-spacing:0.06em;">{lbl}</span>
        </div>"""
        for ic, lbl, col in left_icons
    )

    right_icons = [
        ("key", "Wisdom", "#A67C32"),
        ("globe", "Wonder", "#2C6B8E"),
        ("brush", "Creativity", "#B96953"),
    ]
    ri_html = "".join(
        f"""<div style="display:flex;flex-direction:column;align-items:center;gap:10px;">
          <div style="width:74px;height:74px;border-radius:999px;background:#FFF;border:1.8px solid rgba(197,176,137,0.55);display:flex;align-items:center;justify-content:center;box-shadow:0 5px 14px rgba(13,43,107,0.05);">{icon(ic, col, 32, 1.9)}</div>
          <span style="font-size:15px;font-weight:750;color:#5B4A32;letter-spacing:0.06em;">{lbl}</span>
        </div>"""
        for ic, lbl, col in right_icons
    )

    left_html = f"""
      <div style="margin-top:116px;margin-right:10px;">
        <img class="logo" src="{logo_uri}" style="width:330px;" alt="Logo">
      </div>
      <div style="margin-top:58px;font-size:13.5px;font-weight:800;letter-spacing:0.28em;color:#547A68;">KEYS TO WISDOM</div>
      <div style="width:54px;height:2px;background:#C9B792;margin:20px auto 30px;"></div>
      <div style="max-width:410px;font-size:42px;font-weight:800;line-height:1.22;letter-spacing:-0.025em;color:#14315B;text-align:center;">
        &ldquo;Knowledge is<br>the <span style="color:#4F7563;">seed.</span><br>Kindness is<br>the <span style="color:#C28738;">sunlight.</span>&rdquo;
      </div>
      <div style="margin-top:46px;display:flex;gap:30px;justify-content:center;margin-right:16px;">
        {li_html}
      </div>
      <div style="margin-top:auto;margin-bottom:44px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot" src="{boy_uri}" style="width:270px;" alt="Boy">
      </div>
    """
    right_html = f"""
      <div style="margin-top:162px;font-size:13.5px;font-weight:800;letter-spacing:0.28em;color:#A67C32;">OPEN THE DOOR TO</div>
      <div style="margin-top:14px;font-size:48px;font-weight:900;color:#14315B;letter-spacing:-0.03em;">Discovery</div>
      <div style="width:54px;height:2px;background:#C9B792;margin:24px auto 32px;"></div>
      <div style="max-width:410px;font-size:42px;font-weight:800;line-height:1.22;letter-spacing:-0.025em;color:#14315B;text-align:center;">
        &ldquo;Every question<br>opens a door<br>to <span style="color:#B46B43;">wisdom.</span>&rdquo;
      </div>
      <div style="margin-top:52px;display:flex;gap:30px;justify-content:center;margin-left:16px;">
        {ri_html}
      </div>
      <div style="margin-top:auto;margin-bottom:32px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot" src="{girl_uri}" style="width:264px;margin-bottom:14px;" alt="Girl">
        <div style="padding:8px 20px;border-radius:999px;background:rgba(255,255,255,0.88);border:1px solid rgba(197,176,137,0.5);">
          <span class="motto" style="font-size:15.5px;">Play<span class="dot" style="color:#A67C32;">•</span>Learn<span class="dot" style="color:#A67C32;">•</span>Explore<span class="dot" style="color:#A67C32;">•</span>Grow</span>
        </div>
      </div>
    """
    return build_door_shell(
        font_uri=font_uri,
        title="Option 7 — Keys to Wisdom (Open Storybook & Discovery)",
        subtitle="Arched academy gallery look with delicate golden-key, storybook, globe, brush & wisdom iconography",
        style_tag="STYLE C • PREMIUM ACADEMY",
        style_color="#A67C32",
        bg_layer_html=bg,
        left_html=left_html,
        right_html=right_html,
    )


def build_comparison_7(items: list[Path], out_path: Path):
    """Crisp 4×2 gallery board showing ALL 7 options side by side for WhatsApp."""
    W, H = 2400, 1620
    canvas = Image.new("RGB", (W, H), (241, 239, 234))
    draw = ImageDraw.Draw(canvas)
    try:
        t_font = ImageFont.truetype(str(INTER_FONT), 46)
        s_font = ImageFont.truetype(str(INTER_FONT), 23)
    except Exception:
        t_font = ImageFont.load_default()
        s_font = ImageFont.load_default()

    draw.text((64, 34), "Hugs and Giggles — 7 New Front Door Vinyl Themes (Styles A–D)", fill=(13, 43, 107), font=t_font)
    draw.text((64, 94), "2 × (3 × 7 ft) Inward-Opening Doors (Outside = PUSH, Inside = PULL)  •  English-Only  •  Boy & Girl Mascots  •  Low-Res Preview", fill=(90, 106, 128), font=s_font)

    cell_w, cell_h = 540, 680
    coords = [
        (64, 152), (636, 152), (1208, 152), (1780, 152),
        (350, 868), (922, 868), (1494, 868),
    ]
    for p, (x, y) in zip(items, coords):
        im = Image.open(p).convert("RGB")
        im.thumbnail((cell_w, cell_h), Image.Resampling.LANCZOS)
        ox = x + (cell_w - im.width) // 2
        oy = y + (cell_h - im.height) // 2
        draw.rounded_rectangle([x - 8, y - 8, x + cell_w + 8, y + cell_h + 8], radius=16, fill=(255, 255, 255), outline=(220, 222, 226), width=2)
        canvas.paste(im, (ox, oy))

    canvas.save(out_path, "JPEG", quality=86, optimize=True)
    print(f"Saved {out_path.name} ({canvas.width}x{canvas.height}, {out_path.stat().st_size // 1024} KB)")


def write_updated_gallery():
    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Hugs and Giggles — Front Glass Door Previews (All 7 Themes • Styles A–D)</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; background: #F1EFEA; color: #0D2B6B; padding: 26px; }
  header { max-width: 1380px; margin: 0 auto 22px; background: #FFF; border-radius: 18px; padding: 22px 28px; box-shadow: 0 6px 24px rgba(13,43,107,0.06); display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; }
  h1 { font-size: 24px; font-weight: 800; }
  p.sub { color: #5A6A80; font-size: 13.5px; margin-top: 4px; }
  .pill { background: #FEF3E2; color: #C25E1F; font-size: 12px; font-weight: 700; padding: 8px 14px; border-radius: 999px; }
  .compare { max-width: 1380px; margin: 0 auto 26px; background: #FFF; padding: 14px; border-radius: 18px; box-shadow: 0 6px 24px rgba(13,43,107,0.06); }
  .compare img { width: 100%; border-radius: 10px; display: block; cursor: zoom-in; }
  .grid { max-width: 1380px; margin: 0 auto; display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); gap: 22px; }
  .card { background: #FFF; border-radius: 18px; padding: 18px; box-shadow: 0 6px 24px rgba(13,43,107,0.06); }
  .tag { display: inline-block; font-size: 11px; font-weight: 800; letter-spacing: 0.08em; padding: 4px 10px; border-radius: 999px; background: #F1F5F9; color: #334155; margin-bottom: 8px; }
  .card h2 { font-size: 17px; margin-bottom: 4px; }
  .card p { font-size: 12.8px; color: #64748B; margin-bottom: 12px; }
  .card img { width: 100%; border-radius: 10px; display: block; border: 1px solid #ECEAE4; cursor: zoom-in; }
  .round1 { max-width: 1380px; margin: 28px auto 0; background: #FFF; border-radius: 16px; padding: 18px 24px; font-size: 13.5px; color: #475569; box-shadow: 0 4px 14px rgba(13,43,107,0.05); }
  .round1 a { color: #0D2B6B; font-weight: 700; text-decoration: none; margin-right: 14px; }
  .round1 a:hover { text-decoration: underline; }
</style>
</head>
<body>
  <header>
    <div>
      <h1>Hugs and Giggles — 7 New Front Glass Door Themes (Round 2)</h1>
      <p class="sub">2 × (3 × 7 ft) Inward-Opening Doors (Outside = PUSH, Inside = PULL) &nbsp;•&nbsp; Styles A, B, C &amp; D &nbsp;•&nbsp; Boy &amp; Girl Mascots &nbsp;•&nbsp; Low-Res Preview</p>
    </div>
    <span class="pill">CLICK ANY IMAGE FOR FULL SIZE</span>
  </header>

  <div class="compare">
    <a href="round2_previews/ALL_7_ROUND2_COMPARISON.jpg" target="_blank">
      <img src="round2_previews/ALL_7_ROUND2_COMPARISON.jpg" alt="All 7 New Themes Side by Side">
    </a>
  </div>

  <div class="grid">
    <div class="card"><span class="tag">STYLE D • SOFT BRAND PASTEL</span><h2>Option 1 — HUGS &amp; GIGGLES (Joy &amp; Heart)</h2><p>Full form in soft pastel tints of H&amp;G’s own Navy, Orange, Yellow, Green &amp; Sky</p><a href="round2_previews/Opt1_HugsGiggles_Joy_StyleD_PREVIEW.jpg" target="_blank"><img src="round2_previews/Opt1_HugsGiggles_Joy_StyleD_PREVIEW.jpg"></a></div>
    <div class="card"><span class="tag">STYLE A • MODERN COLOR-BLOCK</span><h2>Option 2 — HUGS &amp; GIGGLES (Wisdom &amp; Knowledge)</h2><p>Oversized pastel letter blocks paired with Wisdom &amp; Knowledge line icons</p><a href="round2_previews/Opt2_HugsGiggles_Wisdom_StyleA_PREVIEW.jpg" target="_blank"><img src="round2_previews/Opt2_HugsGiggles_Wisdom_StyleA_PREVIEW.jpg"></a></div>
    <div class="card"><span class="tag">STYLE C • PREMIUM ACADEMY</span><h2>Option 3 — One-Word Classic Values</h2><p>Minimalist academy elegance — big readable single words with gold hairlines</p><a href="round2_previews/Opt3_HugsGiggles_OneWord_StyleC_PREVIEW.jpg" target="_blank"><img src="round2_previews/Opt3_HugsGiggles_OneWord_StyleC_PREVIEW.jpg"></a></div>
    <div class="card"><span class="tag">STYLE B • LAYERED PAPER-CUT</span><h2>Option 4 — Complete HUGS AND GIGGLES</h2><p>Includes A • N • D (Ability, Nurturing, Discovery) with layered paper-cut arches</p><a href="round2_previews/Opt4_Complete_HUGS_AND_GIGGLES_StyleB_PREVIEW.jpg" target="_blank"><img src="round2_previews/Opt4_Complete_HUGS_AND_GIGGLES_StyleB_PREVIEW.jpg"></a></div>
    <div class="card"><span class="tag">STYLE B • LAYERED PAPER-CUT</span><h2>Option 5 — Tree of Wisdom &amp; Values</h2><p>Connected mural tree across both doors — Roots of Values, Wings of Wisdom</p><a href="round2_previews/Opt5_Tree_Of_Wisdom_StyleB_PREVIEW.jpg" target="_blank"><img src="round2_previews/Opt5_Tree_Of_Wisdom_StyleB_PREVIEW.jpg"></a></div>
    <div class="card"><span class="tag">STYLE A • MODERN COLOR-BLOCK</span><h2>Option 6 — WISDOM + LEARN Acrostics</h2><p>Punchy high-legibility blocks: W–I–S–D–O–M left, L–E–A–R–N right</p><a href="round2_previews/Opt6_WISDOM_LEARN_StyleA_PREVIEW.jpg" target="_blank"><img src="round2_previews/Opt6_WISDOM_LEARN_StyleA_PREVIEW.jpg"></a></div>
    <div class="card"><span class="tag">STYLE C • PREMIUM ACADEMY</span><h2>Option 7 — Keys to Wisdom (Storybook)</h2><p>Arched gallery alcoves with golden key, open book, globe &amp; paintbrush icons</p><a href="round2_previews/Opt7_Keys_To_Wisdom_StyleC_PREVIEW.jpg" target="_blank"><img src="round2_previews/Opt7_Keys_To_Wisdom_StyleC_PREVIEW.jpg"></a></div>
  </div>

  <div class="round1">
    <strong>Previous Round 1 (Morning Thoughts):</strong> &nbsp;
    <a href="previews/ALL_4_CONCEPTS_COMPARISON.jpg" target="_blank">View Round 1 Board</a>
    <a href="previews/Concept_1_Sunlit_Welcome_PREVIEW.jpg" target="_blank">Sunrise Welcome</a>
    <a href="previews/Concept_2_I_AM_Affirmations_PREVIEW.jpg" target="_blank">I AM Affirmations</a>
    <a href="previews/Concept_3_Minimal_Frosted_Mantra_PREVIEW.jpg" target="_blank">Minimal Frosted</a>
    <a href="previews/Concept_4_Kindness_Garden_PREVIEW.jpg" target="_blank">Kindness Garden</a>
  </div>
</body>
</html>"""
    (BASE_DIR / "OPEN_PREVIEWS.html").write_text(html, encoding="utf-8")
    print("Updated OPEN_PREVIEWS.html")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    font_uri = b64_uri(INTER_FONT)
    logo_uri = b64_uri(LOGO_PATH)
    boy_uri = b64_uri(BOY_PATH)
    girl_uri = b64_uri(GIRL_PATH)

    jobs = [
        (build_opt1_html, OUT_DIR / "Opt1_HugsGiggles_Joy_StyleD_PREVIEW.jpg"),
        (build_opt2_html, OUT_DIR / "Opt2_HugsGiggles_Wisdom_StyleA_PREVIEW.jpg"),
        (build_opt3_html, OUT_DIR / "Opt3_HugsGiggles_OneWord_StyleC_PREVIEW.jpg"),
        (build_opt4_html, OUT_DIR / "Opt4_Complete_HUGS_AND_GIGGLES_StyleB_PREVIEW.jpg"),
        (build_opt5_html, OUT_DIR / "Opt5_Tree_Of_Wisdom_StyleB_PREVIEW.jpg"),
        (build_opt6_html, OUT_DIR / "Opt6_WISDOM_LEARN_StyleA_PREVIEW.jpg"),
        (build_opt7_html, OUT_DIR / "Opt7_Keys_To_Wisdom_StyleC_PREVIEW.jpg"),
    ]
    paths = []
    for fn, out_p in jobs:
        render_jpg(browser, fn(font_uri, logo_uri, boy_uri, girl_uri), out_p)
        paths.append(out_p)

    build_comparison_7(paths, OUT_DIR / "ALL_7_ROUND2_COMPARISON.jpg")
    write_updated_gallery()


if __name__ == "__main__":
    main()

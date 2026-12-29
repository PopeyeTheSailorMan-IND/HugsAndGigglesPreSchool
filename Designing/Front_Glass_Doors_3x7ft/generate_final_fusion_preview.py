"""Generate the NEW Combined Fusion Preview:
  Option 3 (One-Word Classic Values: H-U-G-S / G-I-G-G-L-E-S)
+ Option 7 (Keys to Wisdom: Open Storybook, Quotes & Line Icons)
in Style C: Premium Academy / Minimalist Chic.

Also includes:
  - Boy & Girl standard mascots
  - Borderless transparent H&G logo (no ®)
  - Inter variable font (embedded)
  - Inward-opening doors: generates BOTH Outside (PUSH) & Inside (PULL) previews!

Outputs in Designing/Front_Glass_Doors_3x7ft/final_fusion_preview/:
  - Fusion_Opt3_Opt7_StyleC_OUTSIDE_PUSH_PREVIEW.jpg
  - Fusion_Opt3_Opt7_StyleC_INSIDE_PULL_PREVIEW.jpg
  - Fusion_Opt3_Opt7_StyleC_BOTH_SIDES_SHEET.jpg
And updates OPEN_PREVIEWS.html at root.
"""

import base64
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "final_fusion_preview"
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

ICONS = {
    "book": '<path d="M2 5.5A2.5 2.5 0 0 1 4.5 3H12v17H4.5A2.5 2.5 0 0 0 2 22.5V5.5zM22 5.5A2.5 2.5 0 0 0 19.5 3H12v17h7.5a2.5 2.5 0 0 1 2.5 2.5V5.5z"/>',
    "sprout": '<path d="M12 21V11M12 14c-4.5 0-7-3-7-7 4 0 7 2.5 7 7zM12 12c4.5 0 7-3 7-7-4 0-7 2.5-7 7z"/>',
    "heart": '<path d="M12 20.5s-7.5-4.7-9.2-9C1.5 8 3.6 4.5 7 4.5c2 0 3.7 1.1 5 2.9 1.3-1.8 3-2.9 5-2.9 3.4 0 5.5 3.5 4.2 7-1.7 4.3-9.2 9-9.2 9z"/>',
    "key": '<circle cx="8" cy="15" r="4.5"/><path d="m11.3 11.7 8.7-8.7M16.5 6.5l3 3M19 4l2.2 2.2"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "brush": '<path d="M18.5 2.5a2.8 2.8 0 0 1 4 4L11 18l-5 1.5L7.5 14 18.5 2.5z"/><path d="m16 5 3 3"/>',
}


def find_browser() -> str:
    for p in CHROME_PATHS:
        if Path(p).exists():
            return p
    raise FileNotFoundError("Chrome/Edge not found.")


def b64_uri(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "ttf": "font/ttf"}[ext]
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def icon_svg(name: str, color: str, size: int = 24, sw: float = 1.95) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">'
        f"{ICONS[name]}</svg>"
    )


def divider_ornament(color: str = "#C5B089") -> str:
    return f"""
    <div style="display:flex;align-items:center;justify-content:center;gap:12px;width:230px;margin:0 auto;">
      <div style="flex:1;height:1.2px;background:linear-gradient(90deg, transparent, {color});"></div>
      <svg width="12" height="12" viewBox="0 0 12 12"><path d="M6 0 L12 6 L6 12 L0 6 Z" fill="{color}" opacity="0.85"/></svg>
      <div style="flex:1;height:1.2px;background:linear-gradient(90deg, {color}, transparent);"></div>
    </div>"""


def build_fusion_html(*, font_uri: str, logo_uri: str, boy_uri: str, girl_uri: str, side: str) -> str:
    """side = 'OUTSIDE' (PUSH) or 'INSIDE' (PULL)."""
    action_word = "PUSH" if side == "OUTSIDE" else "PULL"
    badge_label = "OUTSIDE VIEW • PUSH" if side == "OUTSIDE" else "INSIDE VIEW • PULL"
    badge_color = "#8D754A" if side == "OUTSIDE" else "#4F7563"
    footer_mid = (
        "OUTSIDE FACE (PUSH to enter)  •  Dotted bars = Handle guide (not printed)  •  6 × 7 ft Combined"
        if side == "OUTSIDE"
        else "INSIDE FACE (PULL to open)  •  Dotted bars = Handle guide (not printed)  •  6 × 7 ft Combined"
    )

    bg_svg = """
    <svg viewBox="0 0 1204 1400" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;">
      <defs>
        <linearGradient id="bgIvory" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#FCF9F2"/>
          <stop offset="100%" stop-color="#F7F3EA"/>
        </linearGradient>
        <radialGradient id="glowL" cx="50%" cy="22%" r="60%">
          <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.85"/>
          <stop offset="100%" stop-color="#EEF4F0" stop-opacity="0"/>
        </radialGradient>
        <radialGradient id="glowR" cx="50%" cy="22%" r="60%">
          <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.85"/>
          <stop offset="100%" stop-color="#FBF1E6" stop-opacity="0"/>
        </radialGradient>
      </defs>

      <!-- Luminous frosted parchment base -->
      <rect width="1204" height="1400" fill="url(#bgIvory)"/>

      <!-- Left & Right soft frosted-linen twin arched academy alcoves (double hairline!) -->
      <path d="M40,1360 L40,290 A256,256 0 0 1 552,290 L552,1360 Z" fill="#F2F6F3" stroke="#C5B089" stroke-width="2.2" opacity="0.96"/>
      <path d="M51,1349 L51,290 A245,245 0 0 1 541,290 L541,1349 Z" fill="url(#glowL)" stroke="#5E7B6D" stroke-width="1" opacity="0.36"/>

      <path d="M652,1360 L652,290 A256,256 0 0 1 1164,290 L1164,1360 Z" fill="#FCF5EC" stroke="#C5B089" stroke-width="2.2" opacity="0.96"/>
      <path d="M663,1349 L663,290 A245,245 0 0 1 1153,290 L1153,1349 Z" fill="url(#glowR)" stroke="#C47D55" stroke-width="1" opacity="0.36"/>

      <!-- Delicate botanical laurel / olive sprigs hugging arch shoulders softly -->
      <g fill="#9BB3A4" stroke="#7A9685" stroke-width="1.1" opacity="0.32" stroke-linecap="round">
        <path d="M56,1180 Q78,1080 62,990" fill="none"/>
        <ellipse cx="70" cy="1030" rx="10" ry="5" transform="rotate(-36 70 1030)"/>
        <ellipse cx="80" cy="1072" rx="11" ry="5.5" transform="rotate(28 80 1072)"/>
        <ellipse cx="64" cy="1114" rx="10" ry="5" transform="rotate(-30 64 1114)"/>
        <path d="M1148,1180 Q1126,1080 1142,990" fill="none"/>
        <ellipse cx="1134" cy="1030" rx="10" ry="5" transform="rotate(36 1134 1030)"/>
        <ellipse cx="1124" cy="1072" rx="11" ry="5.5" transform="rotate(-28 1124 1072)"/>
        <ellipse cx="1140" cy="1114" rx="10" ry="5" transform="rotate(30 1140 1114)"/>
      </g>

      <!-- Soft sage & champagne quarter-circle accents anchored at bottom center -->
      <circle cx="595" cy="1360" r="190" fill="#E4EDE7" opacity="0.48"/>
      <circle cx="609" cy="1360" r="190" fill="#F6E9DC" opacity="0.50"/>

      <!-- Bespoke Open Storybook illustration gracefully spanning both doors behind mascots -->
      <g transform="translate(0, 22)">
        <!-- Soft page shadow -->
        <path d="M294,1044 Q448,1000 602,1044 Q756,1000 910,1044 L910,1054 Q756,1010 602,1054 Q448,1010 294,1054 Z" fill="#B59F76" opacity="0.14"/>
        <!-- Left & right open pages -->
        <path d="M302,946 Q452,900 602,946 Q752,900 902,946 L902,1042 Q752,998 602,1042 Q452,998 302,1042 Z" fill="#FFFDF8" stroke="#C0A87E" stroke-width="2.1" opacity="0.64"/>
        <path d="M320,956 Q461,916 602,956 Q743,916 884,956 L884,1032 Q743,992 602,1032 Q461,992 320,1032 Z" fill="none" stroke="#C0A87E" stroke-width="0.9" opacity="0.38"/>
        <!-- Spine -->
        <line x1="602" y1="946" x2="602" y2="1042" stroke="#B59F76" stroke-width="2" opacity="0.48"/>
        <!-- Delicate story lines -->
        <g stroke="#B8A37F" stroke-width="1.5" stroke-linecap="round" opacity="0.36">
          <line x1="348" y1="974" x2="540" y2="962"/>
          <line x1="348" y1="994" x2="540" y2="982"/>
          <line x1="348" y1="1014" x2="496" y2="1004"/>
          <line x1="664" y1="962" x2="856" y2="974"/>
          <line x1="664" y1="982" x2="856" y2="994"/>
          <line x1="708" y1="1004" x2="856" y2="1014"/>
        </g>
        <!-- Subtle golden rising sparkle beams from the open book center -->
        <g stroke="#D4AF62" stroke-width="1.6" stroke-linecap="round" opacity="0.42">
          <line x1="602" y1="922" x2="602" y2="896"/>
          <line x1="566" y1="926" x2="554" y2="906"/>
          <line x1="638" y1="926" x2="650" y2="906"/>
        </g>
      </g>

      <!-- Tiny golden 4-point sparkles at arch crowns -->
      <g fill="#D1AE65" opacity="0.72">
        <path d="M296,64 l3,9 l9,3 l-9,3 l-3,9 l-3,-9 l-9,-3 l9,-3 z"/>
        <circle cx="296" cy="108" r="3.6"/>
        <path d="M908,64 l3,9 l9,3 l-9,3 l-3,9 l-3,-9 l-9,-3 l9,-3 z"/>
        <circle cx="908" cy="108" r="3.6"/>
      </g>
    </svg>"""

    left_values = [
        ("H", "Harmony", "#4F7563"),
        ("U", "Understanding", "#2C5E8A"),
        ("G", "Gratitude", "#B57A42"),
        ("S", "Safety", "#14315B"),
    ]
    lv_html = "".join(
        f"""<div style="display:flex;align-items:baseline;gap:20px;width:406px;padding:12px 0;border-bottom:1.3px solid rgba(197,176,137,0.44);">
          <span style="font-size:60px;font-weight:900;color:{col};line-height:0.86;width:54px;text-align:center;flex-shrink:0;">{ltr}</span>
          <span style="font-size:32px;font-weight:700;color:#14315B;letter-spacing:-0.02em;">{word}</span>
        </div>"""
        for ltr, word, col in left_values
    )

    right_values = [
        ("G", "Growth", "#4F7563"),
        ("I", "Imagination", "#2C5E8A"),
        ("G", "Goodness", "#B57A42"),
        ("G", "Gentleness", "#9C6076"),
        ("L", "Laughter", "#C9723F"),
        ("E", "Exploration", "#4F7563"),
        ("S", "Shine", "#14315B"),
    ]
    rv_html = "".join(
        f"""<div style="display:flex;align-items:baseline;gap:16px;width:406px;padding:6.5px 0;border-bottom:1.1px solid rgba(197,176,137,0.38);">
          <span style="font-size:39px;font-weight:900;color:{col};line-height:0.86;width:42px;text-align:center;flex-shrink:0;">{ltr}</span>
          <span style="font-size:25px;font-weight:700;color:#14315B;letter-spacing:-0.02em;">{word}</span>
        </div>"""
        for ltr, word, col in right_values
    )

    left_medallions = "".join(
        f"""<div style="display:flex;flex-direction:column;align-items:center;gap:7px;">
          <div style="width:58px;height:58px;border-radius:999px;background:#FFF;border:1.6px solid rgba(197,176,137,0.62);display:flex;align-items:center;justify-content:center;box-shadow:0 4px 12px rgba(13,43,107,0.05);">{icon_svg(ic, col, 26, 1.95)}</div>
          <span style="font-size:12.5px;font-weight:750;color:#3E554B;letter-spacing:0.06em;">{lbl}</span>
        </div>"""
        for ic, lbl, col in [("book", "Stories", "#4F7563"), ("sprout", "Kindness", "#4F7563"), ("heart", "Values", "#B96953")]
    )

    right_medallions = "".join(
        f"""<div style="display:flex;flex-direction:column;align-items:center;gap:7px;">
          <div style="width:58px;height:58px;border-radius:999px;background:#FFF;border:1.6px solid rgba(197,176,137,0.62);display:flex;align-items:center;justify-content:center;box-shadow:0 4px 12px rgba(13,43,107,0.05);">{icon_svg(ic, col, 26, 1.95)}</div>
          <span style="font-size:12.5px;font-weight:750;color:#5B4A32;letter-spacing:0.06em;">{lbl}</span>
        </div>"""
        for ic, lbl, col in [("key", "Wisdom", "#A67C32"), ("globe", "Wonder", "#2C6B8E"), ("brush", "Creativity", "#B96953")]
    )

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
    background: #F1EFEA; color: #14315B;
  }}
  .sheet {{
    width: 1360px; height: 1580px; padding: 24px 66px 20px;
    display: flex; flex-direction: column; align-items: center;
    background:
      radial-gradient(circle at 12% 8%, rgba(255,248,236,0.92), transparent 44%),
      radial-gradient(circle at 88% 92%, rgba(226,240,234,0.85), transparent 44%),
      #F1EFEA;
  }}
  .top-header {{
    width: 1228px; display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;
  }}
  .hdr-title {{ font-size: 25.5px; font-weight: 850; color: #0D2B6B; letter-spacing: -0.02em; }}
  .hdr-sub {{ font-size: 13.6px; font-weight: 500; color: #5A6A80; margin-top: 3px; }}
  .hdr-pill {{
    font-size: 12px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase;
    padding: 8px 16px; border-radius: 999px; background: #FFF; color: {badge_color};
    border: 1.6px solid {badge_color}55; box-shadow: 0 3px 10px rgba(13,43,107,0.06);
    white-space: nowrap;
  }}
  .door-frame {{
    position: relative; width: 1228px; height: 1424px; padding: 12px; border-radius: 10px;
    background: linear-gradient(145deg, #D9DDE2, #C4CBD3 55%, #B6BEC8);
    box-shadow: 0 22px 52px rgba(24,39,68,0.20), 0 4px 12px rgba(24,39,68,0.10);
  }}
  .door-viewport {{
    position: relative; width: 1204px; height: 1400px; overflow: hidden; border-radius: 4px; background: #FCF9F2;
  }}
  .bg-layer {{ position: absolute; inset: 0; width: 1204px; height: 1400px; }}
  .panels {{ position: relative; z-index: 12; display: flex; width: 1204px; height: 1400px; }}
  .door-panel {{
    position: relative; width: 595px; height: 1400px;
    padding: 132px 36px 50px; display: flex; flex-direction: column; align-items: center; text-align: center;
  }}
  .door-spacer {{ width: 14px; height: 1400px; flex-shrink: 0; }}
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
    position: absolute; top: 700px; width: 13px; height: 162px; border-radius: 7px;
    background: linear-gradient(90deg, rgba(208,214,222,0.52), rgba(255,255,255,0.78) 45%, rgba(155,164,176,0.52));
    border: 1px dashed rgba(82,96,118,0.44); box-shadow: 2px 4px 10px rgba(0,0,0,0.12); z-index: 36;
  }}
  .handle-left {{ left: 548px; }}
  .handle-right {{ right: 548px; }}
  .push-left, .push-right {{
    position: absolute; top: 874px; font-size: 11.5px; font-weight: 800; letter-spacing: 0.22em;
    padding: 6px 14px; border-radius: 999px;
    background: rgba(255,255,255,0.90); color: {badge_color}; border: 1.5px solid {badge_color}55;
    z-index: 34; backdrop-filter: blur(4px);
  }}
  .push-left {{ left: 506px; }}
  .push-right {{ right: 506px; }}
  .logo {{ display: block; filter: drop-shadow(0 5px 12px rgba(13,43,107,0.08)); }}
  .mascot {{ display: block; filter: drop-shadow(0 10px 18px rgba(24,42,74,0.14)); }}
  .motto {{ font-size: 15px; font-weight: 800; letter-spacing: 0.05em; color: #14315B; }}
  .motto .dot {{ color: #B57A42; margin: 0 6px; }}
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
      <div class="hdr-title">NEW Combined — Option 3 + Option 7 (Style C: Premium Academy)</div>
      <div class="hdr-sub">One-Word Classic Values (H–U–G–S / G–I–G–G–L–E–S)  +  Keys to Wisdom (Open Storybook &amp; Icons)  •  Boy &amp; Girl Mascots</div>
    </div>
    <div class="hdr-pill">{badge_label}</div>
  </div>

  <div class="door-frame">
    <div class="door-viewport">
      <div class="bg-layer">{bg_svg}</div>
      <div class="panels">

        <!-- LEFT DOOR: Logo + HUGS Values + Wisdom Quote + 3 Icons + Boy Mascot -->
        <div class="door-panel">
          <div style="margin-right:20px;">
            <img class="logo" src="{logo_uri}" style="width:320px;" alt="Hugs and Giggles">
          </div>
          <div style="margin-top:34px;margin-right:20px;font-size:12.5px;font-weight:800;letter-spacing:0.30em;color:#8D754A;">
            CORE VALUES • H U G S
          </div>
          <div style="margin-top:8px;margin-right:26px;display:flex;flex-direction:column;">
            {lv_html}
          </div>
          <div style="margin-top:44px;margin-right:24px;">
            {divider_ornament("#C5B089")}
          </div>
          <div style="margin-top:24px;margin-right:24px;font-size:12.5px;font-weight:800;letter-spacing:0.28em;color:#547A68;">
            KEYS TO WISDOM
          </div>
          <div style="margin-top:12px;margin-right:24px;max-width:400px;font-size:27px;font-weight:800;line-height:1.28;letter-spacing:-0.02em;color:#14315B;">
            &ldquo;Knowledge is the <span style="color:#4F7563;">seed.</span><br>Kindness is the <span style="color:#B57A42;">sunlight.</span>&rdquo;
          </div>
          <div style="margin-top:22px;margin-right:24px;display:flex;gap:28px;justify-content:center;">
            {left_medallions}
          </div>
          <div style="margin-top:auto;margin-right:16px;display:flex;flex-direction:column;align-items:center;">
            <img class="mascot" src="{boy_uri}" style="width:248px;margin-bottom:10px;" alt="Boy Mascot">
            <div style="font-size:13px;font-weight:800;letter-spacing:0.24em;color:#5E7B6D;">ROOTED IN LOVE</div>
          </div>
        </div>

        <div class="door-spacer"></div>

        <!-- RIGHT DOOR: Discovery Title + GIGGLES Values + Wisdom Quote + 3 Icons + Girl Mascot -->
        <div class="door-panel">
          <div style="margin-left:20px;margin-top:20px;">
            <div style="font-size:12.5px;font-weight:800;letter-spacing:0.28em;color:#A67C32;">OPEN THE DOOR TO</div>
            <div style="font-size:48px;font-weight:900;color:#14315B;letter-spacing:-0.03em;margin-top:2px;line-height:1.05;">Discovery</div>
          </div>
          <div style="margin-top:34px;margin-left:20px;font-size:12.5px;font-weight:800;letter-spacing:0.30em;color:#A56B45;">
            CORE VALUES • G I G G L E S
          </div>
          <div style="margin-top:8px;margin-left:26px;display:flex;flex-direction:column;">
            {rv_html}
          </div>
          <div style="margin-top:26px;margin-left:24px;">
            {divider_ornament("#C5B089")}
          </div>
          <div style="margin-top:24px;margin-left:24px;font-size:12.5px;font-weight:800;letter-spacing:0.28em;color:#A67C32;">
            A PATH TO DISCOVERY
          </div>
          <div style="margin-top:12px;margin-left:24px;max-width:400px;font-size:27px;font-weight:800;line-height:1.28;letter-spacing:-0.02em;color:#14315B;">
            &ldquo;Every question opens<br>a door to <span style="color:#B46B43;">wisdom.</span>&rdquo;
          </div>
          <div style="margin-top:22px;margin-left:24px;display:flex;gap:28px;justify-content:center;">
            {right_medallions}
          </div>
          <div style="margin-top:auto;margin-left:16px;display:flex;flex-direction:column;align-items:center;">
            <img class="mascot" src="{girl_uri}" style="width:242px;margin-bottom:10px;" alt="Girl Mascot">
            <div style="padding:7px 18px;border-radius:999px;background:rgba(255,255,255,0.88);border:1px solid rgba(197,176,137,0.55);">
              <span class="motto">Play<span class="dot">•</span>Learn<span class="dot">•</span>Explore<span class="dot">•</span>Grow</span>
            </div>
          </div>
        </div>

      </div>
      <div class="glass-sheen"></div>
      <div class="center-seam"></div>
      <div class="handle-left"></div>
      <div class="handle-right"></div>
      <div class="push-left">{action_word}</div>
      <div class="push-right">{action_word}</div>
    </div>
  </div>

  <div class="footer-bar">
    <span>← LEFT DOOR (3 × 7 ft • Opens Inward)</span>
    <span class="footer-mid">{footer_mid}</span>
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
        im.save(out_jpg, "JPEG", quality=89, optimize=True)
        print(f"Saved {out_jpg.name} ({out_jpg.stat().st_size // 1024} KB)")


def build_both_sides_sheet(out_p: Path, in_p: Path, dest: Path):
    W, H = 2000, 1280
    canvas = Image.new("RGB", (W, H), (241, 239, 234))
    draw = ImageDraw.Draw(canvas)
    try:
        tf = ImageFont.truetype(str(INTER_FONT), 38)
        sf = ImageFont.truetype(str(INTER_FONT), 20)
    except Exception:
        tf = ImageFont.load_default()
        sf = ImageFont.load_default()
    draw.text((54, 28), "Hugs and Giggles — Combined Option 3 + Option 7 (Style C: Premium Academy)", fill=(13, 43, 107), font=tf)
    draw.text((54, 80), "Outside View (PUSH)  &  Inside View (PULL)  •  2 × (3 × 7 ft) Inward-Opening Glass Doors  •  Low-Res Preview", fill=(90, 106, 128), font=sf)

    cell_w, cell_h = 920, 1090
    for path, x in [(out_p, 54), (in_p, 1026)]:
        im = Image.open(path).convert("RGB")
        im.thumbnail((cell_w, cell_h), Image.Resampling.LANCZOS)
        ox = x + (cell_w - im.width) // 2
        oy = 132 + (cell_h - im.height) // 2
        draw.rounded_rectangle([x - 6, 126, x + cell_w + 6, 1228], radius=16, fill=(255, 255, 255), outline=(220, 222, 226), width=2)
        canvas.paste(im, (ox, oy))
    canvas.save(dest, "JPEG", quality=88, optimize=True)
    print(f"Saved {dest.name} ({dest.stat().st_size // 1024} KB)")


def update_gallery():
    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Hugs and Giggles — Front Glass Door Previews (Combined Opt 3 + 7)</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; background: #F1EFEA; color: #0D2B6B; padding: 26px; }
  header { max-width: 1360px; margin: 0 auto 22px; background: #FFF; border-radius: 18px; padding: 22px 28px; box-shadow: 0 6px 24px rgba(13,43,107,0.06); display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; }
  h1 { font-size: 24px; font-weight: 800; }
  p.sub { color: #5A6A80; font-size: 13.5px; margin-top: 4px; }
  .pill { background: #EBF4EE; color: #3E6B4D; font-size: 12px; font-weight: 800; padding: 8px 14px; border-radius: 999px; letter-spacing: 0.06em; }
  .hero { max-width: 1360px; margin: 0 auto 26px; background: #FFF; border-radius: 18px; padding: 20px; box-shadow: 0 8px 28px rgba(13,43,107,0.08); border: 2px solid #C5B08966; }
  .hero h2 { font-size: 19px; margin-bottom: 12px; color: #14315B; }
  .hero img { width: 100%; border-radius: 12px; display: block; cursor: zoom-in; }
  .pair { max-width: 1360px; margin: 0 auto 28px; display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 22px; }
  .card { background: #FFF; border-radius: 18px; padding: 18px; box-shadow: 0 6px 24px rgba(13,43,107,0.06); }
  .card h3 { font-size: 17px; margin-bottom: 4px; }
  .card p { font-size: 12.8px; color: #64748B; margin-bottom: 12px; }
  .card img { width: 100%; border-radius: 10px; display: block; border: 1px solid #ECEAE4; cursor: zoom-in; }
  .archive { max-width: 1360px; margin: 0 auto; background: #FFF; border-radius: 16px; padding: 18px 24px; font-size: 13.5px; color: #475569; box-shadow: 0 4px 14px rgba(13,43,107,0.05); line-height: 2; }
  .archive a { color: #0D2B6B; font-weight: 700; text-decoration: none; margin-right: 14px; }
  .archive a:hover { text-decoration: underline; }
</style>
</head>
<body>
  <header>
    <div>
      <h1>Hugs and Giggles — Combined Option 3 + Option 7 (Style C)</h1>
      <p class="sub">One-Word Classic Values + Keys to Wisdom (Open Storybook &amp; Icons) &nbsp;•&nbsp; Boy &amp; Girl Mascots &nbsp;•&nbsp; Outside (PUSH) &amp; Inside (PULL) Previews</p>
    </div>
    <span class="pill">SELECTED FUSION PREVIEW</span>
  </header>

  <div class="hero">
    <h2>Both Sides Together — Outside (PUSH) &amp; Inside (PULL)</h2>
    <a href="final_fusion_preview/Fusion_Opt3_Opt7_StyleC_BOTH_SIDES_SHEET.jpg" target="_blank">
      <img src="final_fusion_preview/Fusion_Opt3_Opt7_StyleC_BOTH_SIDES_SHEET.jpg" alt="Both sides sheet">
    </a>
  </div>

  <div class="pair">
    <div class="card">
      <h3>Outside Face — PUSH</h3>
      <p>Seen by parents &amp; kids arriving from outside (2 × 3×7 ft inward-opening doors)</p>
      <a href="final_fusion_preview/Fusion_Opt3_Opt7_StyleC_OUTSIDE_PUSH_PREVIEW.jpg" target="_blank">
        <img src="final_fusion_preview/Fusion_Opt3_Opt7_StyleC_OUTSIDE_PUSH_PREVIEW.jpg" alt="Outside PUSH">
      </a>
    </div>
    <div class="card">
      <h3>Inside Face — PULL</h3>
      <p>Seen from inside the campus when stepping out — crisp mirror-free typography!</p>
      <a href="final_fusion_preview/Fusion_Opt3_Opt7_StyleC_INSIDE_PULL_PREVIEW.jpg" target="_blank">
        <img src="final_fusion_preview/Fusion_Opt3_Opt7_StyleC_INSIDE_PULL_PREVIEW.jpg" alt="Inside PULL">
      </a>
    </div>
  </div>

  <div class="archive">
    <strong>Previous Previews:</strong><br>
    <a href="round2_previews/ALL_7_ROUND2_COMPARISON.jpg" target="_blank">Round 2 (All 7 Themes • Styles A–D)</a>
    <a href="previews/ALL_4_CONCEPTS_COMPARISON.jpg" target="_blank">Round 1 (4 Morning Thought Concepts)</a>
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

    out_jpg = OUT_DIR / "Fusion_Opt3_Opt7_StyleC_OUTSIDE_PUSH_PREVIEW.jpg"
    in_jpg = OUT_DIR / "Fusion_Opt3_Opt7_StyleC_INSIDE_PULL_PREVIEW.jpg"
    sheet_jpg = OUT_DIR / "Fusion_Opt3_Opt7_StyleC_BOTH_SIDES_SHEET.jpg"

    render_jpg(browser, build_fusion_html(font_uri=font_uri, logo_uri=logo_uri, boy_uri=boy_uri, girl_uri=girl_uri, side="OUTSIDE"), out_jpg)
    render_jpg(browser, build_fusion_html(font_uri=font_uri, logo_uri=logo_uri, boy_uri=boy_uri, girl_uri=girl_uri, side="INSIDE"), in_jpg)
    build_both_sides_sheet(out_jpg, in_jpg, sheet_jpg)
    update_gallery()


if __name__ == "__main__":
    main()

"""
Renders Hugs and Giggles — 16 Outside-Classroom Corridor Posters (3 x 3 ft).

Usage:
  python generate_corridor_posters.py --previews-only     # 1200x1200 px PNGs + OPEN_PREVIEWS.html
  python generate_corridor_posters.py --only 01 05        # Re-render specific posters
  python generate_corridor_posters.py --full-dpi 300      # Final 36x36 in @ 300 DPI JPGs (10,800x10,800 px)
"""

import argparse
import html
import subprocess
import tempfile
from pathlib import Path
from PIL import Image
import posters_builder as pb

BASE_DIR = Path(__file__).resolve().parent
PREVIEWS_DIR = BASE_DIR / "previews"
FINAL_DIR = BASE_DIR
CHROME_PATHS = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]


def find_browser() -> Path:
    for p in CHROME_PATHS:
        if p.exists():
            return p
    raise FileNotFoundError("Chrome or Edge executable not found.")


def render_html_to_png(browser: Path, html_path: Path, out_png: Path, scale: float = 1.0) -> None:
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        f"--force-device-scale-factor={scale}",
        "--window-size=1200,1200",
        "--virtual-time-budget=3500",
        f"--screenshot={out_png}",
        html_path.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if not out_png.exists():
        raise RuntimeError(f"Failed rendering {out_png.name}: {res.stderr}")


def write_gallery(entries: list[tuple[str, str]]) -> None:
    cards = ""
    for slug, title in entries:
        fn = f"{slug}_PREVIEW_1200x1200.png"
        cards += f"""
        <div class="card">
          <a href="previews/{fn}" target="_blank">
            <img src="previews/{fn}" alt="{html.escape(title)}"/>
          </a>
          <div class="meta">
            <b>{html.escape(title)}</b>
            <span>3 &times; 3 ft &bull; Preview 1200&times;1200 px</span>
          </div>
        </div>"""
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles — 16 Corridor Posters (3×3 ft) Previews</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;800;900&display=swap" rel="stylesheet"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Inter', Arial, sans-serif; background: #F1F5F9; color: #0D2B6B; padding: 30px 24px 60px; }}
  header {{ max-width: 1440px; margin: 0 auto 28px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 14px; }}
  header h1 {{ font-size: 30px; font-weight: 900; }}
  header p {{ color: #475569; font-weight: 600; margin-top: 4px; font-size: 15px; }}
  .pill {{ background: #F97316; color: #FFF; padding: 8px 18px; border-radius: 999px; font-weight: 800; font-size: 14px; }}
  .grid {{ max-width: 1440px; margin: 0 auto; display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 24px; }}
  .card {{ background: #FFF; border-radius: 22px; overflow: hidden; box-shadow: 0 10px 26px rgba(13,43,107,0.08); transition: transform .18s ease; }}
  .card:hover {{ transform: translateY(-4px); }}
  .card img {{ width: 100%; display: block; aspect-ratio: 1 / 1; object-fit: cover; }}
  .meta {{ padding: 14px 18px; }}
  .meta b {{ display: block; font-size: 16px; font-weight: 800; color: #0D2B6B; }}
  .meta span {{ display: block; font-size: 13px; color: #64748B; font-weight: 600; margin-top: 3px; }}
</style>
</head>
<body>
<header>
  <div>
    <h1>Hugs and Giggles &mdash; Outside-Classroom Corridor Posters (3 &times; 3 ft)</h1>
    <p>16 bespoke previews &bull; English-only &bull; No class/age labels &bull; Inter font &bull; Click any poster to view full size</p>
  </div>
  <div class="pill">PREVIEW STAGE &bull; Awaiting Approval</div>
</header>
<div class="grid">{cards}</div>
</body>
</html>"""
    (BASE_DIR / "OPEN_PREVIEWS.html").write_text(page, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--previews-only", action="store_true", default=True)
    ap.add_argument("--full-dpi", type=int, default=0, help="Export final 36x36 in JPGs at given DPI (e.g. 300)")
    ap.add_argument("--only", nargs="*", help="Filter posters by prefix e.g. 01 05")
    args = ap.parse_args()

    browser = find_browser()
    if args.full_dpi == 0:
        PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)

    selected = pb.ALL_POSTERS
    if args.only:
        selected = [p for p in pb.ALL_POSTERS if any(p[0].startswith(k) for k in args.only)]

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for slug, title, fn in selected:
            html_file = tmp_dir / f"{slug}.html"
            html_file.write_text(fn(), encoding="utf-8")

            if args.full_dpi > 0:
                FINAL_DIR.mkdir(parents=True, exist_ok=True)
                target_px = 36 * args.full_dpi
                tmp_png = tmp_dir / f"{slug}_hi.png"
                render_html_to_png(browser, html_file, tmp_png, scale=4.5)
                img = Image.open(tmp_png).convert("RGB")
                if img.size != (target_px, target_px):
                    img = img.resize((target_px, target_px), Image.Resampling.LANCZOS)
                out_jpg = FINAL_DIR / f"{slug}_36x36in_{args.full_dpi}DPI.jpg"
                img.save(out_jpg, "JPEG", quality=92, dpi=(args.full_dpi, args.full_dpi), optimize=True)
                size_mb = out_jpg.stat().st_size / (1024 * 1024)
                print(f"[FINAL] {out_jpg.name} ({target_px}x{target_px} px, {args.full_dpi} DPI, {size_mb:.2f} MB)", flush=True)
            else:
                out_png = PREVIEWS_DIR / f"{slug}_PREVIEW_1200x1200.png"
                render_html_to_png(browser, html_file, out_png, scale=1.0)
                im = Image.open(out_png)
                if im.size != (1200, 1200):
                    im = im.crop((0, 0, 1200, 1200))
                    im.save(out_png)
                print(f"[PREVIEW] {out_png.name} ({im.size[0]}x{im.size[1]})")

    if args.full_dpi == 0:
        write_gallery([(s, t) for s, t, _ in pb.ALL_POSTERS])
        print(f"[GALLERY] OPEN_PREVIEWS.html updated ({len(pb.ALL_POSTERS)} posters)")


if __name__ == "__main__":
    main()

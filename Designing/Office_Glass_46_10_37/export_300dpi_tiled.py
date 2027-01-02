"""
Bulletproof Tiled 300 DPI Exporter for Glass 1 (46x43 in) and Glass 3 (37x43 in).
Avoids Chrome headless large-canvas blank-layer bug by rendering small crisp tiles
at exact dsf=7.5 (300 DPI from 40 px/in logical layout) and stitching seamlessly.
"""

import shutil
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image

import generate_ss_glass_panels as g

Image.MAX_IMAGE_PIXELS = None
PRINT_DIR = Path(__file__).resolve().parent / "print"
DSF = 7.5  # 40 px/in * 7.5 = 300 DPI exact


def render_tiled_300dpi(browser: str, name: str, w: int, h: int, inner_html: str, cols: int, rows: int) -> None:
    out_jpg = PRINT_DIR / f"{name}_PRINT_300DPI.jpg"
    full_w = int(round(w * DSF))
    full_h = int(round(h * DSF))
    assert w % cols == 0 and h % rows == 0, f"Size {w}x{h} must divide evenly by {cols}x{rows}"
    tw = w // cols
    th = h // rows
    ptw = int(round(tw * DSF))
    pth = int(round(th * DSF))

    print(f"Rendering {out_jpg.name}: {full_w} x {full_h} px in {cols}x{rows} tiles ({ptw} x {pth} each)...")
    canvas = Image.new("RGB", (full_w, full_h), g.BG_RGB)

    tmp_dir = Path(tempfile.mkdtemp(prefix="hg_tile_"))
    try:
        for r in range(rows):
            for c in range(cols):
                ox, oy = c * tw, r * th
                html_str = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  {g.fonts_import()}
  * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  html, body {{
    width: {tw}px; height: {th}px; overflow: hidden;
    background: {g.BG_HEX}; color: #3E301F;
    -webkit-font-smoothing: antialiased;
  }}
  .viewport {{ position: relative; width: {tw}px; height: {th}px; overflow: hidden; background: {g.BG_HEX}; }}
  .stage {{
    position: absolute; left: {-ox}px; top: {-oy}px;
    width: {w}px; height: {h}px;
    background: {g.BG_HEX};
    overflow: hidden;
  }}
  .wash {{ position: absolute; border-radius: 50%; pointer-events: none; }}
</style></head>
<body><div class="viewport"><div class="stage">{inner_html}</div></div></body></html>"""
                html_file = tmp_dir / f"t_{r}_{c}.html"
                out_png = tmp_dir / f"t_{r}_{c}.png"
                html_file.write_text(html_str, encoding="utf-8")

                profile = tempfile.mkdtemp(prefix="hg_ch_")
                try:
                    subprocess.run(
                        [
                            browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                            f"--user-data-dir={profile}",
                            "--virtual-time-budget=12000",
                            f"--window-size={tw},{th}",
                            f"--force-device-scale-factor={DSF}",
                            f"--screenshot={out_png}",
                            html_file.as_uri(),
                        ],
                        check=True, timeout=180,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    )
                finally:
                    shutil.rmtree(profile, ignore_errors=True)

                tile = Image.open(out_png).convert("RGB")
                if tile.size != (ptw, pth):
                    raise RuntimeError(f"Tile ({r},{c}) got {tile.size}, expected {ptw}x{pth}")
                canvas.paste(tile, (c * ptw, r * pth))
                print(f"  tile ({r},{c}) ok | std={np.array(tile, dtype=float).std():.1f}")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # Save true 300 DPI JPEG
    canvas.save(out_jpg, quality=92, optimize=True, subsampling=0, dpi=(300, 300))
    mb = out_jpg.stat().st_size / (1024 * 1024)
    arr = np.array(canvas.resize((400, 400)), dtype=float)
    print(f"SAVED {out_jpg.name}: {canvas.size} @ 300 DPI, {mb:.2f} MB | std={arr.std():.2f}")


def main() -> None:
    PRINT_DIR.mkdir(parents=True, exist_ok=True)
    browser = g.find_browser()
    rainbow = g.ART_DIR / "ss1_rainbow_clean.png"
    lotus = g.ART_DIR / "ss1_lotus_hills_clean.png"
    flowers = g.ART_DIR / "ss2_bottom_flowers_clean.png"
    ss3_tree = g.ART_DIR / "ss3_pencil_tree_clean.png"
    logo_uri = g.b64_uri(g.LOGO_PATH)

    g1_inner = g.build_glass1_inner(logo_uri, g.b64_uri(rainbow), g.b64_uri(lotus))
    g3_inner = g.build_glass3_inner(logo_uri, g.b64_uri(ss3_tree), g.b64_uri(flowers))

    render_tiled_300dpi(browser, "Glass_1_SS1_46x43in", g.G1_W, g.G1_H, g1_inner, cols=4, rows=4)
    render_tiled_300dpi(browser, "Glass_3_SS3_37x43in", g.G3_W, g.G3_H, g3_inner, cols=4, rows=4)
    print("TILED 300 DPI DONE!")


if __name__ == "__main__":
    main()

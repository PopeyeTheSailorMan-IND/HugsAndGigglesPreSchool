"""Export the 6 approved V2 Creative Playgroup posters at exact 44x44 in @ 300 DPI
(13,200 x 13,200 px JPEG, dpi=(300, 300), quality=92, subsampling=0).

Renders each approved HTML in headless Chrome at 5x supersampling (6,000 x 6,000 px)
so all Inter typography, SVG shapes, dashed strokes, and transparent cutouts are
razor-sharp, then Lanczos-resamples cleanly to exact 13,200 x 13,200 px @ 300 DPI.
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent.parent  # Designing/Classroom_Posters_44x44
PG_DIR = ROOT_DIR / "Playgroup"
PREV_DIR = PG_DIR / "V2_Creative_Previews"

TARGET_PX = 13200  # 44 in * 300 DPI
DSF = 5            # 1200 * 5 = 6000 x 6000 native Chrome supersample

JOBS = [
    ("1_Alphabet_A_to_Z_Creative_PREVIEW.html", "1_Alphabet_A_to_Z_44x44in_300DPI.jpg"),
    ("2_Numbers_1_to_10_Creative_PREVIEW.html", "2_Count_1_to_10_44x44in_300DPI.jpg"),
    ("3_Fun_With_Shapes_Creative_PREVIEW.html", "3_Shapes_All_Around_44x44in_300DPI.jpg"),
    ("4_Pre_Writing_Patterns_Creative_PREVIEW.html", "4_Trace_and_Play_Lines_44x44in_300DPI.jpg"),
    ("5_Yummy_Fruits_Creative_PREVIEW.html", "5_Yummy_Fruits_44x44in_300DPI.jpg"),
    ("6_Healthy_Vegetables_Creative_PREVIEW.html", "6_Healthy_Vegetables_44x44in_300DPI.jpg"),
]


def find_browser() -> str:
    for c in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ):
        if os.path.exists(c):
            return c
    raise FileNotFoundError("Chrome/Edge not found.")


def render_png(browser: str, html_path: Path, png_out: Path) -> None:
    profile = tempfile.mkdtemp(prefix="hg_300dpi_")
    try:
        if png_out.exists():
            png_out.unlink()
        subprocess.run(
            [
                browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                f"--user-data-dir={profile}",
                f"--force-device-scale-factor={DSF}",
                "--window-size=1200,1200",
                "--virtual-time-budget=10000",
                f"--screenshot={png_out}",
                html_path.as_uri(),
            ],
            check=True, timeout=180,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def main():
    browser = find_browser()
    tmp_dir = Path(tempfile.mkdtemp(prefix="hg_pg_300_"))
    try:
        for i, (src_html, out_jpg) in enumerate(JOBS, start=1):
            html_path = PREV_DIR / src_html
            tmp_png = tmp_dir / f"raw_{i}.png"
            final_jpg = PG_DIR / out_jpg

            render_png(browser, html_path, tmp_png)
            with Image.open(tmp_png) as raw:
                rgb = raw.convert("RGB")
                hi = rgb.resize((TARGET_PX, TARGET_PX), Image.Resampling.LANCZOS)
                hi.save(
                    final_jpg,
                    "JPEG",
                    quality=92,
                    subsampling=0,
                    dpi=(300, 300),
                    optimize=True,
                )
            if tmp_png.exists():
                tmp_png.unlink()
            mb = final_jpg.stat().st_size / (1024 * 1024)
            print(f"DONE {i}/6: {out_jpg} | {TARGET_PX}x{TARGET_PX} px @ 300 DPI | {mb:.2f} MB", flush=True)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()

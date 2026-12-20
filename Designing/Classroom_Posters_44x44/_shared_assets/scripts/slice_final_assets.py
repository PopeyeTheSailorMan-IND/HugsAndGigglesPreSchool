"""Slice the 4 final storybook sprite sheets (31 items) into _shared_assets/items/."""
from collections import deque
from pathlib import Path
import shutil
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
SHARED_DIR = SCRIPT_DIR.parent
SHEETS_DIR = SHARED_DIR / "sheets"
ITEMS_DIR = SHARED_DIR / "items"
ARTIFACT_DIR = Path(r"C:\Users\Dell\.gemini\antigravity\brain\0bf97a1b-e99f-40d0-8599-7d803d188fcb")

SHEETS = {
    "swar_sheet": ("hindi_vowels_sprite_sheet_3x3_1797774917297.jpg", 3, 3, [
        "hi_imli", "hi_eekh", "hi_oon",
        "hi_rishi", "hi_edi", "hi_ainak",
        "hi_okhli", "hi_aurat", "az2_key",
    ]),
    "az_missing_1": ("preschool_storybook_sprite_sheet_3x3_1797774913322.jpg", 3, 3, [
        "az2_ant", "az2_eagle", "az2_igloo",
        "az2_ink", "az2_jam", "az2_jeep",
        "az2_net", "az2_nut", "az2_quill",
    ]),
    "az_missing_2": ("phonics_q_to_y_sprite_sheet_1797774916778.jpg", 3, 3, [
        "az2_quilt", "az2_unicorn", "az2_urn",
        "az2_vase", "az2_violin", "az2_whale",
        "az2_xmas_tree", "az2_yacht", "az2_yoyo",
    ]),
    "az_missing_3": ("preschool_sprite_sheet_xray_zip_zero_starfish_1797774915553.jpg", 2, 2, [
        "az2_xray", "az2_zip",
        "az2_zero", "az2_starfish",
    ]),
}


def is_bg(r, g, b, thresh=236, sat_max=22):
    return min(r, g, b) >= thresh and (max(r, g, b) - min(r, g, b)) <= sat_max


def remove_white_bg(im: Image.Image) -> Image.Image:
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    visited = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if not visited[y * w + x] and is_bg(r, g, b):
                visited[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, _ = px[x, y]
            if not visited[y * w + x] and is_bg(r, g, b):
                visited[y * w + x] = 1
                q.append((x, y))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    r, g, b, _ = px[nx, ny]
                    if is_bg(r, g, b, thresh=234, sat_max=24):
                        visited[idx] = 1
                        q.append((nx, ny))
    for y in range(h):
        row = y * w
        for x in range(w):
            if visited[row + x]:
                px[x, y] = (255, 255, 255, 0)
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if not visited[y * w + x]:
                r, g, b, _ = px[x, y]
                if min(r, g, b) >= 215 and (max(r, g, b) - min(r, g, b)) <= 28:
                    if (visited[y * w + x - 1] or visited[y * w + x + 1]
                            or visited[(y - 1) * w + x] or visited[(y + 1) * w + x]):
                        lum = (r + g + b) / 3.0
                        a = int(max(0, min(255, (248 - lum) / 35.0 * 255)))
                        px[x, y] = (r, g, b, a)
    bbox = im.getchannel("A").getbbox()
    if bbox:
        pad = 6
        im = im.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                      min(w, bbox[2] + pad), min(h, bbox[3] + pad)))
    return im


def main():
    total = 0
    for key, (src_name, cols, rows, names) in SHEETS.items():
        src = ARTIFACT_DIR / src_name
        dst = SHEETS_DIR / f"{key}.jpg"
        shutil.copy2(src, dst)
        im = Image.open(dst).convert("RGB")
        W, H = im.size
        cw, ch = W / cols, H / rows
        for idx, name in enumerate(names):
            r, c = divmod(idx, cols)
            cell = im.crop((int(round(c * cw)), int(round(r * ch)),
                            int(round((c + 1) * cw)), int(round((r + 1) * ch))))
            remove_white_bg(cell).save(ITEMS_DIR / f"{name}.png", "PNG")
            total += 1
        print(f"Sliced {key} ({cols}x{rows})", flush=True)
    print(f"Total sliced: {total}", flush=True)


if __name__ == "__main__":
    main()

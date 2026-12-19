"""Slice all 12 Batch-3 storybook sprite sheets (72 items) into _shared_assets/items/
with edge flood-fill transparency so interior whites stay 100% opaque and crisp.
"""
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
    "flowers_1": ("preschool_flowers_sprite_sheet_1797686077877.jpg", 3, 2, [
        "fl_lotus", "fl_rose", "fl_sunflower",
        "fl_marigold", "fl_jasmine", "fl_hibiscus",
    ]),
    "flowers_2": ("preschool_flowers_sprite_sheet_1797686075007.jpg", 3, 2, [
        "fl_tulip", "fl_daisy", "fl_lily",
        "fl_lavender", "fl_daffodil", "fl_orchid",
    ]),
    "domestic_1": ("farm_animals_sprite_sheet_1797686081097.jpg", 3, 2, [
        "dom_cow", "dom_horse", "dom_goat",
        "dom_sheep", "dom_buffalo", "dom_hen",
    ]),
    "domestic_2": ("farm_animals_sprite_sheet_1797686086308.jpg", 3, 2, [
        "dom_duck", "dom_donkey", "dom_pig",
        "dom_rooster", "dom_camel", "dom_turkey",
    ]),
    "wild_1": ("animal_sprite_sheet_1797686137179.jpg", 3, 2, [
        "wld_giraffe", "wld_monkey", "wld_bear",
        "wld_deer", "wld_fox", "wld_hippo",
    ]),
    "wild_2": ("storybook_animals_sprite_sheet_2_1797686137820.jpg", 3, 2, [
        "wld_rhino", "wld_kangaroo", "wld_panda",
        "wld_crocodile", "wld_owl", "wld_snake",
    ]),
    "transport_1": ("preschool_vehicles_sprite_sheet_1797686137626.jpg", 3, 2, [
        "tr_airplane", "tr_helicopter", "tr_balloon",
        "tr_rocket", "tr_bus", "tr_train",
    ]),
    "transport_2": ("vehicles_sprite_sheet_1797686141360.jpg", 3, 2, [
        "tr_bicycle", "tr_auto", "tr_truck",
        "tr_sailboat", "tr_ship", "tr_submarine",
    ]),
    "homes_1": ("animal_homes_sprite_sheet_1797686178022.jpg", 3, 2, [
        "hm_kennel", "hm_barn", "hm_stable",
        "hm_den", "hm_beehive", "hm_burrow",
    ]),
    "homes_2": ("animal_homes_sprite_sheet_v2_1797686206664.jpg", 3, 2, [
        "hm_pond", "hm_web", "hm_coop",
        "hm_anthill", "hm_fishbowl", "hm_hollow",
    ]),
    "babies_1": ("baby_animals_sprite_sheet_1797686183881.jpg", 3, 2, [
        "bb_calf", "bb_foal", "bb_kid",
        "bb_lamb", "bb_duckling", "bb_chick",
    ]),
    "babies_2": ("baby_animals_sprite_sheet_1797686195753.jpg", 3, 2, [
        "bb_cub", "bb_ele_calf", "bb_fawn",
        "bb_joey", "bb_piglet", "bb_bear_cub",
    ]),
}


def is_bg_pixel(r: int, g: int, b: int, thresh: int = 236, sat_max: int = 22) -> bool:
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
            if not visited[y * w + x] and is_bg_pixel(r, g, b):
                visited[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, _ = px[x, y]
            if not visited[y * w + x] and is_bg_pixel(r, g, b):
                visited[y * w + x] = 1
                q.append((x, y))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    r, g, b, _ = px[nx, ny]
                    if is_bg_pixel(r, g, b, thresh=234, sat_max=24):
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
        dst_sheet = SHEETS_DIR / f"{key}.jpg"
        shutil.copy2(src, dst_sheet)
        im = Image.open(dst_sheet).convert("RGB")
        W, H = im.size
        cw, ch = W / cols, H / rows
        for idx, name in enumerate(names):
            r, c = divmod(idx, cols)
            cell = im.crop((int(round(c * cw)), int(round(r * ch)),
                            int(round((c + 1) * cw)), int(round((r + 1) * ch))))
            remove_white_bg(cell).save(ITEMS_DIR / f"{name}.png", "PNG")
            total += 1
        print(f"Sliced {key} ({cols}x{rows})", flush=True)
    print(f"Total new transparent items: {total}", flush=True)


if __name__ == "__main__":
    main()

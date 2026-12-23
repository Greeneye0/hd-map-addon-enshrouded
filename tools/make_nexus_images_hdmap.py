"""Nexus images for HD Map and Mini Map (Nexus 515), shown as the stand-alone mod it is (2026-12-22): every shot is the
game's own World Map with only this mod installed; The Worst Map Mod appears in one image, as an option.
Same look as the map mod's images: the callout helpers of its make_nexus_images.py (Georgia, gold boxes).
Raw shots: raw6 (stand-alone, 2560x1600); raw4 for the base photo pair and the map mod's pins."""
import os

MAPMOD = "C:/mods/enshrouded/UnlockMapMarkers/"
src = open(MAPMOD + "tools/make_nexus_images.py", encoding="utf-8").read()
exec(src[: src.index("# 00 header banner")])  # GOLD, font, callout, ring, save, ...
D = MAPMOD + "dist/nexus/hd-map-addon/"
OUT = os.environ.get("HD_OUT", D + "images/").rstrip("/") + "/"
os.makedirs(OUT, exist_ok=True)
CLEAN = (400, 210, 2560, 1450)  # without the game's tabs, hints and the stats at the left
FULL = (0, 0, 2560, 1600)
TITLE, SUB = "HD MAP & MINIMAP", "E M B E R V A L E   F R O M   A B O V E"


def raw(name, crop=CLEAN, folder="raw6"):
    im = Image.open(f"{D}{folder}/{name}.png").convert("RGB").crop(crop)
    im = ImageEnhance.Contrast(im).enhance(1.05)
    return ImageEnhance.Color(im).enhance(1.05).convert("RGBA")


def tag(im, x, y, text, size=46):
    return callout(im, x, y, text, None, size=size)


def foot(im, title, sub=None, size=44):
    """a callout at the bottom left"""
    return callout(im, 36, im.height - int(size * (2.45 if sub else 1.55)) - 30, title, sub, size=size)


def split(parts, title=None, sub=None):
    """pictures side by side with a gold seam: [(image, label), ...]"""
    h = parts[0][0].height
    out = Image.new("RGBA", (sum(p.width for p, _ in parts) + 8 * (len(parts) - 1), h), GOLD + (255,))
    x = 0
    for p, label in parts:
        out.paste(p, (x, 0))
        tag(out, x + 34, 28, label)
        x += p.width + 8
    if title: foot(out, title, sub)
    return out


def half(name, x0=560, w=1290, folder="raw6"):
    return raw(name, (x0, 210, x0 + w, 1450), folder)


# 01 ------------------------------------------------------------------------------------------------
im = split([(half("w_off"), "The game's map"), (half("w_on"), "HD Map")],
           "Works on its own", "The game's own World Map, with a photo of the real land in it")
save(im, "01-hd-off-on.jpg", 2400)

# 02 ------------------------------------------------------------------------------------------------
im = raw("w_closest", (400, 300, 2400, 1450))
callout(im, 36, 28, "Zoom in: trees, paths, rooftops", "An Ancient Spire from straight above", size=46)
save(im, "02-zoomed-in.jpg", 2400)

# 03 day and night ----------------------------------------------------------------------------------
im = split([(half("w_on"), "Day"), (half("w_night"), "Night")],
           "Day and Night Map", "Dark at nightfall, light at dawn, by the game's clock. Off by default.")
save(im, "03-day-night.jpg", 2400)

# 04 the game's own map screen, untouched -----------------------------------------------------------
im = raw("w_fog", FULL)
callout(im, 470, 200, "Your map stays your map", "The game's markers, filter and fog of war are all still there", size=46)
save(im, "04-your-map.jpg", 2400)

# 05 Shroud by Flame level --------------------------------------------------------------------------
im = split([(raw("w_on", (1230, 300, 2310, 1450)), "Flame level 1"), (raw("w_flame4", (1230, 300, 2310, 1450)), "Flame level 4")],
           "Rose is deadly Shroud, blue-gray isn't", "It follows your Flame level")
save(im, "05-shroud-flame-level.jpg", 2400)

# 06 Shroud on the Map ------------------------------------------------------------------------------
a, b, c = (raw(n, (880, 210, 1660, 1450)) for n in ("s_100", "s_50", "s_0"))
im = split([(a, "100%"), (b, "50%"), (c, "0%")], "Shroud on the Map", "Choose how much of the Shroud the map shows")
save(im, "06-shroud-on-map.jpg", 2400)

# 07 minimap ----------------------------------------------------------------------------------------
im = raw("mm_day", FULL)
ring(im, (2012, 80, 2548, 706))
callout(im, 1130, 250, "A minimap on your HUD", "Move it, resize it, zoom it. Turn it on in Settings.", target=(2008, 306), size=46, anchor_side="right")
save(im, "07-minimap.jpg", 2400)

# 08 settings ---------------------------------------------------------------------------------------
im = raw("s_100", (0, 100, 1960, 1450))
ring(im, (44, 361 - 100, 858, 1412 - 100))
callout(im, 980, 330, "Its own Settings", "Click the small cog, or press Shift + Alt + M", target=(864, 384), size=46, anchor_side="left")
save(im, "08-settings.jpg", 2400)

# 09 base photo -------------------------------------------------------------------------------------
im = split([(half("base_before", 590, 1250, "raw4"), "Before"), (half("base_after", 590, 1250, "raw4"), "After")],
           "Your base, on the map", "Photographed from above when you open the map in your base")
save(im, "09-base-photo.jpg", 2400)

# 10 three regions ----------------------------------------------------------------------------------
im = split([(raw(n, (x, 210, x + 820, 1450)), t) for n, x, t in
            (("w_closest", 870, "Springlands"), ("w_desert", 700, "Kindlewastes"), ("w_cold", 1000, "Albaneve Summits"))],
           "All of Embervale", "10 km by 10 km, photographed in the game")
save(im, "10-regions.jpg", 2400)

# 11 the map mod, as an option ----------------------------------------------------------------------
im = raw("w_pins", (400, 215, 2560, 1440), "raw4")
callout(im, 36, 28, "Optional: with The Worst Map Mod", "Its pins, roads and filters draw on top of the same photo", size=46)
save(im, "11-with-worst-map-mod.jpg", 2400)


def titled(im, cy, big, small, sub=True):
    """the banner's title block, centred at height cy"""
    cx = im.width // 2
    shade = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x in range(im.width):
        a = int(200 * max(0.0, 1 - abs(x - cx) / (im.width * 0.42)) ** 0.8)
        for y in range(0, im.height, 4):
            near = max(0.0, 1 - max(0.0, abs(y - cy - big * 0.3) - big * 1.1) / (big * 1.5))
            sd.rectangle((x, y, x, y + 3), fill=(14, 12, 18, int(a * near)))
    im.alpha_composite(shade)
    d = ImageDraw.Draw(im)
    ft = font(True, big)
    w = d.textlength(TITLE, font=ft)
    top = cy - int(big * 0.62)
    d.text((cx - w / 2 + 4, top + 5), TITLE, font=ft, fill=(0, 0, 0, 200))
    d.text((cx - w / 2, top), TITLE, font=ft, fill=HOT + (255,))
    rules = [top - int(big * 0.24), top + int(big * (1.9 if sub else 1.36))]
    if sub:
        fs = font(False, small)
        d.text((cx - d.textlength(SUB, font=fs) / 2, top + int(big * 1.36)), SUB, font=fs, fill=TXT + (255,))
    k = big / 132
    for y0 in rules:
        d.line((cx - 520 * k, y0, cx - 40 * k, y0), fill=GOLD + (230,), width=3)
        d.line((cx + 40 * k, y0, cx + 520 * k, y0), fill=GOLD + (230,), width=3)
        d.polygon([(cx, y0 - 16 * k), (cx + 16 * k, y0), (cx, y0 + 16 * k), (cx - 16 * k, y0)], outline=GOLD + (255,), width=3)


# 00: the description's banner, the listing's tile, and the page header (Nexus covers its lower part)
im = raw("w_cold", (700, 620, 2420, 1050)).resize((2400, 600), Image.LANCZOS)
titled(im, 262, 132, 40); save(im, "00-header.jpg")
im = raw("w_closest", (420, 300, 2120, 1256)).resize((1920, 1080), Image.LANCZOS)
titled(im, 860, 132, 40); save(im, "00-preview-16x9.jpg")
im = raw("w_cold", (700, 620, 2420, 1112)).resize((1300, 372), Image.LANCZOS)
titled(im, 105, 84, 0, sub=False); save(im, "00-nexus-header.jpg")


# cards: each listing's link to the other -----------------------------------------------------------
def card(preview, name, line, out):
    W, PH, pad = 900, 506, 30
    pic = Image.open(preview).convert("RGB").resize((W, PH), Image.LANCZOS)
    ft, fa, fs = font(True, 40), font(False, 24), font(False, 27)
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))

    def wrap(text, f, width):
        rows, cur = [], ""
        for word in text.split():
            if probe.textlength((cur + " " + word).strip(), font=f) <= width: cur = (cur + " " + word).strip()
            else: rows.append(cur); cur = word
        return rows + [cur]

    title, body = wrap(name, ft, W - pad * 2), wrap(line, fs, W - pad * 2)
    im = Image.new("RGB", (W, PH + 26 + len(title) * 50 + 40 + len(body) * 36 + 84), (24, 22, 30))
    im.paste(pic, (0, 0))
    d = ImageDraw.Draw(im)
    y = PH + 22
    for row in title: d.text((pad, y), row, font=ft, fill=HOT); y += 50
    d.text((pad, y + 2), "by GreeneyeDS  ·  Enshrouded  ·  Nexus Mods", font=fa, fill=(170, 164, 150)); y += 44
    for row in body: d.text((pad, y), row, font=fs, fill=TXT); y += 36
    btn = "Open the mod's page  >"
    bw = int(d.textlength(btn, font=fa)) + 36
    d.rounded_rectangle((pad, y + 14, pad + bw, y + 60), radius=8, fill=(44, 38, 30), outline=GOLD, width=2)
    d.text((pad + 18, y + 22), btn, font=fa, fill=HOT)
    d.rounded_rectangle((1, 1, W - 2, im.height - 2), radius=6, outline=GOLD, width=3)
    im.save(OUT + out, quality=92)
    print(out, im.size)


card(MAPMOD + "dist/nexus/images/00-preview-16x9.jpg", "In Game Map Markers and Mini Map - The Worst Map Mod",
     "Optional. Every marker on the World Map, a Map Key & Filters panel, Find on the map and dungeon maps, drawn over the HD Map.",
     "card-worst-map-mod.jpg")

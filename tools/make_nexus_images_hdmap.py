"""Nexus images for the HD Map add-on (HD Map and Minimap - The Worst Addon). Same look as the map mod's images:
reuses the callout helpers of make_nexus_images.py (Georgia, gold boxes). Raw shots: dist/nexus/hd-map-addon/raw."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "make_nexus_images.py"), encoding="utf-8").read()
exec(src[: src.index("# 00 header banner")])  # GOLD, font, callout, ring, wordmark, save, ...
RAW = "C:/mods/enshrouded/UnlockMapMarkers/dist/nexus/hd-map-addon/raw/"
OUT = "C:/mods/enshrouded/UnlockMapMarkers/dist/nexus/hd-map-addon/images/"
os.makedirs(OUT, exist_ok=True)
CROP = (400, 125, 2560, 1440)  # without the game's top bar, key hints and the stats at the left


def raw(name, crop=CROP):
    im = Image.open(RAW + name + ".png").convert("RGB").crop(crop)
    im = ImageEnhance.Contrast(im).enhance(1.05)
    return ImageEnhance.Color(im).enhance(1.05).convert("RGBA")


def mark(im, x=None, y=None):
    wordmark(im, x=x, y=y, sub="HD Map and Minimap add-on")


def tag(im, x, y, text, size=44):
    """a title plate (no sub line)"""
    return callout(im, x, y, text, None, size=size)


def split(a, b, la, lb, title=None, sub=None):
    """both side by side, with a gold seam"""
    w, h = a.size
    out = Image.new("RGBA", (w * 2 + 8, h), GOLD + (255,))
    out.paste(a, (0, 0)); out.paste(b, (w + 8, 0))
    tag(out, 36, 30, la); tag(out, w + 8 + 36, 30, lb)
    if title: callout(out, 36, h - 150, title, sub, size=40)
    return out


def half(name, x0=560, w=1300):  # the middle of a shot, for side-by-side pairs
    return raw(name, (x0, 125, x0 + w, 1440))


# 01 the game's map and the HD Map ---------------------------------------------------------------
im = split(half("w_hd_off"), half("w_hd_on"), "The game's map", "HD Map")
mark(im, x=im.width - 680, y=im.height - 128)
save(im, "01-hd-off-on.jpg", 2400)

# 02 zoomed in -----------------------------------------------------------------------------------
im = raw("w_close")
callout(im, 40, 30, "Zoom all the way in", "2 pixels a meter: trees, paths, roofs, an Ancient Spire from above", size=46)
mark(im)
save(im, "02-zoomed-in.jpg", 2400)

# 03 Shroud by Flame level -----------------------------------------------------------------------
im = split(half("w_flame1"), half("w_flame4"), "Flame level 1", "Flame level 4")
h = im.height
callout(im, 36, h - 150, "Rose is deadly Shroud, gray isn't", None, size=44)
save(im, "03-shroud-flame-level.jpg", 2400)

# 04 roads ---------------------------------------------------------------------------------------
im = split(half("w_roads_off"), half("w_roads_on"), "Roads off", "Roads on",
           "The map mod's layers draw on top", "roads, water, level areas, regions, fog of war")
save(im, "04-roads.jpg", 2400)

# 05 pins ----------------------------------------------------------------------------------------
im = raw("w_pins")
callout(im, 40, 30, "Every pin, on the photo", "spires, altars, vaults, towns, bosses and roads over the HD Map", size=46)
mark(im)
save(im, "05-pins.jpg", 2400)

# 06 the whole world -----------------------------------------------------------------------------
im = raw("w_all_user", (300, 100, 2000, 1132))  # the user's own shot (2000 px wide): the whole map in its frame on the desk
im = im.resize((2400, round(im.height * 2400 / im.width)), Image.LANCZOS)
callout(im, 24, 22, "All of Embervale", "10 km by 10 km, shot in the game from straight above", size=38)
mark(im, y=im.height - 128)
save(im, "06-whole-world.jpg", 2400)

# 07 minimap -------------------------------------------------------------------------------------
MM = (1990, 280, 2550, 905)
tiles = [("mm_off", "HD Map off"), ("mm_on", "HD Map on"), ("mm_out", "Zoomed out"), ("mm_in", "Zoomed in")]
tw, th = 1120, 1250
im = Image.new("RGBA", (tw * 4 + 24, th), GOLD + (255,))
for n, (name, label) in enumerate(tiles):
    t = Image.open(RAW + name + ".png").convert("RGB").crop(MM).resize((tw, th), Image.LANCZOS).convert("RGBA")
    im.paste(t, (n * (tw + 8), 0))
    tag(im, n * (tw + 8) + 30, 26, label, size=56)
save(im, "07-minimap.jpg", 2400)

# 00 banner (description top) --------------------------------------------------------------------
im = raw("w_hd_on", (300, 420, 2500, 970)).resize((2400, 600), Image.LANCZOS)
shade = Image.new("RGBA", im.size, (0, 0, 0, 0))
sd = ImageDraw.Draw(shade)
for x in range(im.width):
    a = int(200 * max(0.0, 1 - abs(x - 1200) / 1000) ** 0.8)
    sd.line((x, 0, x, im.height), fill=(14, 12, 18, a))
im.alpha_composite(shade)
d = ImageDraw.Draw(im)
ft = font(True, 132)
title = "HD MAP & MINIMAP"
tw_ = d.textlength(title, font=ft)
d.text((1200 - tw_ / 2 + 4, 190 + 5), title, font=ft, fill=(0, 0, 0, 200))
d.text((1200 - tw_ / 2, 190), title, font=ft, fill=HOT + (255,))
sub = "T H E   W O R S T   A D D O N"
fs = font(False, 40)
sw = d.textlength(sub, font=fs)
d.text((1200 - sw / 2, 370), sub, font=fs, fill=TXT + (255,))
for y0 in (158, 440):
    d.line((1200 - 520, y0, 1200 - 40, y0), fill=GOLD + (230,), width=3)
    d.line((1200 + 40, y0, 1200 + 520, y0), fill=GOLD + (230,), width=3)
    d.polygon([(1200, y0 - 16), (1216, y0), (1200, y0 + 16), (1184, y0)], outline=GOLD + (255,), width=3)
save(im, "00-header.jpg")


def titled(im, cy, big, small, sub=True):
    """the banner's title block, centred at height cy"""
    cx = im.width // 2
    shade = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x in range(im.width):
        a = int(200 * max(0.0, 1 - abs(x - cx) / (im.width * 0.42)) ** 0.8)
        sd.line((x, 0, x, im.height), fill=(14, 12, 18, a))
    im.alpha_composite(shade)
    d = ImageDraw.Draw(im)
    ft = font(True, big)
    title = "HD MAP & MINIMAP"
    w = d.textlength(title, font=ft)
    top = cy - int(big * 0.62)
    d.text((cx - w / 2 + 4, top + 5), title, font=ft, fill=(0, 0, 0, 200))
    d.text((cx - w / 2, top), title, font=ft, fill=HOT + (255,))
    rules = [top - int(big * 0.24)]
    if sub:
        s = "T H E   W O R S T   A D D O N"
        fs = font(False, small)
        d.text((cx - d.textlength(s, font=fs) / 2, top + int(big * 1.36)), s, font=fs, fill=TXT + (255,))
        rules.append(top + int(big * 1.9))
    else:
        rules.append(top + int(big * 1.36))
    k = big / 132
    for y0 in rules:
        d.line((cx - 520 * k, y0, cx - 40 * k, y0), fill=GOLD + (230,), width=3)
        d.line((cx + 40 * k, y0, cx + 520 * k, y0), fill=GOLD + (230,), width=3)
        d.polygon([(cx, y0 - 16 * k), (cx + 16 * k, y0), (cx, y0 + 16 * k), (cx - 16 * k, y0)], outline=GOLD + (255,), width=3)


# preview (the listing's tile), 16:9, the banner's look
im = raw("w_hd_on", (520, 196, 2500, 1310)).resize((1920, 1080), Image.LANCZOS)  # under the coordinate box and the Map Key bar
titled(im, 500, 132, 40)
save(im, "00-preview-16x9.jpg")

# Nexus page header 1300x372: wordmark in the top 55%, no subtitle (Nexus covers the rest)
im = raw("w_hd_on", (300, 420, 2500, 1050)).resize((1300, 372), Image.LANCZOS)
titled(im, 105, 84, 0, sub=False)
save(im, "00-nexus-header.jpg")

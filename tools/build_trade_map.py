#!/usr/bin/env python3
"""Draws the map of the trade routes of the Uruk expansion: maps/trade.<lang>.png and the picture of the knowledge card
media/knowledge/trade_roads.jpg (written by this tool; do not edit).

Land and sea are the world of the disk, the Euphrates and Tigris come from rivers/*.yaml and the routes from
tools/data/trade_routes.json (tools/digitize_trade_routes.py). The drawing is our own.
"""
import json
import os

from PIL import Image, ImageDraw, ImageFilter

from build_sumer_map import (CITY, HOME, RIVER, ROAD, ROOT, SUPERSAMPLE, Projection, font, land_and_sea, land_colours,
                             place_labels, polyline, read_rivers, star)

BBOX = (26.0, 34.0, 41.0, 60.0)
CARD_BBOX = (27.0, 35.0, 39.0, 58.0)  # the picture of the knowledge card: closer, one for every language
SITES = [("uruk", 31.32, 45.64), ("susa", 32.19, 48.26), ("nineveh", 36.36, 43.15), ("tell_brak", 36.67, 41.06),
         ("mari", 34.55, 40.89), ("sialk", 33.97, 51.40), ("yahya", 28.33, 56.87)]
TEXT = {
    "en": {"title": "Roads of the Uruk traders, c. 3300-3000 BCE",
           "note": "Modelled corridors after Benati et al., Science Advances 2026; not excavated roads.",
           "uruk": "Uruk", "susa": "Susa", "nineveh": "Nineveh", "tell_brak": "Tell Brak", "mari": "Mari",
           "sialk": "Sialk", "yahya": "Tepe Yahya"},
    "cs": {"title": "Cesty urukských obchodníků, asi 3300-3000 př. n. l.",
           "note": "Modelované koridory podle Benati a kol., Science Advances 2026; nejde o vykopané cesty.",
           "uruk": "Uruk", "susa": "Súsy", "nineveh": "Ninive", "tell_brak": "Tell Brak", "mari": "Mari",
           "sialk": "Sialk", "yahya": "Tepe Jahja"},
}


def main():
    with open(os.path.join(ROOT, "tools", "data", "trade_routes.json"), encoding="utf-8") as handle:
        data = json.load(handle)
    projection = Projection(BBOX, 70)
    relief, sea = land_and_sea(projection)
    base = Image.fromarray(land_colours(relief, sea, projection.metres_per_pixel), "RGB")
    base = base.filter(ImageFilter.GaussianBlur(0.6 * SUPERSAMPLE))
    for language, labels in TEXT.items():
        image = base.copy()
        draw = ImageDraw.Draw(image)
        for stem, _, points in read_rivers():
            if stem in ("euphrates", "tigris"):
                polyline(draw, projection, points, RIVER, 2.2, sea)
        for route in data["routes"] + data["inferred"]:
            polyline(draw, projection, route, ROAD, 2.0)
        markers = []
        for ident, lat, lon in SITES:
            x, y = projection(lat, lon)
            if ident == "uruk":
                star(draw, x, y, 10 * SUPERSAMPLE, HOME)
            else:
                r = 5 * SUPERSAMPLE
                draw.ellipse((x - r, y - r, x + r, y + r), fill=CITY, outline=(255, 255, 255), width=SUPERSAMPLE)
            markers.append((labels[ident], x, y, 8, ident == "uruk"))
        place_labels(draw, projection, markers, font(16), font(19, True))
        for row, (text, size) in enumerate(((labels["title"], 22), (labels["note"], 13))):
            draw.text((16 * SUPERSAMPLE, image.height - (64 - 34 * row) * SUPERSAMPLE), text, font=font(size, row == 0),
                      fill=(40, 30, 20), stroke_width=2 * SUPERSAMPLE, stroke_fill=(255, 255, 255))
        out = os.path.join(ROOT, "maps", "trade.%s.png" % language)
        image.resize((image.width // SUPERSAMPLE, image.height // SUPERSAMPLE), Image.LANCZOS).save(out, optimize=True)
        print(out, os.path.getsize(out), "bytes")
    card(data)


def card(data):
    """The routes and the names only, spelled as internationally known: the card's text says the rest."""
    projection = Projection(CARD_BBOX, 50)
    relief, sea = land_and_sea(projection)
    image = Image.fromarray(land_colours(relief, sea, projection.metres_per_pixel), "RGB")
    image = image.filter(ImageFilter.GaussianBlur(0.6 * SUPERSAMPLE))
    draw = ImageDraw.Draw(image)
    for stem, _, points in read_rivers():
        if stem in ("euphrates", "tigris"):
            polyline(draw, projection, points, RIVER, 2.6, sea)
    for route in data["routes"] + data["inferred"]:
        polyline(draw, projection, route, ROAD, 2.6)
    markers = []
    for ident, lat, lon in SITES:
        x, y = projection(lat, lon)
        if ident == "uruk":
            star(draw, x, y, 12 * SUPERSAMPLE, HOME)
        else:
            r = 6 * SUPERSAMPLE
            draw.ellipse((x - r, y - r, x + r, y + r), fill=CITY, outline=(255, 255, 255), width=SUPERSAMPLE)
        markers.append((TEXT["en"][ident], x, y, 9, ident == "uruk"))
    place_labels(draw, projection, markers, font(24), font(28, True))
    out = os.path.join(ROOT, "media", "knowledge", "trade_roads.jpg")
    image.resize((image.width // SUPERSAMPLE, image.height // SUPERSAMPLE), Image.LANCZOS).save(out, quality=88)
    print(out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()

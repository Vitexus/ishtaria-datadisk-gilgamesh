# Trade roads of the Uruk period

Confidence: **[A]** from the cited publication, **[R]** reconstructed by us from it, **[G]** game decision.

## Sources

* G. Benati and S. Lozano, "How ancient Mesopotamians built the world's first trade networks, before formal states,
  markets and financial institutions", The Conversation, 23 December 2026:
  <https://theconversation.com/how-ancient-mesopotamians-built-the-worlds-first-trade-networks-before-formal-states-markets-and-financial-institutions-297675>
* The study behind it: Benati et al., Science Advances 2026, <https://doi.org/10.1126/sciadv.aee5162>.

## What it says [A]

In the Uruk period (about 3900-3000 BCE) exchange first followed the Tigris and Euphrates. After about 3600 BCE land
routes grew and regions gathered around them; by 3300-3000 BCE links reached northern Syria and the Iranian plateau.
Bitumen, stone and metals moved, with tools, seals and know-how, without formal markets or prices.

## The routes [R]

`tools/digitize_trade_routes.py` traces the red lines of the last (LC5) frame of the article's animated map into
`tools/data/trade_routes.json` (79 stretches). The article states no licence for the image, so it is **not** kept in
the repository; only the course of the lines is, and the maps are our own.

* The frame is georeferenced by eight lakes and sites; the error is up to about 0.2 degrees (20 km).
* The lines are corridors modelled by the authors, not excavated roads.
* The stretch from the Euphrates route to Uruk itself is added by us (`inferred` in the data).
* The frame shows no sea routes; Gulf shipping is not on our map.

## In the game

* `tools/build_trade_map.py`: `maps/trade.{cs,en}.png` and the picture of the knowledge card `trade_roads`.
* The card is opened from the merchant of Uruk and from the carter of the Susa road; both also talk about the roads.
  Goods: lapis lazuli from the far eastern mountains, copper from Magan, carnelian from Meluhha.
* The road to Susa (`tools/build_roads.py`, `trails/susa_road.yaml`) [G]: a trail leg is at most 3 km and Susa is
  about 270 km away, so only the first 5 km are laid, as an ox-cart track. The Euphrates lies in the way and is far
  too wide for a bridge, so a ferry boat waits at the west bank and the track starts at the landing opposite, where
  the carter walks it.

## Limits

* The routes are of the Uruk period, which ends about 3000 BCE; the game is set about 2700 BCE. The card says so.
* No trade mechanics changed: the merchants' goods and prices are as before.

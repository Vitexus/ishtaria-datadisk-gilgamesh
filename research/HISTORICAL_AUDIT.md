# Historical audit of the Gilgamesh datadisk

What the disk shows, checked against the sources gathered in `research/` (indexed in
`RESEARCH_INDEX.md`) and the synthesis in `HISTORICAL_BASIS.md` (cited here as
**HR** with section numbers). This is a review, not a verdict on the disk's quality: the
disk is fiction built on a poem, and a game may legitimately choose otherwise. The point
is that each choice should be conscious and, where useful, explained in the codex.

## Verdict legend

| Verdict | Meaning |
| --- | --- |
| ✅ **Keep** | Accurate, or an acceptable abstraction with no false historical claim. |
| 🟡 **Label** | Acceptable if the period/legend is stated in the codex or the name is softened. |
| 🟠 **Fix** | Wrong period, wrong city or misleading name; a change is recommended. |
| 🔴 **Rethink** | Incompatible with the record and likely to teach a false picture; redesign. |
| ❓ **Verify** | Needs an Assyriologist or a real excavation report before being asserted. |

The disk's base layer is Uruk at 2700 BCE (ED II); anything from another period is
judged only on whether its period is declared (HR §1).

---

## 1. Uruk: the city fabric

| Place in the disk | Now | The record | Verdict | Suggested change |
| --- | --- | --- | --- | --- |
| `uruk` (anchor) | Real site, 31.3228 N 45.6389 E, terrain from Copernicus DEM | Correct location; ruins c. 6 km²; later wall 8.6 km / 520 ha | ✅ | Keep. Say in the codex which Uruk is meant: the city of 2700 BCE inside a much later wall. |
| `uruk_wall`, `great_wall_uruk`, `city_gate` | Oval wall of surveyed outline, **glazed blue brick**, Ishtar Gate in the south | The DAI dates the wall's construction to ED I (later renewals; see `URUK_CANALS.md`); blue glazed brick is 1st millennium; the Ishtar Gate is Babylon's (Nebuchadnezzar II) | 🟠 | Recolour to mud brick (pale straw/brown) for the ED layer; keep the survey outline. Rename the gate (e.g. "the gate of Inanna") or add a codex entry: "the great wall you see is the city of later ages; the poem gives it to Gilgamesh". |
| `processional_way` | Avenue from the gate | Babylon's Processional Way is 6th c. BCE; Uruk had processions in the Seleucid–Parthian period | 🟠 | Call it "the sacred street" for ED and note that the known processional route is much later. |
| `uruk_market` | Bazaar with awnings, wells, stalls | Exchange in ED was at temple gates, quays and open squares; permanent awnings are a later oriental-bazaar image | 🟡 | Keep as a game abstraction but put the temple storehouse and the quay in the fiction: "the market by the gate and the canal". |
| `uruk_palace` | Monumental palace, throne room, stables, granaries, brewery, pens (plan `tools/data/uruk_city.json`) | The household layout is right; a separate monumental ED palace is poorly documented. The ruler's seat was bound up with the temple (the *en*), and the excavated palace at Uruk is Sin-kāšid's (OB) | 🟡 | Keep the household (it is excellent), call it "the house of the king/en", and keep the real Sin-kāšid palace as the separate OB building it already is. |
| `sinkashid_palace` | 142 × 109 m, baked-brick base, courtyard, six-column hall | Old Babylonian, c. 1865–1833 BCE, excavated at Uruk | ✅ ❓ | Keep and label "Old Babylonian, about 850 years after Gilgamesh"; verify the dimensions against the excavation report. |
| `uruk_quarter_01`–`18` | Residential quarters | Courtyard houses of mud brick are exactly right | ✅ | Use ED courtyard-house plans (§HR 4.5); no European village squares. |
| `uruk_bridge_stone_*`, `uruk_bridge_wood_*` | 0 A.D. stone bridges at Uruk street/canal crossings; wooden bridges are reserved for country-trail crossings | ED river crossings were mostly fords and boats; surviving stone-arch bridge evidence is much later | ⚠ owner direction | Keep the requested bridge styles as a gameplay/art convention, not as a claim about ED Uruk; create a bridge only where a mapped road crosses a canal. |
| `river_bank` | Bank of the Euphrates | Correct; the Euphrates ran by Uruk in antiquity | ✅ | Add a quay with reed boats [Šebek 2021]. |

## 2. Uruk: monuments and statues

| Place | Now | The record | Verdict | Suggested change |
| --- | --- | --- | --- | --- |
| `eanna_temple` | "Temple of Eanna" | Eanna is Inanna's walled precinct, Inanna's house | ✅ | Fix the lore line "temple of Eanna for Anu" (HR §4.1): Eanna is Inanna's; Anu's precinct is Kulaba. |
| `ishtar_temple` | Ishtar's temple | Correct: Inanna/Ištar is Uruk's chief goddess | ✅ | Keep. Distinguish the ED temple from the later Parthian Irigal. |
| `foundation_deposit` | Deposit of the Ishtar temple | Deposits of tablets, cones, weapons, bones and figurines under floors are attested at Uruk | ✅ | Keep; add a short explanation of why people buried things in foundations. |
| `ziggurat_of_anu` + `white_temple` | Anu's terrace with the White Temple | Correct pair: 12 m terrace, White Temple 22 × 17 m, tripartite, gypsum-white | ✅ | Keep; date them "4th millennium–Jemdet Nasr, already ancient in 2700 BCE". |
| `ziggurat_of_uruk` | "Great Ziggurat of Uruk" | The Eanna ziggurat is Ur III or later, not ED | 🟠 | Label it as the later ziggurat, or keep it only in a late-period part of the city. |
| `ziggurat_of_ishtar` | A separate Ishtar ziggurat | Uruk has two ziggurat areas (Anu and Eanna); a third is a duplication | 🟠 | Merge with the Eanna ziggurat. |
| `royal_tombs` | Royal tombs in Uruk | No such monument. The ED royal cemetery is at Ur (Woolley, 16 tombs, Puabi, ED IIIa) | 🟠 | Move the feature to `ur` as the Royal Cemetery, or rename to "Early Dynastic cemetery of Uruk" with plain graves and a note. |
| `hanging_gardens` | Hanging Gardens of Uruk, "built by Gilgamesh for his wife" | Hanging Gardens are legendary and belong to Babylon (or to Nineveh under Sennacherib in one modern theory); nothing ties them to Uruk or Gilgamesh | 🔴 | Replace with a temple or palace garden of palms, tamarisks and beds (real and attested) and drop the name. |
| `queen_of_the_night` | Restored Burney Relief as a statue | The relief is Old Babylonian (c. 1800–1750 BCE), not an ED statue; the goddess may be Ištar, Ereškigal or another | 🟠 | Keep as an exhibit with a period label and a "what is it?" explanation, or remove from the ED street. |
| `lamassu_gate_*`, `lamassu_uruk_palace`, `lamassu_eanna_*`, `lamassu_anu`, `lamassu_ishtar_ziggurat` | Winged human-headed bulls at gates | Lamassu are 1st-millennium Assyrian and Achaemenid gate guardians | 🔴 | Replace the gate guardians in the ED layer with mud-brick towers, wooden doors and, if a figure is needed, an ED lion foundation figure. Keep lamassu only in the late-Babylon/Assyria display. |
| `shedu_*` (markets, house doors) | Protective figures everywhere | *Šēdu* are the male counterparts of *lamassu* in 1st-millennium religion | 🔴 | Same as above; for ED houses use door sockets, amulets and foundation figurines. |
| `gilgamesh_statue_*` (Uruk and every other city) | Statues of Gilgameš | Gilgameš appears as a divine name in ED god lists and as a deity in later god lists, but there is no evidence for a network of city statues | 🟡 | Keep one or two as cult images with a codex note ("the deified hero of Uruk"), and treat the rest as game markers, not monuments. |

## 3. Other cities and monuments of Mesopotamia

| Place | Now | The record | Verdict | Suggested change |
| --- | --- | --- | --- | --- |
| `ur` + `ziggurat_ur` | Ur with its great ziggurat | Ur is real and ED; the ziggurat is Ur-Nammu's, c. 2100 BCE | 🟡 | Keep both but label the ziggurat "Ur III, about 600 years after Gilgamesh"; the ED Ur monument is the Royal Cemetery. |
| `eridu` + `ziggurat_eridu` | Eridu, oldest city, ziggurat | Eridu is real and ancient; its ziggurat (E-Abzu) is Ur III | 🟡 | Keep; label periods. The "sea in front of Eridu" in ED is a reconstruction [R]. |
| `kish`, `nippur`, `shuruppak`, `larsa`, `umma`, `lagash`, `girsu`, `nigin`, `abu_tbeirah`, `kissik`, `adab`, `eshnunna`, `isin` | Real cities | All real; their ziggurats and great temples are mostly Ur III or later; each city's ED state is different | ✅/🟡 | Keep the cities; give each place a period line; verify each ziggurat (❓) before asserting one. |
| `assur`, `nineveh`, `tell_brak`, `mari`, `terqa`, `susa` | Real cities | Real, but each with its own period (Assur's Ishtar temple sequence, Nineveh's Ishtar temple, Brak = Nagar, Mari's OB palace, Susa of Elam/Achaemenids) | ✅ | Keep the period comments already in the YAML and surface them in the codex. |
| `etemenanki` (Babylon) | Tower of Babylon | Real Neo-Babylonian ziggurat of Marduk (rebuilt by Nebuchadnezzar II); the "Tower of Babel" reading is a later tradition | 🟡 | Keep in the Babylon display; state "6th c. BCE, not Gilgamesh's Uruk". |
| `babylon_hanging_gardens` | Hanging Gardens of Babylon | Legendary; possibly Nineveh | 🟡 | Keep as legend with a "did they exist?" card. |

## 4. The wider world

The disk has 60 cities in `places/ancient_cities.yaml`, each with a comment giving its
period. That practice is exactly right and should continue. Two rules:

1. Every city carries a date line in the codex, not only in the YAML comment.
2. A city's 3rd-millennium form is not its famous form: Knossos at 2700 BCE has no
   palace; Troy is Troy I/II; Ebla before the palace; Mari before Zimri-Lim; Babylon
   before Hammurabi; Nineveh before Sennacherib; Assur before the great temple.

Spot checks:

| Place | Disk comment | Audit |
| --- | --- | --- |
| `knossos` | Early Minoan I, c. 2800 BCE, before the palace | ✅ correct in spirit (the first palace is c. 1900 BCE). |
| `harappa` | Ravi phase, "crafts and writing by the Epic's time" | 🟡 "Writing" is too strong for 2700 BCE; the Indus script belongs to the mature phase (c. 2600–1900). Say "early town, pre-script". |
| `troy` | Troy I, c. 2950–2550 BCE | ✅. |
| `memphis` | 2nd Dynasty capital, c. 2900 BCE onward | ✅ in spirit. |
| `mari` | Founded c. 2900 BCE, flourishing | ✅ for the ED city; the famous palace is OB. |
| `assur` | First city dated 2896–2702 BCE by charcoal | ✅ but cite the source; the Ishtar temple sequence is the key monument. |
| `susa` | Founded before 4000 BCE, Enmebaragesi's war | ✅; Enmebaragesi's war with Elam is from the later SKL/omen tradition [R]. |
| `shuruppak` | ED II city, flood layers feed the Epic | ✅ city; 🟡 the link between its flood layers and the Epic is a modern reading [R], not a documented identification. |

Do not put the Achaemenid kings (`cyrus`, `darius`, `xerxes`) or the later Babylonian
mayors (`mayor_babylon`, `mayor_nuzi`, …) in the ED crowd. They belong to the late
layer, and the codex should say so in one sentence.

## 5. Characters

| Character | Now | The record | Verdict | Suggested change |
| --- | --- | --- | --- | --- |
| `gilgamesh` | King-hero, two-thirds god | SKL king; no contemporary evidence; a god in ED lists; the epic hero | 🟡 | Keep the character; the knowledge card says "legendary king, fifth of Uruk I in the King List; the epic is our only source for his deeds". |
| `enkidu`, `enkidu_civilized` | Wild man made by the gods, tamed | Pure epic [E] | ✅ | Keep; the civilising arc (wild → harlot → city) is the poem's, not history. |
| `shamhat` | Temple harlot | A *harimtu* in the epic; the name is Akkadian; "sacred prostitution" is a disputed modern category | 🟡 | Call her *harimtu* (courtesan) and avoid presenting her as a temple institution. |
| `ishtar` | Goddess | Inanna/Ištar of Uruk, Venus | ✅ | Keep; let her use the Sumerian name in Uruk and the Akkadian in the later tablet voice. |
| `anu` | Sky god | An/Anu, old head of the pantheon | ✅ | Keep; the "who is Inanna's father?" joke in the disk is a good use of a real inconsistency. |
| `ninsun` | Gilgameš's mother | Goddess, dream interpreter, the "wild cow" | ✅ | Keep; the dreams of SB I–II are her scenes. |
| `humbaba` / Huwawa | Forest guardian | Epic monster, seven auras, appointed guardian | ✅ | Keep; note that Ḫuwawa is the Sumerian and Ḫumbaba the Akkadian form, and the Cedar Forest's location is a choice (Lebanon in the disk; the Zagros is also proposed). |
| `utnapishtim` | Flood hero in Dilmun | Epic and flood tradition; Dilmun = Bahrain is a scholarly association, not the poem's statement | 🟡 | Keep; the card says "the hero of the Flood, called Ziusudra in Sumerian, Atra-ḫasīs in the Old Babylonian poem". |
| `ur_shanabi` | Boatman | Epic [E] | ✅ | Keep. |
| `scorpion_man` | Guardian of Mashu | Epic [E] | ✅ | Keep; the mountain's identification with the Anti-Lebanon is [R]. |
| `bull_of_heaven` | Monster | Epic [E] | ✅ | Keep; the astral reading (Taurus) can be a temple-scribe remark. |
| `hunter_father` | Trapper with snares | The SB hunter digs pits and lays snares (SB I 128–129) | ✅ | Keep; the snares are accurate details. |
| `uruk_alewife` | Tavern keeper | Women brewed and kept taverns; Siduri is the alewife of the poem | ✅ | Model on Siduri, the wise tavern keeper at the edge of the sea. |
| `uruk_temple_courtesan` | Sacred courtesan | Temple women (*lukur*, *nu-gig*, *en*) existed; their roles are partly unclear | 🟡 | Use the priestess terminology and avoid the "sacred prostitute" trope. |
| `high_priest_anu`, `high_priestess_ishtar` | Senior clergy | The *en* priestess of Inanna is well attested; the high priest of Anu is a later office | 🟡 | Make the Ishtar priestess the *en*; label Anu's priest as the Seleucid–Parthian office if kept. |
| `cyrus`, `darius`, `xerxes` | Achaemenid kings | 6th–5th c. BCE | 🟡 | Keep only in the late layer, in Persian court dress, and say in the card "2,000 years after Gilgameš". |
| `road_camel_driver` | Camel driver | Dromedaries as pack animals are 1st millennium BCE | 🟠 | Replace with a donkey driver or an ox-cart driver; camels only in the late layer. |
| `road_wagoner`, `road_water_seller_*` | Ox cart, water sellers | Plausible for ED | ✅ | Keep. |
| `crowd_caravaneer` | Caravan | Plausible if donkeys, not camels | 🟡 | Check the animals. |
| `crowd_spearman/archer/axeman/slinger` | Soldiers | ED armies used spears, axes, bows and slings; helmets of copper/gold | ✅ | Keep; model the ED "Sumerian" helmet and the war-cart with onagers at most. |

## 6. Professions of the market (from `npcs/historical.yaml`)

| NPC | Notes for the writer |
| --- | --- |
| `uruk_farmer`, `uruk_plowman` | Barley is the staple; ox plough and seeder plough; irrigation ditches; harvest with clay/flint sickles; threshing sledge; granaries. Talk about the river's flood and the dredging of canals, not about "the farm". |
| `uruk_mason` | Brick sizes date walls (ED 36×26×6 at Tello); baked brick for water works; bitumen mortar; brick-making in May–June. |
| `uruk_merchant` | *dam-gar₃*; temple/palace agent; exports grain, wool, oil; imports cedar, lapis, copper, tin, shells. Silver by weight, no coins. |
| `potter` | ED wheel-made wares; the Uruk-period bevel-rim bowl is earlier; kilns. |
| `weaver` | Wool and flax; ground loom; women's workshops; textiles as export. |
| `uruk_water_carrier` | Wells and canals; water is life and a real risk of contamination. |
| `uruk_noble`, `uruk_noblewoman`, `uruk_elder` | The elite of the temple/palace; the elders' council (*ab-ba*) advises the king (Bilgameš and Aka). |
| `smith_furnace`, `smith_casting`, `smith_kiln` | Copper and bronze; arsenical copper in the early period, tin bronze later; gold and silver work; no iron tools. |
| `yard_scribe`, `market_scribe`, `tablet_merchant`, `writing_priest`, `bearer_*` | Excellent: the tablet economy is the heart of Uruk's legacy. Give them real tablet shapes (small, rectangular, 10 × 7 cm) and a reed stylus. |
| `potter_tablets` | Good detail: tablets are clay made by potters or scribes. |

## 7. Text and lore to correct

| Key | Current text | Problem | Fix |
| --- | --- | --- | --- |
| `lore.uruk` | "temple of Eanna for Anu and the temple of Ishtar" | Eanna is Inanna's, not Anu's | "Eanna, the house of Inanna, and the terrace of Anu at Kulaba" |
| `lore.great_wall_uruk` | "Two outer walls with inner walls between them" | Not verified in the poem or archaeology; the later wall is one circuit with bastions | Check against SB I 11–23 or soften: "a wall of mud brick with towers and gates". |
| `lore.ziggurat_uruk` | "the great terrace of Uruk dedicated to Anu … not a tower of many stages" | The dedication to Anu belongs to the Anu terrace; the Eanna tower is later and multi-staged | Rewrite: Anu's terrace (4th mill.) vs the later Eanna ziggurat. |
| `lore.hanging_gardens` | "legendary Hanging Gardens, said to have been built by Gilgamesh for his wife" | Invention; the legend is Babylonian | Remove or turn into a "tale told at the palace" with a note that no such monument is known at Uruk. |
| `lore.white_temple` | Good description | Minor: "built toward cardinal axes" needs a source | Keep, mark [R]. |
| `lore.gilgamesh` | "he built the walls" | Epic, not record | Attribute: "the poem says…". |

## 8. Visual anachronism checklist

Use this on every model, texture and prop review:

- 🔴 **Glazed blue brick** – 1st millennium BCE. ED walls are mud brick, whitewashed gypsum at most.
- 🔴 **Ishtar Gate** – Babylon, 6th c. BCE.
- 🔴 **Lamassu / shedu** – 1st millennium BCE.
- 🔴 **Hanging gardens** – legendary, not Uruk.
- 🔴 **Royal tombs at Uruk** – the ED royal cemetery is Ur.
- 🟠 **Multi-stage ziggurats** – Ur III and later; ED Uruk has the Anu terrace and the Eanna temples.
- 🟠 **Coins** – after c. 630 BCE. ED exchange is silver by weight and barley.
- 🟠 **Horses** – later; ED draught animals are onagers/donkeys.
- 🟠 **Camels** – 1st millennium BCE as pack animals.
- 🟠 **Iron tools** – rare before the 1st millennium BCE; use copper, bronze, stone, wood.
- 🟡 **Glass** – true glass is 2nd millennium; faience beads are earlier.
- 🟡 **Portcullis, bronze-reinforced gates** – later fortress imagery; ED doors are wooden with wooden bolts.
- 🟡 **Achaemenid Persian architecture in Sumer** – the 0 A.D. Persian houses used for the hunter's village and for distant cities are c. 500 BCE, not 2700 BCE.
- ✅ **Arches and vaults** – attested early (tombs, drains), so do not ban them.
- ✅ **Mud-brick buttresses and recesses** – the authentic ED facade.
- ✅ **Cone mosaics** – Uruk period, already ancient in ED; keep in Eanna.

## 9. What is right and should be protected

1. The real coordinates and real terrain of Uruk and the other cities.
2. The surveyed outline of Uruk's wall, even though it is later than Gilgameš.
3. The "no horses" note for the Uruk herds.
4. The palm-and-reed flora and the absence of forests near Uruk.
5. The ED course of the Euphrates returned beside the city.
6. The Sin-kāšid palace dimensions and plan.
7. The Eanna/Anu distinction (despite the one wrong lore line).
8. The foundation deposit.
9. The astronomy of 2700 BCE (axial tilt and precession) – a lovely touch.
10. The per-city period comments in `ancient_cities.yaml`.

## 10. Priority list

**Cheap text fixes (a day):**
1. Fix `lore.uruk`, `lore.hanging_gardens`, `lore.ziggurat_uruk`, `lore.great_wall_uruk`.
2. Add a date line to the codex of every named place.
3. Rename the camel driver and check caravan animals.
4. Say "silver" where the ED dialogue says "gold coin".

**Asset-level fixes (weeks):**
5. Recolour Uruk's wall to mud brick; remove the Ishtar Gate from the ED layer.
6. Replace lamassu/shedu in the ED layer with ED-appropriate guardians.
7. Turn the hanging gardens into a palace/temple garden.
8. Turn the royal tombs into an ED cemetery or move them to Ur.
9. Use ED brick sizes and facade forms on the quarters.

**Structural decisions (owner):**
10. Whether Uruk is one city with a time-spanning museum layer, or several time slices.
11. Whether the epic characters can quote their own later tablets in the codex (recommended: yes, as "the tablet says").
12. Which Cedar Forest location to adopt (Lebanon in the disk; the Zagros is the main alternative).

## 11. Changes applied with this audit (12 December 2026)

These are already in the working tree; they do not cover the larger asset questions above.

- **The hunter's village** (`tools/build_village.py` → `buildings/hunter_village.yaml`,
  `places/hunter_village_homes.yaml`, `places/hunter_village_extras.yaml`): the house mix
  now favours the small courtyard types; the palisade encloses only the homes (radius
  98 m) while the farmstead, corral and fields stand outside; the village has a
  **granary**, **three date-palm orchards** and **eight barley plots** (green, ripe and
  fallow), the well moved to the open middle, and a new **gate place**
  (`hunter_village_gate`) where the road leaves.
- **The road to Uruk** (`tools/build_roads.py` → `trails/hunter_road.yaml`,
  `places/hunter_road.yaml`, `places/uruk_roads.yaml`): it now starts at the village
  gate, not at the village centre, and ends at `hunter_road_join`, the outer end of the
  road that leaves Uruk's north-west gate, so the two roads meet. The waypoints locate
  themselves from the village gate.
- **The city plan's canals** (`tools/build_city.py` → `tools/data/uruk_city.json`, the
  quarter models and the minimap): the city-wide rectilinear grid is replaced by a canal
  hierarchy drawn after the magnetogram evidence (`URUK_CANALS.md`): a meandering main
  canal of 10 m from the water gate, secondary canals of 4-6 m branching off it, and short
  field ditches of 1.5-2.5 m with gardens and fields on their banks (116 runs, 7.7 km, 107
  fields, against 115 uniform 3.2 m runs and 27 fields before).
- **The landscape fauna** (`places/uruk.yaml`, `places/hunter.yaml`): chickens (a later
  introduction) and deer (not of the southern alluvium) removed from ED Uruk; water
  birds, fish, turtle, boar and a rare crocodile at the water; the water-hole herd
  rebalanced from deer to gazelle and onager.

Still open from the lists above: the wall's blue glazed brick and Ishtar Gate, the
lamassu/shedu, the hanging gardens, the Uruk royal tombs, the multi-stage ziggurats and
the Achaemenid house models of the village.

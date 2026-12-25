# The water system of Uruk: what the sources attest and what the disk builds

The Euphrates, the ring canal outside the wall and the canals inside the city were rebuilt
so that they form one connected system and never cross the city wall except at its gates.
This note records the evidence, the reconstruction adopted, and what is still unknown.

Confidence tags, as in `HISTORICAL_BASIS.md`:
**[A]** attested (excavation, geophysical survey or primary text);
**[R]** reconstruction (a scholarly hypothesis or an inference);
**[G]** game choice.

The raw source inventory is in `RESEARCH_INDEX.md`; the canal literature of the magnetogram
is catalogued in `URUK_CANALS.md`.

## 1. What the sources say

### 1.1 The river

- Uruk stood by a branch of the Euphrates. Today the river's left bank is about 10 km
  south-west of the ruins; the channel has moved repeatedly [A, Šebek 2021].
- The settlement of the Uruk and Jemdet Nasr periods hugs a channel, and levee and canal
  traces east of Warka are legible in imagery [R, Adams 1981, *Heartland of Cities*].
- Sediment cores and palaeochannel mapping in the Uruk region show a freshwater fluvial
  environment (no marine incursion), marsh and river alternating, long-lived canals, and
  repeated avulsions. For the period from the 4th to the late 1st millennium BCE the
  channel network is anastomosing: several interconnected channels enclosing flood
  basins, separating and rejoining downstream [A/R, Jotheri et al. 2017, *Quaternary
  International*].
- A later (Sasanian and Islamic) main channel enters from the north-west, reaches Uruk and
  passes the site to the south; a borehole in it showed marsh deposits of the 3rd
  millennium BCE beneath it [A, Jotheri et al. 2017]. This is *not* the Early Dynastic
  course and must not be used as one.

Reading of the sources: the river was certainly in Uruk's neighbourhood, and the plain
around it was a braided, avulsing system rather than one fixed channel. Which side of the
tell the Early Dynastic branch lay on is not settled within a kilometre or more. The disk
keeps it east of the city, following the traces east of Warka recorded by Adams [R].

### 1.2 The city wall and its water gates

From the magnetometer survey and the DAI reports (Fassbinder et al. 2018; van Ess 2019;
Becker, van Ess & Fassbinder 2013, all summarised in `URUK_CANALS.md`):

- The city wall is Early Dynastic I, with later renewal in baked brick. The wall complex is
  nearly 40 m wide, the wall itself about 9 m [A/R].
- The wall was interrupted by **several pure water gates** and at least one street gate
  [A/R].
- The best-known opening is the **south-west floodgate, almost 15 m wide**, flanked by
  towers and strengthened with fired-brick jambs. The **west canal** and the **central
  canal** of the city flowed out through it; boreholes found the canal bottom about 5 m
  below the surface [A/R].
- A **canal circled the city just outside the wall**, and the main canal outside the wall
  was cut into an **abandoned arm of the river**. Directly in front of the floodgate the
  outer canal crossed it, so there was no land access at that point. A side canal 240 m in
  front of the gate led to a **small harbour-like structure** in front of a fired-brick
  building [A/R].
- Outside the wall lay a **necropolis** of the later 2nd millennium BCE and, after the city
  was abandoned, ceramic kilns [A/R].
- A trench through Uruk's enceinte showed more than 5 m of earthen layers with symmetrically
  eroded slopes, which the excavator read as a protective dike; the wall thus answered
  flooding as well as enemies [R, Cole & Gasche 1998, p. 8]. Old Babylonian letters complain
  that water could not pass through Uruk because its channel had not been dredged [A,
  Cole & Gasche 1998, §"Rivers"].

### 1.3 The canals inside the city

- The **main canal is about 10 m wide** (traced for 400 m), with smaller canals branching
  west. The magnetogram shows canals of **three or four widths**, the smallest belonging
  to field irrigation [A/R].
- Canals brought water into the city, served as **transport routes**, bounded quarters,
  and watered gardens and date-palm groves **inside the wall** as well as fields outside
  [A/R].
- A satellite image shows a large canal through the city, **fed from the west**, leading
  to an **inner-city harbour area** [R].
- **Heavy flood damage** is visible in the magnetograms: stretches of housing washed away
  by the west canal and at the south-west gate [A/R].
- Canals needed dredging. Old Babylonian letters complain that water could not pass
  through Uruk because the channel had not been dredged [A, Cole & Gasche 1998].
- In the wider Sumerian world, intra-city canals defined neighbourhood districts and
  harbours were important economic loci [R, Ur 2012, *The Sumerian World*].

### 1.4 Chronology

The wall is ED I, but most of the visible canal network is Ur III, Isin-Larsa, Old
Babylonian or later, and magnetometry cannot date an individual canal [R]. The disk
therefore shows a **palimpsest**: one system that keeps the documented elements (10 m main
canal, width hierarchy, water gates, floodgate, ring canal, harbour, gardens inside the
wall) without claiming that any of it is the exact plan of 2700 BCE.

## 2. The reconstruction in the disk

### 2.1 The landscape patch (`tools/build_landscape.py`)

| Element | Built as | Evidence |
| --- | --- | --- |
| Euphrates | A meandering branch east of the city, 160 m wide, bed 3.8 m and water 3.2 m below the plain, centre line at least 400 m from the wall | The channel-hugging settlement and traces east of Warka [R, Adams 1981]; anastomosing network [R, Jotheri et al. 2017] |
| Ring canal | 20 m wide, centre about 90 m outside the wall, with a gentle wobble; joined to the Euphrates above and below the city | "A canal circled the city just outside it"; main canal in an abandoned river arm [R] |
| Gate canals | A short canal from the ring to every gate: 40 m at the south-west gate (the harbour in front of the floodgate), 15 m at the north-west water gate, 12 m elsewhere | Pure water gates; SW floodgate and its outer harbour [A/R] |
| Irrigation canals | The connected network of panel A (4th to 1st millennium BCE) of the channel figure, plus the canals of the Uruk-Larsa survey map; survey canals ending within 2.6 km of the tell join the ring canal | Channels mapped from remote sensing [A for the trace, undated within its interval]; survey canals carry no date we found; links to the ring and round Larsa are inferred [G] |
| Fields (`tools/build_fields.py`) | Long narrow strips running away from the canals, date orchards on the levee by the water, barley behind | Long-field pattern of southern Mesopotamia [R]; strip sizes [G] |

No water is written inside the wall outline: the city is dry ground and the water
systems meet at the gates only.

### 2.2 The city plan (`tools/build_city.py`)

The arterial canals are planned before the houses and registered in a spatial hash, so
houses are built beside them rather than over them (the magnetogram's quarters divided by
canals).

| Canal | Width | Course | Evidence |
| --- | --- | --- | --- |
| Main | 10 m | North-west water gate across the city to the south-west floodgate, 2.7 km | Main canal c. 10 m; floods at the west canal [A/R] |
| West | 6 m | West gate south to the south-west floodgate, 1.1 km | West canal exits the floodgate [A/R] |
| Central | 6 m | From the main canal through the centre to the south-west floodgate, 2.0 km | Central canal exits the floodgate [A/R] |
| Harbour branch | 8 m | From the main canal east to the river gate, 1.7 km, with a 26 m harbour basin | Inner-city harbour; satellite canal through the city [R] |
| Secondary branches | 4-6 m | Branch off every arterial canal | Three or four canal widths [A/R] |
| Field ditches | 1.5-2.5 m | Edges of gardens and fields along the canals | Smallest canals irrigate fields [A/R] |

The four water gates are marked by the generator in the plan (`water: in/out/harbour`,
`water_width_m`), and the wall model (`models-src/architecture/uruk_walls.py`) gives each of
them a water passage of that width instead of a street gate. The plan and the quarter GLBs
were rebuilt on 13 Dec 2026 (18 quarters).

### 2.3 The hunter's waterhole and regional feeder

The epic's waterhole and the Village of the Old Father are game locations rather than
features identified by the Uruk magnetogram. Their link to Uruk is therefore marked [G]
and is not presented as an excavated canal. `tools/build_waterhole.py` gives the
waterhole a small higher spring pool, an irregular inlet, and a shallow outlet. The
outlet continues through `tools/build_hunter_canals.py` in a 10 km patch centred just
southeast of the village. It passes north of the houses, serves two field branches, and
continues into the NW edge of Uruk's patch, where `tools/build_landscape.py` joins it to
the outer ring canal. The village patch overlaps both neighbouring patches so the visible
water and the server terrain mask share the same route.

At the waterhole, a higher northwest feeder now meets the trunk head, and a curved
distributary leaves the outlet and rejoins the trunk farther downstream. Their endpoints
are snapped to the same channel centreline before rasterisation so the preview has one
continuous water component.

The trunk water surface falls from about 7.8 m at the waterhole to about 0.2 m at Uruk
over roughly 12 km, including the feeder inside Uruk's patch. Side ditches start below
the trunk and rejoin it at a lower stage.
Widths follow a hierarchy (about 11 m trunk, 5 m village feeder, 2.4 m field ditches);
the banks ease into the plain and the centre lines are corner-cut into meanders. These
are a visual and navigational reconstruction, not a claim that the epic locations or the
individual branch alignments were surveyed archaeologically. The gravity-fed, branching
layout follows the documented use of levees and crevasse splays for irrigation and the
region's anastomosing, repeatedly avulsing channels (Jotheri et al. 2017, 2018; see
`URUK_CANALS.md` and `HISTORICAL_BASIS.md`).

### 2.4 The river in `rivers/euphrates.yaml` (`tools/build_rivers.py`)

The Euphrates through the patch is read from the **widest water run of every row** of
`media/terrain/uruk_water.png`, not from the mean of all wet pixels: the patch also holds
the ring canal and the field canals, which are narrower. The rest of the course is the
Early Dynastic course of `build_world_map.py` (Adams 1981, Steinkeller 2001, Hritz 2021).

### 2.5 Regional overview channels (`tools/digitize_channel_network.py`)

The overview vectors and local terrain raster use the same traced channels. Only panel A of
the figure (the anastomosing network of the 4th to 1st millennium BCE) is laid; channels of
later intervals are kept aside in `tools/data/uruk_region_network.json`. The panel is traced
as a connected graph: small gaps left by digitisation are closed, the channels nearest Uruk
are joined to its ring canal and arcs carry water round Larsa's tell. Those links are
reconstructions, not surveyed alignments. The canal pattern earlier copied from the Eridu
survey (splays with barrages) was removed from Uruk: it is evidence for Eridu, not Uruk.

## 3. What is not claimed

- No dated plan of the Early Dynastic canal system exists; the network is a palimpsest.
- The position of the Euphrates within a kilometre or more is a reconstruction. The world
  base map (0.05 degrees, 5.5 km a pixel) still carries its own simplified course; only the
  patch has the detail.
- Widths of the secondary canal classes are approximations; only the main canal (10 m), the
  floodgate (15 m) and the wall complex (40 m) are measured.
- No water-lifting device, sluice or regulator is modelled: the magnetogram's "structures
  that control or guide the water" are unnamed and undated. Canals are visual geometry;
  the server terrain carries water only in the landscape patch.

## 4. Rebuilding

```sh
python3 tools/build_landscape.py uruk          # media/terrain/uruk_{height,water}.png, tools/data/uruk_outlines.json
python3 tools/build_waterhole.py              # spring, pond and outlet patch
python3 tools/build_hunter_canals.py          # connected waterhole–village–Uruk patch
python3 tools/digitize_channel_network.py     # rivers/uruk_region_network_*.yaml and tools/data/uruk_region_network.json
python3 tools/build_fields.py                 # buildings/uruk_fields.yaml (run after the terrain and canals)
python3 tools/build_city.py                    # tools/data/uruk_city.json (+ places, clear mask)
blender -b --python models-src/architecture/uruk_walls.py -- uruk_walls media/models/architecture/uruk_walls.glb
blender -b --python models-src/architecture/uruk_walls.py -- uruk_walls_collision media/models/architecture/uruk_walls_collision.glb
python3 tools/build_rivers.py                  # rivers/euphrates.yaml, rivers/tigris.yaml
python3 tools/build_river_life.py              # places/uruk_river.yaml
python3 tools/build_sumer_map.py               # maps/sumer.{en,cs}.png
```

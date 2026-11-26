# Codex Micro / DaniPad â€” Project Handoff

**Last updated:** 26 November 2026  
**Active CAD revision:** `DaniPad R2 Compact` (re-aligned, compact sculpted enclosure)  
**Original CAD preserved:** `DaniPad` (cloud doc untouched; local archive saved as `Fusion CAD/DaniPad R1/DaniPad R1.f3d`)

---

## 1. Repository Map

| Path | Contents |
|---|---|
| [`DESIGN-BRIEF.md`](DESIGN-BRIEF.md) | Finished-device functional requirements, control behavior, wiring & build criteria |
| [`DEVICE-LIST.md`](DEVICE-LIST.md) | Device shortlist and reference notes |
| [`parts.md`](parts.md) | Confirmed component choices, Indian vendor links, current/pin considerations, budget (~â‚¹4.5kâ€“â‚¹8.7k) |
| [`RESEARCH.md`](RESEARCH.md) | Background research on electronics and Windows integration |
| [`Fusion CAD/Codex Micro - Confirmed Parts.f3d`](Fusion%20CAD/Codex%20Micro%20-%20Confirmed%20Parts.f3d) | Baseline confirmed parts assembly |
| [`Fusion CAD/Confirmed part references.md`](Fusion%20CAD/Confirmed%20part%20references.md) | Dimensions & sourcing links for all modeled components |
| [`Fusion CAD/Source Models/`](Fusion%20CAD/Source%20Models/) | Downloaded `.step` models (ESP32, Cherry MX, joystick, DRV2605L, 74AHCT125, passives) |
| [`Fusion CAD/DaniPad R1/DaniPad R1.f3d`](Fusion%20CAD/DaniPad%20R1/DaniPad%20R1.f3d) | Original R1 Fusion 360 archive (`202 Ã— 152 mm` rectangular box) |
| [`Fusion CAD/DaniPad R1/Print/`](Fusion%20CAD/DaniPad%20R1/Print/) | Original R1 STL exports (including keycaps `Key 1..8`, `13 Fluted volume dial`, `14 Slider thumb`, `15 Hinge cassette`, `16 Folding foot`, `05 Display bezel`) |
| [`Fusion CAD/DaniPad R2 Compact/DaniPad R2 Compact.f3d`](Fusion%20CAD/DaniPad%20R2%20Compact/DaniPad%20R2%20Compact.f3d) | **Latest R2 Compact Fusion 360 archive** (compact curved pod enclosure + repositioned internals) |
| [`Fusion CAD/DaniPad R2 Compact/Print/`](Fusion%20CAD/DaniPad%20R2%20Compact/Print/) | Regenerated R2 STL exports (`01`, `02`, `03`, `04`, `06`, `07`, `11`, `12`) |
| [`Fusion CAD/DaniPad R2 Compact/Scripts/`](Fusion%20CAD/DaniPad%20R2%20Compact/Scripts/) | Fusion 360 Python API scripts (`fmcp.py` + `step1_*` through `step6_*`) used to build & verify R2 |
| [`Fusion CAD/DaniPad R2 Compact/Screenshots/`](Fusion%20CAD/DaniPad%20R2%20Compact/Screenshots/) | `reference_macropad.jpg`, `before_top.png`, `after_top.png`, `after_iso.png`, `after_back.png`, `after_side.png` |
| [`pcb-quote/`](pcb-quote/) | KiCad carrier/interconnect PCB (`codex-micro-quote-v1.kicad_pcb`), Gerbers, BOM/netlist JSON |

---

## 2. What Changed from DaniPad R1 â†’ DaniPad R2 Compact

R1 had a large rectangular footprint (`202 Ã— 152 mm`) with excessive empty space and multiple component/shell misalignments (the dial & halo were offset from the encoder shaft by `(3.5, 4.5) mm`, the 5 status lenses were off-center from the WS2812 pixels, the slider thumb & clamps were offset from the potentiometer lever, and the controls were scattered).

R2 Compact redesigns the enclosure and repositions all parts to match [`reference_macropad.jpg`](Fusion%20CAD/DaniPad%20R2%20Compact/Screenshots/reference_macropad.jpg) while keeping the two-tone design language (light upper shell `02` + white MX plate `03`, dark lower chassis `01` + dark internal cradles/carriers, opal knob halo `07`, cyan front light guide `11`, rear folding feet).

### Footprint & Shell Geometry (mm, Z-up world coordinates)
- **Body footprint:** Rectangle `x âˆˆ [-91, 72]`, `y âˆˆ [-55, 48]` (`163 Ã— 103 mm`, ~40% smaller area than R1) smoothly unioned with a circular knob pod centered at `(40, 48)` with `R = 32 mm` (reaching `y = 80 mm`, tangent to right wall at `(72, 48)`).
- **Fillets & wall:** Vertical corners: Front-Left `R16`, Front-Right `R16`, Back-Left `R14`, concave pod-to-back junction at `(8, 48)` `R12`. Top outer rim `R6`, bottom outer rim `R2`, `2.5 mm` shell wall thickness.
- **Z Split:** Lower chassis `01` spans `z = 0..13.4 mm` with an inward `2.6..3.8 mm` alignment tongue ring up to `z = 15.8 mm`; upper shell `02` spans `z = 13.4..30.0 mm` (deck underside at `z = 27.5 mm`).

### Aligned Component & Feature Coordinates (mm)

| Group | Component / Feature | R2 Center / Bounds (mm) | Notes |
|---|---|---|---|
| **Left column (`x = -64`)** | GC9A01 1.28" round display & bezel `05` | `(-64, 18)` | `Ã˜36.6 mm` deck cutout; `04` cradle (`OD40/ID28`, `z = 24.1..25.9`) with header slot & ears to `(-49, 39)` and `(-79, -3)` |
| **Left column (`x = -64`)** | Robocraze PS2 joystick | `(-64, -25)` | Rotated `-90Â°` around Z so header pins point `+Y`; `Ã˜34 mm` deck cutout with `2 mm` top chamfer; 4 posts at `(-74.1/-53.9, -38.7/-11.3)` |
| **Top row (`y = 18`)** | 5Ã— Status LED lenses + WS2812B bar | `y = 18`, `x âˆˆ {-25, -12.5, 0, 12.5, 25}` | Centered symmetrically above keys & aligned with display center; integral `02` light comb (`z = 19.4..27.5`) isolates each pixel and clamps PCB from above; `01` support posts at `(-6.25, 18)` & `(18.75, 18)` |
| **Key bank (`x = 0, y = -25`)** | 8Ã— Cherry MX switches & Key `1..8` | `x âˆˆ {Â±9.525, Â±28.575}`, `y âˆˆ {-15.5, -34.5}` | Unchanged key positions; recessed rounded-rect tray `x = Â±40.6, y = -46.5..-3.5` (`R4`, top fillet `R1`, `2 mm` skirt to `z = 24.4`); removable white switch plate `03` (`z = 22.8..24.3`) |
| **Knob pod `(40, 48)`** | KY-040 encoder, 12-LED ring, halo `07`, dial `13`, nut, saddle `06` | `(40, 48)` concentric | Encoder rotated `180Â°` (PCB extends `+Y`); `Ã˜52.4 mm` deck cutout; opal halo `07` (`ID38/OD52` `z = 27.3..30.2` + `ID51/OD53.6` flange `z = 26.4..27.4`); saddle `06` ears at `(59.2, 28.8)` and `(21.1, 66.9)` |
| **Right slider (`x = 57`)** | **Generic 60 mm slide pot (45 mm travel)** & thumb `14` | `x = 57, y = -17.5` | Travel `y = -40..5`; `9 mm` obround recess (`0.8 mm` deep), `3 mm` through slot (`y = -44..9`), 5 tick marks (`x = 63..67`); thumb `14` centered at `(57, -17.5)` |
| **Internal electronics** | ESP32 DevKit (`x = -40..-10.8, y = -7.6..45.3`), DRV2605L `(15, -28)`, LRA 1 `(-64, -30)`, LRA 2 `(44, -34)`, INMP441 mic `(-25, -35)`, support passives on carrier `12` (`-87.5..-41.5, 6..27.5, z = 10.5..12.1`) | Inside inner wall (`>= 2.5 mm` inset) | Support electronics raised `+4.5 mm` in Z onto `12`; mic acoustic port `Ã˜1.5 mm` through floor; front light guide `11` & strip shifted `+21 mm` to front wall |
| **Enclosure fasteners & feet** | 4Ã— Case screws/inserts, 4Ã— Elastomer pads, 2Ã— Folding foot cassettes | Corners `(-84,-40)`, `(65.5,-39)`, `(-84,31.5)`, `(65.5,26)` | Pads at `(-75,-46.5)`, `(57,-46.5)`, `(-35,41)`, `(8,41)`; left cassette `x = -77..-44.6`, right cassette `x = 19.8..52.2` at `y = 29..45` |

---

## 3. Important Assumptions & Known Open Items (Continue Here!)

### A. 60 mm Slider Assumption
- **What was modeled:** Replaced the `90 mm` SC608N potentiometer with a newly built generic **`Slide potentiometer 60 mm - 45 mm travel (generic, verify)`** component (Bourns PTA45-class envelope: `60 Ã— 9 Ã— 7 mm` body including end mounting tabs at `y = 10.5` and `y = -45.5` with `Ã˜2.2 mm` holes, `45 mm` travel, lever at `x = 57, y = -17.5`, terminals at `z = 12.5..18.5`).
- **Action needed:** Measure the exact physical 60 mm potentiometer you purchase (body length, mounting hole pitch, lever tang width/thickness, terminal pin positions) and update `01` pot posts, `02` slot/recess, and `14 Slider thumb` socket if needed before final 3D printing.

### B. Rear USB Port Cutout Bug (Must Fix Before Printing `01` & `02`!)
- During visual review of [`after_back.png`](Fusion%20CAD/DaniPad%20R2%20Compact/Screenshots/after_back.png), the rear USB cutout (`12 Ã— 7.5 mm R1.5`, centered at `x = -25.11, z = 14.87`, spanning the split `z = 13.4 mm`) **did not appear through the back wall (`y = 45.5..48.0`)** of `01 Lower chassis` and `02 Sculpted upper shell`.
- **Root cause:** In `step3_upper_shell.py` and `step4_lower_chassis.py`, the sketch was placed on an offset `xZConstructionPlane` (`4.4 * normal.y`) and `extrudeFeatures` cut symmetrically by `Â±6 mm`, which likely placed the plane on the wrong Y side or mapped `modelToSketchSpace` differently.
- **Easy fix:** In `DaniPad R2 Compact.f3d`, cut a `12 Ã— 7.5 mm` (`R1.5` corners) slot centered at `x = -25.11, z = 14.87` directly through `y = 43.0..50.0` on both `01 Lower chassis` and `02 Sculpted upper shell` (e.g., via `TemporaryBRepManager` boolean difference or an explicit extrude cut in Fusion UI), then re-export `01 Lower chassis.stl` and `02 Sculpted upper shell.stl`.

### C. Physical Fit Checks Before Final Print
1. **Joystick tilt clearance:** Verify the actual PS2 joystick hat full-tilt sweep inside the `Ã˜34 mm` chamfered deck opening.
2. **USB cable boot clearance:** Check plug shroud clearance against the `12 Ã— 7.5 mm` back-wall opening and ESP32 PCB recessed position (`y_max = 45.23 mm`).
3. **Printed parts reused from R1:** The 8 keycaps (`Key 1..8`), `05 Display bezel`, `13 Fluted volume dial`, `14 Slider thumb`, `15 Hinge cassette`, and `16 Folding foot` bodies were kept/repositioned without regenerating STLs in `DaniPad R2 Compact/Print/`. Reuse those STLs from `Fusion CAD/DaniPad R1/Print/`.

### D. Interference Check Status (R2)
Verified via world-space B-Rep intersection (`step6_interference_tbm.py` across all 586 visible bodies):
- **0 overlaps** between `01`, `02`, `04`, `06`, `07`, `11`, ESP32, display, joystick, ring, encoder, pot, DRV2605L, LRAs, mic, LED board, or flex strip.
- Only remaining intentional/untouched overlaps:
  - R1 hinge `pivot axle â†” axle head` press-fit (`12.30 mmÂ³`, untouched R1 group)
  - Through-hole leads of DIP-14 / electrolytics / resistors / ceramics passing into the `12 Hand wiring carrier` mounting plate (`0.63â€“2.60 mmÂ³`)
  - Cherry MX switch snap-retention clips inside the `14 Ã— 14 mm` `03` plate cutouts (`0.69 mmÂ³ Ã— 8`)

---

## 4. How to Resume on Your Other Laptop

1. **Clone this repository:**
   ```bash
   git clone https://github.com/amarnath3003/codex-micro.git
   cd "Codex Micro"
   ```
2. **Open the CAD model in Autodesk Fusion:**
   - **Option A (Cloud):** Sign into the same Autodesk account in Fusion and open **`DaniPad R2 Compact`** in `Default Project` (`urn:adsk.wipprod:dm.lineage:wVj-i-fTSd-KBu1hXJZwWw`).
   - **Option B (Local `.f3d`):** `File â†’ Open â†’ Open from my computerâ€¦` and select `Fusion CAD/DaniPad R2 Compact/DaniPad R2 Compact.f3d`.
3. **Connect an AI assistant via Fusion MCP (optional):**
   - In Fusion: `Preferences â†’ General â†’ API â†’ Enable Fusion MCP Server` (default endpoint `http://127.0.0.1:27182/mcp`).
   - All automation scripts and the standalone Streamable-HTTP client [`fmcp.py`](Fusion%20CAD/DaniPad%20R2%20Compact/Scripts/fmcp.py) are in `Fusion CAD/DaniPad R2 Compact/Scripts/`:
     ```bash
     python "Fusion CAD/DaniPad R2 Compact/Scripts/fmcp.py" <script.py> [ro]
     python "Fusion CAD/DaniPad R2 Compact/Scripts/fmcp.py" shot current out.png
     python "Fusion CAD/DaniPad R2 Compact/Scripts/fmcp.py" save
     ```

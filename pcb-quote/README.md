# Codex Micro PCB cost-estimation package

This is a real, routed **80 × 60 mm passive interconnect PCB**, intended to estimate the fabrication cost of a simple two-layer carrier for this project. It is a quotation prototype, not an approved final device PCB. No order has been placed.

## Upload for a quote

Upload **codex-micro-quote-v1-gerbers.zip** to the manufacturer's PCB quote page. The ZIP contains only fabrication layers and separate plated/non-plated drill files; keep the other project files out of the upload.

Suggested settings:

| Setting | Value |
|---|---|
| Board dimensions | 80 × 60 mm |
| Quantity | 5, or the vendor's minimum |
| Material | FR-4 |
| Copper layers | 2 |
| Thickness | 1.6 mm |
| Copper weight | 1 oz |
| Surface finish | Lead-free HASL |
| Solder mask / legend | Green / white |
| Assembly / stencil | None |
| Delivery format | Individual boards; no panelization |
| Special processes | None |

Check the upload preview detects the dimensions, both copper layers, both solder masks, the outline, 78 plated 1.0 mm holes and four non-plated 3.2 mm mounting holes. The bottom copper contains pads only, and the bottom legend is intentionally empty.

Quote entry: https://cart.jlcpcb.com/quote

JLCPCB advertises an eligible base price of US$2 for five two-layer boards up to 100 × 100 mm. This is a promotional reference, not a checkout quote for these exact settings or an India delivered price. Finish and other options may affect eligibility. Compare the total for delivery to India including shipping, taxes/import costs and fees. Divide the total by five for effective cost per board; the initial cash outlay is still the whole batch. Components, assembly, switches, controller, modules and enclosure are extra.

Manufacturer source, checked 27 September 2026: https://jlcpcb.com/help/article/how-do-i-place-an-order

## What this board does

Eight pairs of standard 2.54 mm single-row headers provide one-to-one connections between peripherals and a controller wiring harness. Each pair is electrically isolated from every other pair, including its labeled power and ground pins. It includes no MCU socket, shared power buses, regulators, input filtering, pull-ups, switch diodes, LED level shifting or haptic driver. The ESP32-S3 board and all controls/modules remain externally mounted and connected with wires. Module-native connectors require adapter cables.

Eight keys are provisional, following DESIGN-BRIEF.md. A proposed SPI display and two separate LED data connections are included for costing; final selections can alter the circuit and layout. The haptic connector is for a driver module's supply and I2C interface, not the actuator.

Pin 1 is the square pad; subsequent pins progress upward in the top-view preview. Pin labels below are proposed harness assignments, not verified physical pin orders on purchased modules. Route cables to the actual documented module pinout.

| Function | Peripheral / host header | Pins, beginning at pin 1 |
|---|---|---|
| Eight direct-wired keys | J1 / J2, 1×9 each | GND, K1, K2, K3, K4, K5, K6, K7, K8 |
| SPI display | J3 / J4, 1×8 each | 3V3, GND, SCK, MOSI, CS, DC, RST, BL |
| Joystick | J5 / J6, 1×5 each | 3V3, GND, X, Y, SW |
| Detented encoder | J7 / J8, 1×4 each | GND, A, B, SW |
| Slider | J9 / J10, 1×3 each | 3V3, GND, SIG |
| Haptic driver module | J11 / J12, 1×4 each | 3V3, GND, SDA, SCL |
| Ambient RGB | J13 / J14, 1×3 each | 5V, GND, DATA |
| Key indicators | J15 / J16, 1×3 each | 5V, GND, DATA |

The host harness must provide common grounds and appropriate power rails. The final pin/resource audit must check sufficient usable GPIOs, ADCs, native USB reservations and board-specific flash/PSRAM pins. LED supply/current, data-level shifting, display backlight drive and haptic circuitry still require selection and electrical review. No operating-current rating or functionality is established for this prototype. Do not use this package as final fabrication approval.

## Files and verification

- `codex-micro-quote-v1-gerbers.zip`: upload this for bare-board cost estimation.
- `gerbers/`: Gerber copper, mask, legend and profile files; Excellon PTH/NPTH drills.
- `board-preview.png`: top-view image rendered from independently parsed Gerber/drill files.
- `codex-micro-quote-v1.kicad_pcb`: editable PCB source generated from the same layout. It has not been opened or DRC-checked in KiCad because KiCad is unavailable here. This is a PCB-only source, without a schematic.
- `layout-and-netlist.json`: geometry, connector pin assignments and 39 isolated nets.
- `validation.json`: measured clearances and independent parser object counts.
- `build_pcb.py`: reproducible generator; requires Python, Pillow, Shapely and gerbonara.

Checks passed: independent parsing of all nine exported files; 78 plated holes, four mounting holes, 39 point-to-point routed nets; copper clearance at least 0.74 mm, copper-to-edge at least 4.78 mm, nominal annular ring 0.4 mm; silkscreen clear of pad openings. These are geometry and file checks, not electrical validation, manufacturer acceptance or KiCad DRC signoff.

The final board's size, layer count and special requirements determine how closely this quote predicts its price. This carrier deliberately excludes integrated switch footprints and module mounting geometry; a larger full-device PCB will need a new quote.

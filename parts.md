# Codex Micro — parts finalisation

Updated: 29 September 2026. This file records decisions made in the parts discussion. A recorded choice does not mean the part has been purchased or electrically validated.

## Controller — current state

| Item | Current decision |
|---|---|
| Main controller | Use the user's existing **30-pin ESP-WROOM-32 development board** as the first choice. The photo confirms the ESP-WROOM-32 module and 15 header pins on each side; the exact development-board manufacturer/revision is not yet known. |
| ESP32-S3 | No purchase planned at present. Reconsider only if native USB HID becomes a requirement or the completed pin audit shows the existing board is unsuitable. |
| Computer connection | Use the development board's own USB-to-serial connection and a Windows companion for device events and host status. The classic ESP32 is not a native USB HID device. |
| Analog inputs | Reserve three suitable **ADC1** inputs for joystick X, joystick Y, and the one slider. Confirm the actual board's exposed pins before assigning GPIO numbers. |
| Other direct connections | The detented encoder, SPI display, addressable lighting, I²S microphone, and I²C bus still need a final pin map after their exact parts are chosen. |
| Key inputs | An I²C input expander is **likely** for the provisional eight-key layout. It can share the I²C bus with a haptic driver, leaving the encoder directly connected. Exact expander and key count remain open. |
| 30-pin socket expansion board | The [Robu breakout board](https://robu.in/product/30pin-esp32-expansion-board-with-type-c-usb-and-micro-usb-dual-interface-for-esp32-esp-32-esp-32s-development-board/) is **optional** for easier wiring. It exposes the existing pins; it does not add GPIO or replace an I²C input expander. Check header spacing and orientation before purchase. Do not assume its USB-C port carries serial data without a verified circuit; plan to use the ESP32 board's USB port for PC communication. |

**Next controller checks:** confirm the physical board's pin labels and USB bridge, make a pin map after key/display/lighting selections, and calculate the supply current for the display, RGB LEDs, and haptic actuator. Include three I²S signal pins for the microphone. No controller-related accessory is finalised for purchase yet.

References: [ESP32 GPIO restrictions](https://docs.espressif.com/projects/esp-idf/en/v4.4.2/esp32/api-reference/peripherals/gpio.html) · [Espressif DevKitC pin guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html) · [comparable 30-pin breakout documentation](https://handsontec.com/dataspecs/module/ESP/ESP32%20Expansion%2030P.pdf).

## Keys — two Brown switch options; custom keycaps

- **Switch options:** choose one Brown pack later. Both [Gateron G Pro 3.0 Brown](https://meckeys.com/shop/accessories/keyboard-accessories/key-switches/gateron-g-pro-3-0-switch/) and [Regular Switch – 3pin Brown](https://meckeys.com/shop/accessories/keyboard-accessories/key-switches/regular-switch-3pin/) are 10-piece plate-mount packs, enough for eight keys and two spares. On 28 September 2026, the user's cart showed ₹189.05 for Gateron and ₹71.25 for Regular. The Gateron is a named, factory-lubed tactile switch; the Regular switch's exact feel and durability are less documented. **Both remain options; final purchase choice pending.**
- **Keycaps:** custom made for this device, with the desired icons and white reference-image appearance. **Confirmed approach; fabrication method and final dimensions remain open.** Design each cap for the selected switch's MX-style cross stem and test the fit before making the full set. No off-the-shelf keycap pack is planned.

The switches' “3-pin” designation means **two metal electrical contacts plus one plastic locating post**; only the metal contacts need soldering. Use a rigid plate to support the switches. The exact key matrix/expander wiring and any per-key RGB lighting remain to be designed.

## Display — two confirmed options

The finished device will have **exactly one display**. Both options below are confirmed for the shortlist; the shape and final purchase choice will be decided later.

| Shape | Option | Why it stays on the shortlist | Status |
|---|---|---|---|
| Circular | [Robu 1.28-inch round GC9A01 SPI TFT with soldered header](https://robu.in/product/128-inch-tft-lcd-display-module-round-240240-gc9a01-driver-spi-interface-with-soldering/) — SKU R267806, 240 × 240 | Ready-to-connect header; compact status, icons, and dial-style gauges. Robu showed ₹469 including GST and in stock when checked on 28 September 2026. | **Confirmed option** |
| Rectangular | [Robu 1.69-inch ST7789 SPI TFT, 8-pin version with soldering](https://robu.in/product/169-inch-tft-lcd-display-screen-module-240280-st7789-driver-8-pin-spi-interface-with-soldering/) — 240 × 280 | More usable space for chat names, status labels, and menus. Robu's category listing showed ₹429 including GST on 28 September 2026; exact module details and stock still need checking. | **Confirmed option** |

The [alternative red-board round module](https://robu.in/product/128-inch-tft-display-module-240240-gc9a01-driver-spi-interface-red/) has a loose header and a TF card slot. We have no planned need for removable display storage, so the soldered-header round option is preferred. Before final wiring or enclosure CAD, verify the chosen module's pin order, supply voltage, backlight connection, and physical dimensions.

## Five agent-status LEDs — two confirmed board options

The finished device needs **five separately controlled RGB indicators** in one row. Both eight-LED boards below are confirmed as options; choose **one board** for the device. Firmware can control five LEDs independently and leave the other three off. The enclosure must hide the unused LEDs and keep light from bleeding between the five visible indicators.

| Option | Listed details | Status |
|---|---|---|
| [Robocraze WS2812 8-bit RGB LED straight board](https://robocraze.com/products/ws2812-8-bit-rgb-led-straight) — SKU TIFEC0168 | 53 × 10 × 2 mm; ₹30 including GST, listed in stock on 28 September 2026. Compact and inexpensive. | **Confirmed; preferred** |
  | [Robu WS2812B 8-bit RGB LED pipeline module](https://robu.in/product/ws2812b-8-bit-rgb-led-pipeline-module/) | Listing identifies an eight-LED, 105 × 10 mm board; Robu's category showed ₹164 on 28 September 2026. Exact stock and wiring details still need checking. | **Confirmed alternative** |

Both boards use one ESP32 data signal and a 5 V LED supply. Final wiring should include a suitable 3.3 V-to-5 V data level shifter, common ground, and a brightness/current limit. Check the chosen board's pin labels and physical fit before enclosure CAD. A Robocraze buyer reported weak solder pads, so provide wire strain relief. Real agent states depend on the Windows companion integration being verified.

## Enclosure ambient ARGB — two zones selected

The two zones need up to **2 m total of 5 V, individually addressable WS2812B strip at 60 LEDs/m**. Cut the strip at marked cut points after measuring the printed enclosure: one length for the **outer enclosure light loop**, another for the **underside desk ambience**. Extra length can be left unused. **Purchase source still open.** [Robu's 1 m strip](https://robu.in/product/1m-ws2812b-5v-addressable-rgb-non-waterproof-led-strip-light-60leds-m/) is the established-store option at about ₹459 each, two needed. The cheaper [LightingKart 1 m Amazon listing](https://www.amazon.in/dp/B0HFX11SGD) was ₹249 on 29 September 2026, but its specified seller, [AtmanirbharBharat](https://www.amazon.in/gp/help/seller/at-a-glance.html?seller=A1NKESIH5AD790&asin=B0HFX11SGD), had only 33% positive seller feedback over the prior 12 months (24 ratings), so it does not meet the preferred-seller requirement. The previously recorded Amazon 2 m ASIN B0H68558VN returned a nonfunctioning product page on 29 September 2026 and is no longer a recommended purchase link.

Treat the two loops as **separately controlled ARGB chains** so their color and brightness can differ. The strip is flexible along its length but should not be bent sharply around enclosure corners; cut and bridge corners with short soldered wires where needed. Add diffusers/light channels for an even glow, mechanical support and strain relief. The key backlighting proposed in discussion is **not selected** here.

Two uncut metres could contain up to **120 LEDs**. Together with the selected 16-LED knob ring and one eight-LED status board, that is up to **144 physical WS2812 LEDs** before trimming. [Robu's WS2812B strip listing](https://robu.in/product/1m-ws2812b-5v-addressable-rgb-non-waterproof-led-strip-light-60leds-m/) estimates about **50 mA per LED at full white**, implying up to **7.2 A for LEDs alone** in that worst case. Actual demand depends on cut length, colors and brightness. Do not feed these strips through the ESP32 board's 5 V pin without a verified current path; choose a suitable 5 V distribution/supply and enforce a firmware brightness/current limit before running all lighting together.

## Main knob — ring confirmed; two encoder options

- **RGB ring:** [Robu 16Bit WS2812B 5050 circular board](https://robu.in/product/16bit-ws2812b-5050-rgb-led-built-in-full-color-driving-lights-circular-development-board/) — 16 individually addressable LEDs, 68 mm outer diameter, 5 V supply. **Confirmed choice.** This is a fixed light ring around the knob; it does not rotate with the cap.
- **Knob cap:** custom 3D print, with bore and height sized to the encoder shaft after the encoder is chosen. **Confirmed approach.**

The knob needs a physical click/detent during rotation and a separate press action. These two Robu products are the shortlisted ways to implement it; use **one encoder**, subject to a physical fit check with the ring:

| Form | Robu option | Why it remains an option | Status |
|---|---|---|---|
| Breakout module | [M274 / KY-040 rotary encoder module](https://robu.in/product/m274-360-degree-rotary-encoder-module-brick-sensor/) — SKU 11517 | Convenient ready-made board with A/B rotation signals and a push switch. Comparable M274/KY-040 units are described as having subtle rotational detents; Robu lists 20 cycles per revolution, which does **not** establish the exact number of clicks on the unit supplied. The PCB, header and solder joints may complicate ring placement. | **Confirmed option** |
| Bare encoder | [Hongyan EC11H 7CE20P1ZD20](https://robu.in/product/hongyan-ec11h-7ce20p1zd20-rotary-encoder-with-push-button-switch-vertical-plug-in-5-pin/) — SKU R185173 | Bare 5-pin push encoder with a listed 6 mm shaft, allowing a smaller custom support board or direct soldered wiring behind the ring. A seller of this exact SKU describes 20 pulses and 20 positions. It is a functional bare alternative, **not a verified identical internal part** to the generic M274 module. | **Confirmed alternative** |

**Provisional size targets for the reference-image look:** The [same generic 16-LED ring sold elsewhere](https://techtonics.in/product/16-bit-ws2812b-5050-rgb-led-built-in-full-color-driving-lights-circular-development-board/) is listed as 68 mm OD, 54 mm ID and about 3 mm high; Robu confirms the 68 mm OD, but measure the received board's opening, pads and LEDs before CAD. A [comparable M274 module](https://www.robogears.in/shop/9314-ky-040-360-degree-rotary-encoder-module-with-push-button-3506) is listed around 32 × 19 mm in plan; its shaft offset, solder joints and usable shaft height are not established for the Robu unit.

| Feature | Starting CAD target, subject to a fit print |
|---|---|
| Printed cap | 54–56 mm top diameter, 48–50 mm lower section diameter, 14–16 mm exposed height. Keep it light and hollow; size its shaft bore from the selected physical encoder. |
| Visible diffused halo | Approximately 56–68 mm diameter annulus, giving about 6 mm of visible radial glow. Start with a frosted diffuser and a 4–6 mm LED-to-diffuser mixing gap, then test for visible LED dots. |
| Moving clearance | Start with 1.5–2 mm between the cap and fixed diffuser at rest, leaving room for the press action and print tolerances. The wider cap top may overhang the 54 mm ring opening only if it stays above and clear of the fixed ring. |
| Enclosure space | Reserve at least 70 mm for the ring pocket, plus surrounding structure and wire exit. The actual pocket and bezel dimensions follow measurement of the purchased ring. |

Allow room for the 68 mm ring, its solder pads/wires and a diffuser. Check axial as well as radial clearance before choosing between the module and bare encoder. Secure the encoder to the enclosure or a rigid support; do not let the LED ring carry turning or pressing forces. Measure the received shaft before printing the final cap, and count the actual detents. The ring and five status LEDs share the need for a 5 V supply and a 3.3 V-to-5 V data-level interface; final current and wiring plan remains open.

## Joystick — breakout module selected

Use **one [Robu PS2 Joystick Module Breakout Sensor](https://robu.in/product/joystick-module-ps2-breakout-sensor/)** (SKU 11484). This is the sole joystick choice for the current parts list; the previously noted bare PS4-style stick kit is superseded. Robu lists a roughly **34 × 34 × 15 mm** board with a 2.54 mm pin interface; allow additional clearance for the thumb cap and its full tilt. The listed price was about **₹32 including GST** on 28 September 2026, subject to change.

The breakout provides two analog axes and a centre push switch. Reserve **two ESP32 ADC1 inputs** for X/Y and **one digital input** for the press. Robu describes the module as 5 V, so verify its actual circuit and output range before connecting it to the 3.3 V ESP32; the ADC pins must never receive 5 V. Confirm the received pin labels, mounting holes, total height and stick travel before enclosure CAD. Add centre calibration and a dead zone in firmware.

## Linear slider — long-travel leading option

The device needs **one** manual analog slider. The previously recorded Elecrow Crowtail CT0022LP has only 30 mm of travel, which the user considers too short for the reference-image layout. Its earlier selection in `DESIGN-BRIEF.md` and `DEVICE-LIST.md` is therefore superseded for the current parts discussion.

| Item | Current choice and evidence | Status |
|---|---|---|
| Long-travel fader | **Electronic Spices SC608N B10K**, single-channel 10 kΩ linear slide potentiometer. The [seller's product page](https://electronicspices.com/product/sc608n-b10k-90mm-single-channel-linear-slide-potentiometer-pack-of-1pcs/) specifies a **90 mm body and 74 mm travel**, metal body and carbon element. Search for the exact model on [Amazon India](https://www.amazon.in/s?k=Electronic+Spices+SC608N+B10K+90mm); confirm the listing is B10K before ordering. | **Leading option; purchase and physical fit not yet confirmed** |

Amazon product pages could not be independently opened during the 28 September 2026 check. A third-party Amazon price index showed roughly ₹99–₹160 across SC608N B10K listings; treat that only as a lead, not a verified Amazon quote. The seller's own page showed ₹69 but a waitlist at that check. The **90 mm** in the title is the overall part length, not the slide distance. The related SC6021N B10K has a [seller-stated 75 mm body and 67 mm travel](https://electronicspices.com/product/sc6021n-b10k-75mm-single-channel-linear-slide-potentiometer-pack-of-1-pcs) if the 90 mm part proves too long for the enclosure.

Plan a rigid mount and a custom printed fader cap. Measure the received part's actual travel, mounting points, lever cross-section and underside clearance before cutting the case. Wire the pot as a 3.3 V voltage divider into one ESP32 ADC1 pin, after identifying its three electrical terminals; never put a 5 V wiper signal on the ESP32 ADC. Apply endpoint calibration, filtering and soft takeover in firmware.

## Haptics — two Robu LRAs and one driver selected

| Item | Exact part | Quantity | Status |
|---|---|---:|---|
| LRA motors | [Robu Linear Coin Vibration Motor, 8 mm diameter × 3.2 mm thickness](https://robu.in/product/linear-coin-vibration-motor8-mm-dia-3-2mm-thickness/), SKU 1358111 | 2 | **Selected.** Robu listed ₹113 each on 28 September 2026. Its AC Vrms rating and Z-axis vibration identify it as an LRA; coil resistance and resonant frequency are not published for this exact part. |
| Haptic driver | [SmartElex DRV2605L board at Robu](https://robu.in/product-category/motor-drivers-motor-drivers-smartelex/), SKU R189058 | 1 | **Selected.** Robu listed ₹165 on 28 September 2026. |

Robu lists **0.1–1.9 Vrms AC** and **80 mA maximum** per motor. Before connecting both motors to one output, measure each coil's resistance and check their combined parallel resistance against the DRV2605L's [8 Ω minimum load specification](https://www.ti.com/lit/ds/symlink/drv2605l.pdf). Confirm the resonant frequency, board supply, output waveform and voltage across each motor on the bench. These parts are selected for the list, but **two-motor electrical compatibility is not yet verified**.

The intended wiring is **two LRAs in parallel on the single driver's OUT+ and OUT−**, subject to that load check, in **LRA open-loop mode** at the motors' measured resonance and within their voltage rating. A [TI support answer](https://e2e.ti.com/support/motor-drivers-group/motor-drivers/f/motor-drivers-forum/719410/drv2605-driving-two-lra-with-single-drv2605) recommends one LRA per driver for best results and permits two only with open-loop limitations. On one driver the motors always receive the same effect; their resonance is not tracked individually, so perceived strength may differ. If the load check fails, this one-driver design must be revised before wiring.

The selected quantities total about **₹391** at the observed prices, excluding shipping or other charges. Purchase and bench validation remain pending.

## Microphone — selected

Use **one [INMP441 I²S MEMS microphone module from Robocraze](https://robocraze.com/products/inmp441-mems-high-precision-omnidirectional-microphone-module-i2s)** (SKU TIFSS0259). Robocraze listed **₹148 including GST** on 28 September 2026. The [INMP441 chip datasheet](https://robu.in/wp-content/uploads/2021/05/INMP441.pdf) specifies 3.3 V operation, 24-bit I²S output, 61 dBA signal-to-noise ratio and 60 Hz–15 kHz frequency response. This is the selected **on-device voice microphone**; purchase and acoustic testing are pending.

Reserve **three ESP32 signal pins** for I²S bit clock (SCK), word select (WS) and data (SD); the module also needs 3.3 V and ground, with its L/R channel-select pin tied appropriately. The INMP441 is **bottom-ported**, so align the breakout's sound hole with an enclosure opening and keep it clear of glue, dust and internal obstructions. Check the received module's pin labels and port orientation before CAD and soldering.

The existing ESP32 board's USB connection is serial, so this microphone will **not appear automatically as a Windows recording device**. On-device voice input requires firmware to capture samples and a Windows companion/audio path to deliver them to the intended application. Confirm that path before treating push-to-talk as complete.

## Basic electronics — planned support parts

These are working quantities for the hand-wired build; confirm footprints, onboard components, the LED layout and the final ESP32 pin map before ordering.

| Part | Working quantity | Use / status |
|---|---:|---|
| **74AHCT125 quad buffer / 3.3 V-to-5 V level shifter**, preferably a hand-solderable DIP part | 1 | Planned for the four selected WS2812 data chains: knob ring, agent-status bar, outer loop and underside loop. Power the buffer at 5 V and provide a common ground. [Level-shifting guide](https://learn.adafruit.com/neopixel-levelshifter). |
| **330–470 Ω resistors** | 4 planned | One in series with the data input of the first LED of each of the four selected WS2812 chains. [LED wiring guide](https://learn.adafruit.com/adafruit-neopixel-uberguide/powering-neopixels). |
| **500–1000 µF electrolytic capacitors, rated at least 10 V** | 2 planned | One near each major strip's 5 V power entry; check polarity. Revisit decoupling for the ring/status branches in the final power layout. [LED power guide](https://learn.adafruit.com/adafruit-neopixel-uberguide/powering-neopixels). |
| **0.1 µF ceramic capacitors** | At least 4 | One at each of the three ESP32 ADC inputs (joystick X/Y and slider) for filtering, plus one at the 74AHCT125 supply pins. Add local bypassing for other bare ICs if their boards do not provide it. [Espressif ADC guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/schematic-checklist.html). |
| **MCP23017 16-bit I²C input expander**, preferably a hand-solderable breakout or DIP part | 1 provisional | Likely way to read eight keys individually and preserve ESP32 GPIOs. Its configurable input pull-ups mean the direct-wired keys need no matrix diodes or separate pull-up resistors. Confirm the pin map before purchase. [Microchip product page](https://www.microchip.com/en-us/product/MCP23017). |

**No transistor or flyback diode is planned for the LRAs:** the DRV2605L board drives them directly. **No key diodes are planned** with one input per key on the expander; revisit this only if a scanned key matrix is chosen instead. Check whether the selected I²C modules already provide pull-up resistors to **3.3 V** before adding external ones. The 5 V supply/current path, protection and connector choices still need a complete power plan.

## Budget — one complete device

Planning estimate in Indian rupees as of 29 September 2026. Buy **one** of each alternative (one display, one status-LED bar, one encoder, one switch pack). The existing ESP32 costs ₹0. “Average” means a likely planning amount, not an average of seller quotes. Prices exclude tools and paid design/assembly labour.

| Item | Min | Average | Max |
|---|---:|---:|---:|
| Existing ESP32 | ₹0 | ₹0 | ₹0 |
| 8 keys + 2 spare switches; custom caps priced with printing below | ₹71 | ₹130 | ₹189 |
| One display | ₹429 | ₹449 | ₹469 |
| One five-status-LED board (8 LEDs, 5 used) | ₹30 | ₹30 | ₹164 |
| Two 1 m enclosure ARGB strips, using the established Robu price | ₹918 | ₹918 | ₹918 |
| 16-LED knob ring + one push encoder | ₹136 | ₹144 | ₹149 |
| One long-travel slider | ₹69 | ₹115 | ₹160 |
| Joystick breakout | ₹32 | ₹32 | ₹32 |
| Two LRAs + one driver | ₹391 | ₹391 | ₹391 |
| INMP441 microphone | ₹148 | ₹148 | ₹148 |
| Input expander, level shifter, resistors, capacitors, wire/connectors | ₹300 | ₹600 | ₹1,100 |
| Suitable 5 V power supply and distribution hardware | ₹700 | ₹1,000 | ₹1,500 |
| Printed enclosure, 8 keycaps, knob/fader caps, diffusers and mounts | ₹600 | ₹1,400 | ₹2,400 |
| **Miscellaneous allowance** | **₹500** | **₹500** | **₹500** |
| Delivery from multiple sellers | ₹150 | ₹300 | ₹600 |
| **Estimated total** | **₹4,474** | **₹6,157** | **₹8,720** |

**Practical budget: about ₹4,500–₹8,700; plan around ₹6,200.** The fixed-price lines use the observed prices above; support parts, supply, printing and delivery are allowances, not checkout quotes. The enclosure strip seller, exact power supply, input expander, enclosure mass and final option choices remain open. The ₹500 miscellaneous line is separate from delivery and already included in the total. Printing cost will depend heavily on the finished CAD and whether printing is done at home or by a service. A 5 V supply must be sized against the final LED count and brightness limit; it is not a settled purchase yet.

# Device parts list

## Added parts

| Part | Quantity for device | Product / SKU | Price reference | Status |
|---|---|---|---|---|
| PS4-style two-axis analog joystick with thumbstick cap | 1 | Robu PS4 3D Analog Joystick Kit — R264375 | ₹189 for the pictured kit, including two sticks/caps; from the user's screenshot, not a fresh quote | Added to list; pinout, dimensions and push-click to verify |
| Linear slider/fader | 1 | Elecrow Crowtail-Linear Potentiometer V2.0 — manufacturer SKU CT0022LP | Price to verify before purchase | Confirmed by user; 10 kΩ, 30 mm travel, continuous analog control |
| Microcontroller | 1 | User's existing classic ESP32 development board (exact model pending) | Already owned | Use this as the first controller choice; check exposed pins and USB-to-serial bridge before final wiring. ESP32-S3 is an optional alternative if native USB HID becomes necessary. |

[Joystick product listing](https://robu.in/product/ps4-game-joystick-3d-analog-axis-3d-joystick-module-potentiometer-with-2xblack-thumbsticks-2-x-black-thumbsticks-2-x-analog-stick-potentiometers-1x-screwdriver/)

[Slider purchase listing](https://robu.in/product/elecrow-crowtail-linear-potentiometer-v2-0/) · [Slider manufacturer specifications](https://www.elecrow.com/crowtail-linear-potentiometer-p-1272.html)

Slider installation notes:

- Manufacturer dimensions: approximately 60 × 20 × 18 mm; travel: 30 mm. Verify the received module before final CAD.
- Mount the module securely and provide clearance for the cap and full travel.
- Verify connector pinout and schematic before wiring; keep the ADC signal within ESP32 limits using a verified 3.3 V-compatible connection.
- This is a smooth slider, without three specified physical click positions. Three software zones remain possible.
- Include endpoint calibration, filtering and soft takeover for externally changeable values.

Joystick installation notes:

- Use one joystick/cap in the device; the second pictured stick/cap is a spare.
- Bare component requiring soldered connections and a secure mount; no custom PCB is required.
- Verify potentiometer terminals and any push-switch terminals before wiring.
- Connect potentiometer endpoints to 3.3 V and ground, with X/Y wipers going to two suitable ADC1 inputs on the selected ESP32 board.
- Measure the actual part before finalizing enclosure mounting and thumbstick clearance.
- Implement centre/range calibration and a dead zone.
- Generic-part centring accuracy, operating life and exact resistance are not established by the information reviewed.

## Remaining selections

### Rotary encoder requirement and candidates

Use one incremental rotary encoder with physical click detents and a push switch. Target approximately 20–30 detents per revolution for menus and value adjustments. The detents provide mechanical feedback without a motor or separate haptic driver. The exact encoder has not yet been confirmed.

| Candidate | Evidence / suitability | Price reference |
|---|---|---|
| [Alps Alpine EC11E15244G1](https://tech.alpsalpine.com/e/products/category/encorders/sub/01/series/ec11e/) | Manufacturer documents 30 detents, 15 pulses per revolution, push switch with 0.5 mm travel and a 20 mm flat shaft. Preferred documented candidate; local sourcing and mounting to verify. | Not sourced yet |
| [Robu EC11 module with knob cap](https://robu.in/product/EC11%20Rotary%20Encoder%20Module%20with%20Knob%20Cap%20for%20Development%20Boards/) | Low-cost ready-made wiring option including knob cap. Exact detent count, tactile feel and push-switch details were not available in the fetched listing; verify before treating it as the final choice. Stock not verified. | ₹93 in refreshed category listing reviewed on 27 September 2026; earlier fetch showed ₹99 |
| [Robocraze KY-040 rotary encoder module](https://robocraze.com/products/rotary-encoder-module) — SKU TIFEC0097 | Listing specifies 20 cycles per revolution; this is not explicit proof of 20 physical detents. Package lists one module; separate cap inclusion and push-switch details to verify. Page showed in stock and Add to cart at review. | ₹54 including GST, shipping extra as applicable |
| [Robu DFRobot Fermion EC11 breakout](https://robu.in/product/rotary-encoder-module/) — DFRobot SEN0235 / Robu R165719 | Documented 3.3–5 V module with A/B outputs and push switch. Manufacturer wiki specifies 20 pulses; linked encoder datasheet marks 30 detents. Verify supplied variant/count due to this discrepancy. More documented local candidate; cap and stock not verified. | ₹389 in current DFRobot category listing; older search snapshots showed ₹347 |

[DFRobot specifications](https://wiki.dfrobot.com/sen0235/) · [Linked encoder datasheet](https://dfimg.dfrobot.com/wiki/17574/SEN0235_ec11_datasheet_v1.pdf) · [Robu DFRobot price category](https://robu.in/product-category/df-robot-iot-sensors-and-modules/).

Separate knob-cap option: [Robu MF-A03, 6 mm shaft, pack of five](https://robu.in/product/mf-a03-potentiometer-knob-cap-6mm-5-pcs/) listed at ₹135 in the [accessories category](https://robu.in/product-category/potentiometer-accessories/) on 27 September 2026. Bore profile, fit and stock remain to verify against the exact encoder. A custom printed cap is also viable after measuring the shaft. The encoder mechanism supplies the detents; the cap does not.

[Robu rotary encoder category](https://robu.in/product-category/rotary-encoder/). Price is a listing reference, not a checkout quote.

Encoder installation notes:

Additional purchase listings found after the user clarified that mechanical rotation clicks are required (reviewed 27 September 2026; candidates, not confirmed purchases):

- [Robogears KY-040 with push button](https://www.robogears.in/shop/9314-ky-040-360-degree-rotary-encoder-module-with-push-button-3506): ₹70 including tax. Seller explicitly describes subtle detent/click feedback, continuous rotation, integrated push button and 3.3–5 V operation. This supports the KY-040 type as a budget candidate; it does not establish identical mechanics for the Robocraze unit.
- [Circuitcomps EC11, CC-000853](https://circuitcomps.com/products/ec11-rotary-encoder-20mm-knurled-shaft-with-push-switch): ₹47.25, page showed three in stock. Seller explicitly lists 18 detents and a push switch. Bare encoder; knob cap and secure soldered mounting required. Exact manufacturer/datasheet not supplied in reviewed text.
- [LionCircuits Alps EC11E15244G1](https://www.lioncircuits.com/parts/EC11E15244G1): ₹491.33, page says in stock and ships in 7–10 days. Manufacturer-confirmed 30 detents and push switch; cap required. Verify checkout totals and shaft dimensions.

These are listing observations, not physical validation of click strength, wobble or operating life. For a KY-040 breakout on ESP32, power its pull-up circuitry from 3.3 V after checking the board wiring; do not feed 5 V pull-up signals to GPIOs. Decode/debounce inputs and securely mount the received part for the final build.

- Secure the encoder mechanically to the enclosure; solder joints must not carry knob forces. Verify the selected part's mounting hardware and dimensions before CAD.
- Match the knob bore to the actual shaft profile and size.
- Use verified 3.3 V-safe A/B and switch wiring. Check breakout pull-ups before connecting to the ESP32.
- Decode and debounce the actual encoder so each physical detent advances one UI step. Pulse count and detent count can differ, as on the Alps candidate.
- Rotation changes the displayed value/menu selection; press confirms. Separate case haptics remain optional feedback for other events.

### Display shortlist

Display shortlist: the user's round display plus four alternatives. These are options for **one** display in the device, not five parts to purchase. No final display selection has been confirmed.

| Option | Resolution / interface | Listed price reference | Best fit / tradeoff |
|---|---|---|---|
| [User-supplied 1.28-inch round TFT, GC9A01, with soldering](https://robu.in/product/128-inch-tft-lcd-display-module-round-240240-gc9a01-driver-spi-interface-with-soldering/) | 240 × 240, SPI, color; based on supplied listing title | Not verified: linked page failed to load during review | Circular status rings, gauges and a central icon/value. Round edges limit text/list layouts. Exact dimensions, supply and included header details still to verify. |
| [1.8-inch SPI TFT module with PCB](https://robu.in/product/1-8-inch-spi-128160-tft-lcd-display-module-pcb-arduino/) — SKU 43400 | 128 × 160, SPI, color; ST7735 family | ₹339 | Budget color recommendation. Rectangular menus and short labels; relatively low resolution. |
| [SmartElex 1.69-inch TFT module](https://robu.in/product/smartelex-1-69-inch-tft-lcd-display/) | 240 × 280, SPI, color; ST7789V3 | ₹699 | Compact, higher-resolution rectangular interface. Smaller physical text unless the UI uses appropriately sized fonts. |
| [1.3-inch I2C OLED module, 4-pin white](https://robu.in/product/1-3-inch-i2c-oled-display-module-4-pin-white/) | 128 × 64 monochrome, I2C; exact controller to verify | ₹295 | Simple readable status text with only two signal wires; no color and limited room for graphics. |
| [SmartElex 2.4-inch TFT, 240 × 320](https://robu.in/product/smartelex-2-4-tft-display-240x320/) | 240 × 320 color; exact module driver/interface to verify before wiring | ₹739 | Larger screen for names, menus and multiple status fields; requires more enclosure area. |

Price sources reviewed on 27 September 2026: [Arduino display category](https://robu.in/product-category/display-for-arduino/), [SmartElex category](https://robu.in/product-category/smartelex-tft-display/) and [OLED category](https://robu.in/product-category/oled-display/). Prices are category listings, not checkout quotes; verify stock, taxes and shipping before purchase. Detailed specifications for the generic OLED and round module were not available through the fetched product pages.

[1.69-inch module documentation](https://robu.in/wp-content/uploads/2026/03/SmartElex-1.69-inch-TFT-LCD-module-5.pdf). GC9A01, ST7735 and ST7789 controller families are supported by [TFT_eSPI](https://github.com/Bodmer/TFT_eSPI), which supports ESP32-S3. Exact display initialization and module wiring still need configuration and validation. OLED uses a separate driver library appropriate to its verified controller. Touch input is not required by the current brief.

### Haptic mechanism proposal

Preferred architecture: ESP32 → I2C → DRV2605L breakout → one LRA attached to a rigid enclosure surface near the user's hand. The actuator vibrates the enclosure for short confirmation/attention effects. Actual sensation depends on enclosure mass, actuator force, mounting and hand contact, and must be assessed before final CAD. This remains a proposal, not a user-confirmed part selection.

| Part | Purchase candidate | Listed price reference |
|---|---|---|
| Haptic driver, quantity one | [SmartElex DRV2605L, Robu R189058](https://robu.in/product/smartelex-haptic-motor-driver-drv2605l/) | ₹165 |
| Preferred actuator, quantity one | [Linear coin vibration motor, 8 mm diameter × 3.2 mm, Robu 1358111](https://robu.in/product/linear-coin-vibration-motor8-mm-dia-3-2mm-thickness/) | ₹113 |
| Alternative actuator, replacing the LRA | [ERM coin motor, 8 mm × 3.4 mm, Robu 1368284](https://robu.in/product/erm-coin-vibration-motor-8mm-dia-3-4mm-width-wire-length-26-mm/) | ₹64 |

Reviewed 27 September 2026: [driver price category](https://robu.in/product-category/motor-drivers-motor-drivers-smartelex/) and [actuator price category](https://robu.in/product-category/vibration-motor/). LRA + driver subtotal ₹278; ERM + driver subtotal ₹229, excluding shipping and any additional power/mounting parts. Stock and checkout totals not verified. Detailed product pages fetched only site navigation.

[TI DRV2605L specifications](https://www.ti.com/product/DRV2605L) establish ERM/LRA support, I2C effect triggering, automatic LRA resonance tracking and feedback-controlled drive/braking. The IC's capability does not establish the exact breakout wiring or actuator match.

- Obtain current actuator specifications before final selection: actuator type, rated/max drive voltage, rated current and LRA resonance frequency. Older Robu category text for 1358111 specified 0.1–1.9 Vrms AC and 80 mA max, but resonance was not established.
- Check breakout schematic, supply and I2C pull-up voltage; ESP32 signal lines must be 3.3 V-safe. Budget peak driver load together with display and RGB loads.
- Connect the actuator between driver OUT+ and OUT−; use the correct LRA/ERM mode, voltage limits and calibration. Do not drive the actuator directly from GPIO or power an LRA with steady DC.
- Mount securely with a rigid, thin attachment and wire strain relief. Avoid rattles and an excessively soft mount that isolates vibration from the hand-contact surface.
- Implement selectable intensity, mute, one short confirmation pulse and distinguishable attention patterns. Host-derived effects require verified real status integration.
- No custom PCB required: a driver breakout, secure soldered connections and a printed actuator mount suffice.

| Component | Required quantity | Selection status |
|---|---|---|
| Mechanical keys, switches and caps | Small key bank; count TBD | Not selected |
| Rotary encoder/knob with push-click | 1 | Physical detents required; candidates recorded above, exact part pending |
| Display module | 1 | Not selected |
| Ambient RGB strip and diffuser | 1 set | Not selected |
| Haptic driver and actuator | 1 set, preferably included | DRV2605L + LRA preferred proposal above; exact match and user selection pending |
| Classic ESP32 controller board | 1 | User already owns one; exact board, usable pin count and USB-to-serial connection pending verification |
| Wiring, connectors and support circuitry | 1 set | To specify |
| Printed enclosure and mounting hardware | 1 set | To design |
| Custom carrier PCB | Optional, cost dependent | Soldered wiring construction must remain viable |

Adding a part records the selection; it does not mean it has been ordered or electrically validated.

### Controller choice: existing ESP32 versus ESP32-S3

The existing classic ESP32 can read the joystick X/Y and slider, scan keys, decode the clicky encoder, drive an SPI display and addressable RGB, and control a DRV2605L over I2C. Allocate the three analog signals to **ADC1**, especially if Wi-Fi is enabled; ESP32 ADC2 is shared with Wi-Fi. Input-only GPIO34–39 can serve analog inputs when they are exposed on the actual board. A provisional eight-key 2×4 matrix uses six GPIOs (with diodes if simultaneous key presses must be reliable). The whole proposed device needs roughly 20–22 signal pins depending on display and push-switch wiring, so the actual board's exposed pins must be counted before assigning GPIOs; an I2C key expander remains a fallback.

Classic ESP32 boards normally expose USB through a USB-to-UART bridge. That supports a wired protocol with our Windows companion application, including control events and real status updates, but it does **not** make the device a native USB keyboard/HID controller. ESP32-S3 is only required if we decide on native USB HID/composite behavior or if the specific existing board lacks enough accessible GPIOs. Check the exact board model, pin labels, flash/boot constraints, USB connector and power capacity before a final wiring plan.

[Espressif ESP32 GPIO restrictions](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/gpio.html) · [ADC and Wi-Fi sharing](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/peripherals/adc/adc_oneshot.html) · [ESP32 UART/USB bridge](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-guides/stdio.html) · [ESP32-S3 USB device classes](https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32s3/api-reference/peripherals/usb_device.html)

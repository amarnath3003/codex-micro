# DIY Codex Micro — finished-device design brief

Updated: 27 September 2026. Status: proposed architecture; component selection, budget, wiring, CAD and software compatibility remain to be established. The goal is a complete device suitable for daily use. Development tests are steps toward that goal, not the final deliverable.

## User requirements

- A small set of mechanical keys; exact count remains open.
- Exactly one joystick and one dial/knob; the dial must have physical click detents rather than smooth rotation.
- Use the user's existing classic ESP32 board if its exposed pins and USB-to-serial bridge pass the board audit; ESP32-S3 remains optional for native USB HID.
- Exactly one display.
- Ambient RGB lighting, such as a diffused perimeter strip.
- Haptic feedback, preferably included.
- Exactly one physical slider like the supplied image.
- A custom PCB only if affordable; construction must be viable without custom PCB fabrication.

The reference image shows yellow fader caps in parallel slots. It establishes the desired physical interaction and appearance; it does not reveal electrical specifications or whether the original controls are motorized. The user's latest instruction specifies only one slider, regardless of the number in the reference photo.

## Proposed configuration

| Element | Proposed configuration | Purpose |
|---|---|---|
| Keys | Small key bank; eight keys in two rows of four is a provisional layout only | Configurable agent selection/actions |
| Switches | MX-compatible switches; final wide-key mechanism to be selected | Consistent feel and replaceable caps |
| Joystick | One compact two-axis analog stick, with press if supported by the selected part | Directional actions/navigation |
| Dial | One incremental rotary encoder with physical detents and push switch; approximately 20–30 detents per revolution proposed | Tactile menu selection and configurable adjustment |
| Display | Approximately 1.69–2 inches, color SPI TFT on a ready-made module | Selected chat, state, mappings, and device settings |
| Slider | One user-confirmed Elecrow Crowtail-Linear Potentiometer V2.0, 10 kΩ, 30 mm travel | One configurable continuous control with a visible position |
| Ambient RGB | Short addressable strip behind a separate diffuser | Overall selected-chat state and attention cues |
| Key indicators | Independently addressable indicators near or under assigned agent keys; count follows final key layout | Distinguish the state of multiple chats |
| Haptics | One driver module and a matched actuator, preferably LRA | Short selection, completion and attention pulses |
| Controller | User's existing classic ESP32 board, subject to model/pin audit | Firmware, serial input/output, display and peripherals |
| Connection | Wired USB-to-serial baseline through the existing board's connector; final external connector to match enclosure design | Reliable power and desktop companion communication |

Exactly one slider, one knob, one display and one joystick are user requirements. Key count and component sizes remain proposals. A custom PCB is not required to implement this configuration. Ready-made controller, display and driver modules contain their own PCBs.

## Proposed physical arrangement

```text
REAR: recessed wired USB connection (connector to suit selected board/enclosure)

 [      Color display      ] [ Dial ] [ Joystick ]

 [ Key 1 ][ Key 2 ][ Key 3 ][ Key 4 ]  | Slider |
 [ Key 5 ][ Key 6 ][ Key 7 ][ Key 8 ]  |        |

 Diffused ambient lighting around the base
```

This is a functional arrangement, not dimensioned CAD. Display sightline, comfortable reach, cap spacing, fader travel, and cable clearance will determine the final footprint. Do not force the extended feature set into the original device's footprint.

## Control behavior

The dial should be the main menu control: rotate to move/change a value, press to select, long-press to open device settings. Physical detents provide tactile steps; firmware must debounce the selected encoder and map each detent to one UI step, accounting for its pulse/detent relationship. The display should always identify the current dial/fader mappings. Joystick direction mappings and key actions should be configurable.

The single slider can control computer volume, ambient brightness, or a configurable application parameter, selected through the display/menu. It controls one assigned parameter at a time. A reasoning assignment would use discrete labeled steps, and only be enabled after the desktop integration exposes a working action. Reasoning is not inherently a continuously adjustable parameter.

Fader firmware needs endpoint calibration, filtering, hysteresis and sensible event-rate limits. For mappings whose value can change externally or when switching chats/profiles, use soft takeover: do not apply the fader until its physical position reaches the current software value. Show that pickup point on the display. This avoids unintended jumps.

The display may show connection/profile, selected chat name/state, reasoning setting where available, and control values. Full chat text is outside the initial proposed scope. Show an explicit disconnected or stale state if host updates stop; never present simulated status as real feedback.

Ambient RGB should use restrained steady status colors and occasional attention pulses, with brightness and animation settings. Independent agent indicators prevent one ambient color from hiding the other agents' states.

Haptics should be configurable and muteable. A case-mounted actuator gives tactile vibration when the user touches the device; it does not create programmable resistance or detents in the dial/faders. A motorized dial or fader would be a separate electromechanical design.

## Finished construction without a custom PCB

Use a rigid printed switch plate and properly mounted faders, encoder, joystick and display. Solder the internal wiring and use a small perfboard/stripboard for distribution and support circuitry. Use connectors rated for their circuits, locking connectors where practical, wire labeling, insulation, strain relief, and restrained wire bundles. Do not use a solderless breadboard or loose jumper leads as the final internal assembly.

The enclosure should have screw-fastened access, heat-set inserts where suitable, a protected display window, a separate translucent diffuser, stable feet and accessible firmware recovery controls. Mount the controller and modules on standoffs. Keep wiring clear of moving faders and fasteners. Choose a haptic mounting point that transfers vibration without rattling the enclosure or display.

Complete a pin/resource audit before buying the board: keys or key matrix, encoder, SPI display, two joystick ADC channels, one slider ADC channel, haptic I²C and RGB data. A key matrix reduces pin count; an input expander remains an option if the exact board requires it. Check ADC-capable exposed pins and board-specific reserved pins; no pinout is approved yet.

Power design must cover controller/display load, RGB at its permitted brightness, and actuator peaks, including startup. Respect the negotiated USB supply/current limits. Include decoupling, correct LED logic-level interfacing, and a firmware brightness/current cap. The motor/actuator must use its proper driver, not a GPIO output directly. Use only verified 3.3 V-safe analog/interface signals.

## Affordable PCB option

If a PCB is economical, use a simple two-layer carrier/interconnect design with hand-soldered parts and a socketed controller module. This can organize power and connectors without requiring factory assembly or a new bare-MCU design. The larger enclosure can remain hand-wired; the carrier need not match its whole footprint.

Compare delivered cost, not just fabrication price: minimum quantity, board size, shipping, applicable taxes/import charges, connectors and revisions. JLCPCB currently advertises US$2 for five eligible two-layer boards up to 100 × 100 mm; that is not an India delivered quote. [Manufacturer ordering guide](https://jlcpcb.com/help/article/how-do-i-place-an-order)

The same functional design should work with either the wiring harness/perfboard or the optional carrier PCB. No PCB order is authorized or needed at this stage.

## Component evidence

- A passive linear slide potentiometer is the appropriate part family for the requested faders. Adafruit provides a 10 kΩ linear slide part, and Robu lists sliding modules around ₹108 and some slide parts around ₹229. Confirm travel, taper, mounting dimensions and stock for the exact purchase. [Adafruit slide potentiometer](https://www.adafruit.com/product/4219) · [Indian retail listings](https://robu.in/product-category/potentiometer-module/)
- A documented 1.69-inch display module uses a 240 × 280 ST7789V3 SPI interface. Select a complete module with accessible pins and a usable mounting arrangement, rather than an inexpensive bare panel requiring an extra adapter. [Module documentation](https://robu.in/wp-content/uploads/2026/03/SmartElex-1.69-inch-TFT-LCD-module-5.pdf)
- TI's DRV2605L supports LRA and ERM actuators and offers haptic effects, calibration, braking and LRA resonance tracking. A module plus a correctly matched LRA is the preferred tactile-feedback proposal, subject to local cost and availability. [TI documentation](https://www.ti.com/product/DRV2605L)

These sources establish suitable component families, not an approved BOM.

## Cost and completion criteria

The earlier **₹5,000–₹9,000** design allowance needs refinement around the revised single-slider layout and final key count. It is not a summed vendor quote. Printing service, switch/cap quality and haptic-module sourcing can move the total outside that range. It excludes tools, labor and optional PCB revisions. The user's target budget is pending.

A finished build must have:

- All requested controls installed and mapped, with any unsupported app action explicitly identified.
- Reliable input handling, fader calibration and intentional wide-key behavior.
- Real host status on the display/lights where integration is established, plus clear disconnection handling.
- Responsive UI while lights and haptics run.
- Secure wiring and component mounts, a stable enclosure, clean labels and accessible recovery/update controls.
- Verified peak power behavior, no USB resets during permitted lighting/haptic combinations, and stable sustained operation.
- Repeatable startup/reconnect behavior and configuration persistence.
- Final wiring diagram, firmware source, assembly instructions and printable enclosure files.

Native Codex/ChatGPT status integration remains unverified on the target Windows installation. Additional physical controls, display content and haptics need our own firmware/host behavior; original-device compatibility alone does not guarantee these extensions. This brief does not claim a finished device has already been built or validated.

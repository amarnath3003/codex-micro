# DIY Codex Micro — initial research

Research date: 27 September 2026. Scope: product appearance, controls, integration, existing DIY work, and a proposed path toward our own electronics and printed enclosure. This is a research brief, not a validated schematic or manufacturing package.

**Updated project direction:** the requested deliverable is a finished daily-use device with keys, joystick, dial, display, ambient RGB, preferably haptics, and physical faders. Custom PCB fabrication is conditional on cost; the device must also support a finished soldered-wiring construction. The original prototype proposals and budget below are research history, superseded by [DESIGN-BRIEF.md](DESIGN-BRIEF.md).

## Product baseline

Codex Micro is OpenAI's collaboration with Work Louder. The official listing specifies 13 mechanical switches, one rotary encoder, one planar joystick, a touch sensor, RGB lighting, USB-C and Bluetooth, and Mac/Windows compatibility. It lists clicky and silent variants at US$230 and currently shows out of stock. Its manufactured materials include polycarbonate and aluminum, with PBT/PC keycaps. [Official product page](https://openai.com/supply/co-lab/work-louder/)

The appearance to use as inspiration is a small white desk controller with frosted/translucent agent caps, opaque icon caps, a large dial, a dark joystick, and perimeter lighting. This description refers to the white product imagery; it does not establish dimensions. [Official reference photo](https://images.ctfassets.net/kftzwdyauwt9/2adyxMHmaeZ8uJS8QOOsv8/768a77ee980c833d56fd830bfd5d3299/Codex-micro-overview-white.png?fm=webp&q=90&w=828)

## Functional reference

Six Agent Keys follow chats. Their colors indicate idle (white), working (blue), unread completion (green), input required (amber), error (red), or unassigned (off). Default command actions cover Fast mode, approve, decline, continue in another chat, push-to-talk, and send. The microphone key uses the computer's microphone. Current documentation supports customizable stick directions and dial modes, including composer navigation, reasoning adjustment, and scrolling. [Official OpenAI documentation](https://learn.chatgpt.com/docs/features/codex-micro)

The hardware has a layer control and up to six programmable layers, with three Bluetooth host slots plus wired operation. [Manufacturer setup guide](https://worklouder.cc/openai-micro-setup)

## Physical layout and protocol findings

An independent investigation captured this arrangement on a real unit:

```text
[ Dial ] [ Agent 1 ] [ Agent 2 ] [ Joystick ]
         [ Agent 3 ] [ Agent 4 ] [ Agent 5 ] [ Agent 6 ]
[ Action ] [ Action ] [ Action ] [ Action ]
[ Touch ] [       Wide microphone key       ] [ Send ]
```

This is a schematic arrangement, not a scale drawing. The wide cap covers two switches, accounting for 13 physical switches but 12 visible keycaps. Firmware must combine those two inputs if they represent one command.

The investigation reports bidirectional vendor HID Report 6 carrying JSON-RPC, including independent status-light updates. Its measurements concern a particular firmware/unit; they are useful reverse-engineering evidence, not an official compatibility contract. [Investigation and evidence](https://arthurcolle.github.io/codex-micro-open/)

## Existing DIY references

| Reference | Useful material | Important limitation |
|---|---|---|
| [Nishkalkashyap/codex-micro-device](https://github.com/Nishkalkashyap/codex-micro-device) | Working hand-wired ESP32-S3 shortcut pad; PlatformIO firmware; Fusion 360 source and printable body, plate, and keycaps | Uses macOS shortcuts; omits real agent-status feedback and several original controls |
| [fttawa/codex-micro](https://github.com/fttawa/codex-micro/blob/main/README.en.md) | ESP-IDF firmware, EasyEDA hardware, protocol simulator, Windows virtual HID tooling, status RPC handling | Author explicitly states PCB is not assembled/electrically validated; 12-switch design; noncommercial licensing |
| [arthurcolle/codex-micro-open](https://github.com/arthurcolle/codex-micro-open) | Real-device protocol evidence and host-side tooling | Predominantly macOS integration work; does not prove our replacement hardware works in our Windows app |

No third-party project was installed, compiled, flashed, or hardware-tested during this research.

## Proposed design for our build

These are engineering proposals, not claims about the original circuit.

- **Controller:** begin with the user's existing classic ESP32 board, subject to an exposed-pin and USB-to-serial audit. ESP32-S3 remains an option if native USB HID/composite operation becomes a requirement. [ESP32 UART/USB bridge documentation](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-guides/stdio.html) · [ESP32-S3 USB device documentation](https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32s3/api-reference/peripherals/usb_device.html)
- **Controls:** preserve six agent positions, six logical command keys, an EC11-style push encoder, and a small two-axis joystick. Decide whether the wide key uses two switches or one switch and a stabilizer before designing the plate.
- **Lighting:** six independently controlled agent LEDs plus optional perimeter LEDs. Design the supply, level shifting, decoupling, and brightness/current limit around the selected LED datasheet and USB power budget.
- **Wiring:** direct GPIO wiring if the selected board has enough usable pins; otherwise a diode key matrix or I2C expander. Allocate joystick and slider signals to ADC1 if Wi-Fi may be enabled. Account for encoder, display and haptics before assigning keys; check board-specific flash and boot-pin restrictions.
- **Own PCB:** a custom carrier PCB is optional and cost-dependent. Secure soldered wiring with proper mounting remains a valid construction method. A later revision may use a custom carrier after controls and integration are verified.
- **Enclosure:** printed top/switch plate, removable bottom shell, separate light diffuser, encoder knob, and optional printed icon caps. Use screws/inserts and accessible reset/boot controls. Print switch, cap-stem, and encoder fit coupons first.
- **Finish:** white or off-white shell, translucent diffusers, legible icons, rubber feet, and restrained status lighting. An FDM print can reproduce the visual theme, but not the original anodized-metal finish.
- **Wireless:** add BLE and a protected battery/charging system after the wired prototype is reliable. USB-only reduces the first revision's mechanical and power-design scope.

## Integration strategy

There are two milestones:

1. **Existing ESP32 path:** exchange control events and real status with a Windows companion over the board's USB-to-serial bridge. The companion can issue app shortcuts where available; local press animations do not represent actual agent state.
2. **Optional ESP32-S3 path:** native USB HID can provide direct keyboard shortcuts, with a separate verified integration for real chat state. HID alone cannot discover agent status.

Recommendation: investigate wired serial integration on the existing board first. Before spending on PCB fabrication, demonstrate device detection, one command, one authentic status update, and recovery after disconnect/reconnect on the exact Windows desktop application/version we intend to use. Current documentation uses ChatGPT desktop terminology, while older DIY work targets Codex desktop; do not assume their integration behavior is interchangeable.

## Budget and unresolved decisions

Allow approximately **₹3,000–₹6,000** for a basic wired, hand-wired prototype with printed parts. This is our preliminary allowance, not a priced BOM. It excludes printer/tools, labor, custom PCB iterations, battery work, and shipping surprises. The earlier DIY author reported ₹2,500–₹5,500 in July 2026; current Indian retail listings show an EC11 module around ₹93 and example switch packs around ₹350–₹375 per ten. [DIY cost reference](https://github.com/Nishkalkashyap/codex-micro-device) · [Encoder retailer](https://robu.in/product-category/rotary-encoder/) · [Switch retailer](https://stackskb.com/)

Still to establish: exact target app and version; desired resemblance; switch family; printer/material; budget; final dimensions; joystick height; MCU board/pinout; LED power budget; and native protocol compatibility. No verified original dimensioned drawing was found in the sources reviewed, so original measurements should not be inferred from photographs.

## Suggested development order

1. Verify Windows software integration using simulation or a minimal USB board.

**Controller update, 28 September 2026:** The user already owns a classic ESP32. It is the first controller choice for this build, pending its exact board/pin audit. The earlier ESP32-S3 native-USB recommendation remains an option if native HID is required; a classic ESP32 can instead exchange commands and status through its development board's USB-to-UART bridge and a Windows companion application. Keep the three analog controls on ADC1 when Wi-Fi may run. See `DEVICE-LIST.md` for the current controller decision.
2. Breadboard one key, encoder, joystick, and RGB LED.
3. Expand controls and print fit coupons.
4. Design our enclosure around measured components.
5. Assemble the complete hand-wired prototype and check input/lighting behavior.
6. Design and review our PCB, then fabricate and electrically validate it.
7. Add wireless features and refine appearance if desired.

The most consequential early experiment is authentic app-to-device status feedback. Its result determines whether our first finished device is a shortcut controller or a fully integrated agent controller.

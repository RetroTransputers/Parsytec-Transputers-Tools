# G300 test pattern for the GDS-II

*Version française : [LISEZMOI.md](LISEZMOI.md)*

`g300mire` programs the G300 of the Parsytec GDS-II board for 640×480 at 8 bits per pixel, then displays a test pattern. It then measures the VSYNC frequency through the board's Ident register. This measurement tells whether the G300 is running, and with which timing, even with no monitor connected.

It is the first display test before DOOM. It checks the pixel clock, the timing, linear VRAM addressing (640 bytes per line, as DOOM will use), byte order, the palette and double buffering through Top of Screen.

## Sources

All addresses come from the manual *GDS-II Graphic Display Subsystem V1.1 (G300 B02)*, Parsytec 1990. The register write order and the CLUT format come from `newg300.c` (Perihelion's X driver).

| Item | Address (byte) | Manual |
|---|---|---|
| DRAM | `0x80000000`–`0x801FFFFF` | 3.3 |
| VRAM | `0x80200000`–`0x803FFFFF` | 3.3 |
| Ident register (read): bit 8 = VSYNC | `0x00000000` | 3.3 |
| Reset register (write): bit 4 = G300 reset | `0x000000C0` | 3.3 |
| G300 base (register n at base + 4·n) | `0x00400000` | 3.3 |
| CLUT (256 words: R bits 0-7, G 8-15, B 16-23) | `0x00400000` | 3.3 |
| Datapath (HalfSync … TransferDelay) | `0x00400484`–`0x004004B0` | 3.4.5 |
| Mask | `0x00400500` | 3.4.3 |
| Control | `0x00400580` | 3.4.2 |
| Top of Screen | `0x00400600` | 3.4.4 |
| Boot Location (write only, once) | `0x00400680` | 3.4.1 |

The generic driver `newg300.c` uses `0x40000000` for the G300 and `0xC0000000` for the VRAM. These are **not** the GDS-II addresses. The register indexes, however, are the same.

## Building and running under Helios

```
c -o g300mire g300mire.c
remote <GDS-II processor> g300mire
```

`<GDS-II processor>` is the name of the GDS-II processor in the resource map (for example `/Gds`). The program only uses the standard C library and `<asm.h>` for the transputer timer.

**Before running: the node's memory.** The GDS-II's T800 sees DRAM and VRAM as a single 4 MB memory. If Helios manages all 4 MB, the pattern overwrites whatever Helios placed in VRAM. The manual asks for the same precaution under MultiTool (`MTOOL -s #200000`, chapter 7.2).
- The program refuses to run if its stack or heap is in VRAM.
- It cannot see the rest of Helios's memory. So check that the GDS-II node is booted with 2 MB only.

## Profiles

| Profile | Clock | Line | Frame | Use |
|---|---|---|---|---|
| `vesa` (default) | 25 MHz (PLL 5) | 31.25 kHz | 59.5 Hz | VGA or LCD monitor |
| `vga35` | 35 MHz (PLL 7) | 31.25 kHz | 59.5 Hz | Same scan, clock ≥ 32 MHz |
| `eizo30` | 30 MHz (PLL 6) | 35.7 kHz | 68.5 Hz | Manual 9.2.1, multisync |
| `eizo35` | 35 MHz (PLL 7) | 41.2 kHz | 80 Hz | Manual 9.2.3, multisync |
| `ext32` | 32 MHz external | 36.4 kHz | 70 Hz | Manual 9.2.2, jumpers J5/J10 changed |

`g300mire -l` prints the details of every profile (porches, registers, manual constraints) without writing anything.

The manual (3.4.1) warns that below 32 MHz the first 4 VRAM pixels may not be displayed. If the left border is missing in `vesa`, try `vga35`. This profile has the same line frequency, but the picture is narrower: widen it with the monitor's horizontal adjustment.

## Options

| Option | Effect |
|---|---|
| `-l` | List the profiles and their registers, without touching the hardware |
| `-a` | G300 revision A: bits 16-23 of the Control register and PLL bit at zero |
| `-g` | Add composite sync on green in addition to HSYNC/VSYNC |
| `-r` | Reset the G300 first, through bit 4 of the Reset register |
| `-R` | Row addressing (2048-byte stride) instead of linear |
| `-d n` | Double buffering: switch n times between two pages, one per second |
| `-c n` | Invert the palette n times during VBLANK |
| `-f` | Force running even if the stack or heap is in VRAM |

**Boot Location can only be written once after a reset** (manual 3.4.1). To change profile without restarting the board, use `-r`. The Reset register is write only. The program writes `0x10`, then `0x00`, which leaves the link reset bits 0-3 at 0.

## What to look at on the screen

![simulated pattern](mire_vesa.png)

| Area | What it checks |
|---|---|
| 1-pixel white border on all 4 sides | Complete picture; missing left border = first 4 pixels lost |
| Corners red (top left), green (top right), blue (bottom left), yellow (bottom right) | Picture orientation |
| Bars white, yellow, cyan, green, magenta, red, blue, black | CLUT and R, G, B wiring |
| Grey, red, green, blue ramps | DAC linearity, 60 levels |
| Red, green, blue, white strip under the ramps (left) | Byte order: pixel 4n is in byte 0. Reversed, you would see white, blue, green, red |
| Circle and grid | Aspect ratio: the circle must be round |
| 1- and 2-pixel patterns, checkerboard, lines | Sharpness and phase adjustment on an LCD |
| Text at the bottom | Profile and register values actually written |

On the console, the program prints the measured VSYNC frequency. It should be close to the computed value, for example 59.52 Hz in `vesa`.
- **If it is correct** but the screen stays black, the G300 works. Look at the cable, the sync or the monitor.
- **If it is 0**, the VTG is not running, or bit 8 of Ident does not behave as the manual describes.

Troubleshooting list from the manual (chapter 6):
- **Black screen**: the monitor does not sync, Mask is 0, TransferDelay is larger than BackPorch, or the front porch is negative.
- **Blurred left edge**: horizontal back porch too short.
- **Unstable top of picture**: VSYNC, VBLANK or HSYNC too short.

## Connections

- **Polarity.** On a G300B, HSYNC and VSYNC are active low (manual 3.4.2). This is the polarity of the 640×480 VGA mode. On a G300A, they are active high, which most monitors accept.
- **Passive backplane.** With a passive rear backplane of the MultiCluster, the HSYNC and VSYNC labels of the BNC connectors are swapped (manual 9.4.1).
- **Composite sync.** By default, the pattern puts no sync on the RGB signals. If the monitor only locks on green, use `-g`.

## Double buffering for DOOM

With `-d 4`, the pattern draws a second page right after the first one: VRAM line 150, i.e. byte 307200. The bars of this page are inverted and a red square is in the centre. The program then switches between the two pages.

Top of Screen is `VRAM line << 2`: this is equation 3.9 of the manual. A VRAM line is 2048 bytes in 8 bpp. The manual also gives, on page 32, an example in a different unit. This test settles it:
- if page 2 is displayed whole and aligned, the unit is the right one for DOOM;
- if the picture jumps elsewhere, write down what you see.

## Test on a PC

```
make check
```

This command:
- builds the simulated version (`-DG300_SIM`);
- checks that the hardware version compiles as C89 with unsigned `char`, transputer branch included;
- checks the manual's constraints for every profile;
- compares the register write sequence in `vesa` with `vesa_regs.expected`;
- runs every option.

The simulator rejects:
- writing a register before Boot Location;
- writing the datapath registers while the VTG is running.

It writes `build/mire.ppm` (the picture as the G300 would read it from VRAM) and `build/g300_regs.log`.

## Licence

MIT (file [LICENSE](LICENSE)). This program contains no DOOM code.

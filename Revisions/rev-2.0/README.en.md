# PiStorm X SMD2000 · BETA Rev. 2.0

[Polski](README.md) · **English**

**Prototype for testing** · Amiga 2000

X500 BETA electronics, SRAM and XC95144XL on one A2000 CPU-slot card. The GPIO connector and four Pi 4B mounts retain their R06 positions.

## Files for this revision

- [KiCad project](Source/KiCad/PISTORM_X_SMD2000_BETA.kicad_pro)
- [Gerbers and drill files](Source/JLCPCB/PCB/PISTORM_X_SMD2000_BETA_REV2_0_GERBER.zip)
- [Original release ZIP](https://github.com/zenek1963/PiStorm-X-SMD2000-BETA/releases/download/rev-2.0/PISTORM_X_SMD2000_BETA_REV2_0_MASTER.zip)
- [Interactive bill of materials (HTML)](Source/iBOM/PISTORM_X_SMD2000_BETA_REV2_0_iBOM.html)

## Before testing

For the base BETA assembly, bridge JP6 (BG) and JP8 (BR). Use the release jumper table for the other positions. Confirm the bevel with the 0.84 mm contact setback. The board has 4 MiB of physical SRAM and the archived logic exposes 2 MiB. New firmware still needs to be built and tested.

Open the KiCad project in `Source`, keeping its folder structure and local libraries together. For board fabrication, select this revision’s Gerber/Excellon file.

In your test report, include the Amiga model, board revision, configuration and observed result. Include the Raspberry Pi model and software version as well.

## Source material

[Original revision documentation (Polish)](Source/00_CZYTAJ_NAJPIERW_PL.txt) · [Browse all original files](Source) · [Release and assets](https://github.com/zenek1963/PiStorm-X-SMD2000-BETA/releases/tag/rev-2.0)

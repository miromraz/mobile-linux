# Linux on the Gemini PDA, Galaxy A52 4G and Pixel 4a

This index tracks the source trees behind three mobile Linux ports. Start here to find the tested revision, build instructions and outstanding work for each device.

## U-Boot · 19 December 2026

**Experimental source only.** All three candidates cross-compile. None of these revisions has booted on a device. They depend on device-specific storage layouts and boot stages. Do not flash the raw outputs or use them as recovery images.

| Device | Candidate on U-Boot next | What still needs a hardware test |
| --- | --- | --- |
| Planet Computers Gemini PDA · MT6797 | [dc2865fe](https://github.com/miromraz/u-boot/tree/dc2865fe38277fd71450769bc0115bb66cba12f4) | Both stages together, LK memory reservations, eMMC, USB, keyboard and rollback. Never mix stage versions with different RTC encodings. |
| Samsung Galaxy A52 4G · SM-A525F · a52q | [3f7d88c0](https://github.com/miromraz/u-boot/tree/3f7d88c0085df7bd1a81b0f8d4a8047f06d08798) | ABL handoff, UFS, pinctrl, watchdog takeover and EFI from the dedicated Linux partition. The recovery entry assumes a custom layout. |
| Google Pixel 4a · sunfish | [95ee5b06](https://github.com/miromraz/u-boot/tree/95ee5b067c96d5209bc511b8694eb3a0e55df73e) | RAM boot with and without a USB host, ACM to UMS and fastboot transitions, watchdog and Linux EFI boot. The Android menu requires a separately installed slot helper. |

All three builds use [U-Boot next at b322dc67](https://github.com/u-boot/u-boot/commit/b322dc679d72bbfb5c7fb2690ef198c880054a66). Earlier ports also compiled on [main at 901903cd](https://github.com/u-boot/u-boot/commit/901903cd41243df6d3c0a724cfe50d504e87ec3b). The trees differ, especially in MediaTek I²C and fastboot. See [build instructions and results](verification/README.md).

The [U-Boot repository](https://github.com/miromraz/u-boot) keeps historical branches for older builds. Use the linked commits above to reproduce the current review candidates. Only connect trusted USB hosts. These development profiles expose bootloader commands and raw storage access.

## Kernel and userspace

The [kernel repository](https://github.com/miromraz/linux) contains multiple generations of work. Its default branch does not represent every device. The running kernel releases recorded on 19 December are listed here so that older public material is easy to distinguish.

| Device | Running kernel | Public material |
| --- | --- | --- |
| Gemini PDA | `7.1.3-mt6797-next75` | [Earlier integration](https://github.com/miromraz/linux/tree/integ/next42-candidate) |
| Galaxy A52 4G | `7.3.0-rc5-sm7125-n10` | [Kernel base](https://github.com/miromraz/linux/tree/obs/a52q-integ) and [bring-up notes](https://github.com/miromraz/a52q-linux) |
| Pixel 4a | `7.2.8-sm7150-sunfish-integ5c` | [Earlier integration](https://github.com/miromraz/linux/tree/integration/sunfish-voice-modem-v7.2.8), [Mobian port](https://github.com/miromraz/mobian-pixel4a-port) and [Hey Tux](https://github.com/miromraz/heytux) |

Matching kernel sources, distribution recipes and userspace changes for the current devices are still being reconciled with these earlier repositories. This index distributes no firmware, backups, calibration data or device images.

## Upstream review

* [Block mapping documentation fix](https://github.com/miromraz/u-boot/commit/554e799ad8c) reproduces independently in sandbox. It needs author review and sign-off before submission.
* Review USB ACM controller cleanup separately from the optional connection timeout. Keep menu policy and partition layouts in the device branches.
* Keep the temporary Qualcomm device trees separate until the corresponding Linux descriptions reach U-Boot through its devicetree sync. The A52 uses the upstream SC7180 drivers. The Pixel uses the existing Google Pixel image-offset fragment.
* Split Gemini into driver and board changes before submitting. Review shared MMC, display and USB changes for effects on other boards. The paired boot policy is device-specific.

The development branches combine earlier contributor work with AI-assisted integration. Their commits are review snapshots. No patch series has been sent to maintainers from this review.

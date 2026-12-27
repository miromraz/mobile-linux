# Linux on the Gemini PDA, Galaxy A52 4G and Pixel 4a

The Galaxy A52 and Pixel 4a run BengalOS. The Gemini PDA runs Debian. Each starts Linux through U-Boot after the original bootloader.

On 21 December all three devices booted Linux 7.4 as their [default kernel](#kernel-and-userspace). The Pixel 4a kept 7.2.8 as its fallback. On the installed 7.4 kernel, both cameras saved full-resolution JPEG and DNG photos and recorded 1080p video. USB and Wi-Fi returned after suspend.

## Device guides

Start with the exact model. Each guide lists hardware results, open problems and recovery limits. These are development systems. None has a complete, verified public installer yet.

| Device | Tested system | Support | Important limitations |
| --- | --- | --- | --- |
| [Samsung Galaxy A52 4G](https://github.com/miromraz/samsung-galaxy-a52-linux) · SM-A525F, a52q | BengalOS with Phosh | [All features](https://github.com/miromraz/samsung-galaxy-a52-linux/blob/master/FEATURES.md) · [Stock comparison](https://github.com/miromraz/samsung-galaxy-a52-linux/blob/master/STOCK.md) | BengalOS 0.26.1225.2 verifies the base system and falls back to September on the next boot after an unconfirmed start. The boot image is unsigned. SIM tests, compute DSP stalls and USB host issues remain. [Camera coverage](https://github.com/miromraz/samsung-galaxy-a52-linux#stock-camera-checklist) is 7.5/20 (37.5%). |
| [Google Pixel 4a LTE](https://github.com/miromraz/google-pixel-4a-linux) · sunfish | BengalOS with Phosh | [All features](https://github.com/miromraz/google-pixel-4a-linux/blob/main/FEATURES.md) · [Stock comparison](https://github.com/miromraz/google-pixel-4a-linux/blob/main/STOCK.md) | [Camera coverage](https://github.com/miromraz/google-pixel-4a-linux#stock-camera-checklist) is 11/30 (36.7%). Rear preview can time out on restart. Camera build v8q fixed rear focus on a stationary, torch-lit board. Moving subjects remain untested. The full kernel series is still unpublished. |
| [Planet Computers Gemini PDA](https://github.com/miromraz/gemini-pda-linux) · MT6797 | Debian | [All features](https://github.com/miromraz/gemini-pda-linux/blob/main/FEATURES.md) · [Stock comparison](https://github.com/miromraz/gemini-pda-linux/blob/main/STOCK.md) | No cellular service. The internal camera streams but has only been tried in the dark |

The [packaging inventory](https://github.com/miromraz/bengalos-device-packaging) maps historical OBS outputs to source revisions. The [OBS inspection tool](https://github.com/miromraz/mobile-linux-tools) checks for newer source changes. The three kernel packages reviewed predate the recorded device builds.

## U-Boot · 20 December 2026

**Experimental source only.** The three public revisions below have been cross-compiled. The A52 and Pixel hardware tests used later development builds based on U-Boot next at `b93210ed5f54`. The Pixel also needed a USB clock fix. The builds assume device-specific storage layouts and boot stages. Do not flash the raw outputs or use them as recovery images.

| Device | Candidate on U-Boot next | What still needs a hardware test |
| --- | --- | --- |
| Planet Computers Gemini PDA · MT6797 | [cd8971e8](https://github.com/miromraz/u-boot/tree/cd8971e835607c1971eebb20c5a50bf02fb37e4a) | Both stages together, LK memory reservations, eMMC, USB, keyboard and rollback. Never mix stage versions with different RTC encodings. |
| Samsung Galaxy A52 4G · SM-A525F · a52q | [3f7d88c0](https://github.com/miromraz/u-boot/tree/3f7d88c0085df7bd1a81b0f8d4a8047f06d08798) | ABL handoff, UFS, pinctrl, watchdog takeover and EFI from the dedicated Linux partition. The recovery entry assumes a custom layout. |
| Google Pixel 4a · sunfish | [6998f479](https://github.com/miromraz/u-boot/tree/6998f4795a352eead79f8a4fb26a91be6e37363b) | RAM boot with and without a USB host, ACM to UMS and fastboot transitions, watchdog and Linux EFI boot. The Android menu requires a separately installed slot helper. |

All three builds use [U-Boot next at b322dc67](https://github.com/u-boot/u-boot/commit/b322dc679d72bbfb5c7fb2690ef198c880054a66). Earlier ports also compiled on [main at 901903cd](https://github.com/u-boot/u-boot/commit/901903cd41243df6d3c0a724cfe50d504e87ec3b). The trees differ, especially in MediaTek I²C and fastboot. See [build instructions and results](verification/README.md).

The [U-Boot repository](https://github.com/miromraz/u-boot) keeps historical branches for older builds. Use the linked commits above to reproduce the current review candidates. Only connect trusted USB hosts. These development profiles expose bootloader commands and raw storage access.

## Kernel and userspace

The [kernel repository](https://github.com/miromraz/linux) contains multiple generations of work. These are the defaults verified on 21 December.

| Device | Running kernel | Public material |
| --- | --- | --- |
| Gemini PDA | `7.4.0-mt6797-g15` | [7.1.3 next75 fallback source](https://github.com/miromraz/linux/tree/d8129aa8de8c43bf5c98d99f645a5bbb6df934ed) |
| Galaxy A52 4G | `7.4.0-sm7125-a52q-review27` · review26 manual kernel fallback | [BengalOS profile](https://github.com/miromraz/bengalos-device-packaging/tree/main/a52q) · [Older n10 source](https://github.com/miromraz/linux/tree/3fd252ea85cc9fdb126367d64ae740c40f4e0c78) and [bring-up notes](https://github.com/miromraz/samsung-galaxy-a52-linux) |
| Pixel 4a | `7.4.0-sm7150-sunfish-review6` (fallback `7.2.8-sm7150-sunfish-integ5h`) | [Audio changes on the earlier public base](https://github.com/miromraz/linux/tree/9c553ca1bce34972a19b331c616c7393a3c0204b), [Mobian port](https://github.com/miromraz/mobian-pixel4a-port) and [Hey Tux](https://github.com/miromraz/heytux) |

The Gemini and A52 branches preserve the fallback kernels. The A52 tree matches the recorded n10 build tree. Neither link reproduces the installed systems. The source of the Gemini’s g15 is not published yet. These development histories include automated commits and require authorship and sign-off review before upstream submission.

The Pixel audio branch contains six patches from the earlier integ5c build applied to the [earlier public base](https://github.com/miromraz/linux/commit/56319b1e6c12cecd49de033852b0e0f15fccb1f3). Independent patch application produced identical file hashes. This combination has not been built or booted. The rest of the Pixel kernel series, including experimental camera work, and the current distribution recipes and userspace changes remain under review.

This index distributes no firmware, backups, calibration data or device images.

## Upstream review

* [Block mapping documentation fix](https://github.com/miromraz/u-boot/commit/554e799ad8c) reproduces independently in sandbox. It needs author review and sign-off before submission.
* The [USB ACM series](https://github.com/miromraz/u-boot/tree/topic/usb-acm-console) separates controller cleanup from the optional connection timeout. The [host reproducer](verification/test-acm.py) covers cancellation and retry. Keep menu policy and partition layouts in the device branches.
* Keep the temporary Qualcomm device trees separate until the corresponding Linux descriptions reach U-Boot through its devicetree sync. The A52 uses the upstream SC7180 drivers. The Pixel uses the existing Google Pixel image-offset fragment.
* Review the [three shared fixes and two MT6797 drivers](verification/shared-fixes.md) independently. The MMC driver needs binding review. Keep Gemini USB and board changes separate. The paired boot policy is device-specific.

The development branches combine earlier contributor work with AI-assisted integration. Their commits are review snapshots. No patch series has been sent to maintainers from this review.

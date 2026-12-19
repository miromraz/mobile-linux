# Building the U-Boot candidates

Use the exact commit for your device from the [index](../README.md). Run each example from the root of its own checkout with a fresh output directory. The cross-builds used Debian GCC 14.2.0 and GNU binutils 2.44. Install the [U-Boot build dependencies](https://docs.u-boot.org/en/latest/build/gcc.html), including a matching AArch64 cross compiler, device-tree-compiler, xxd, SWIG and Python development headers.

## Qualcomm

Choose one configuration command, then build. The Pixel fragment order matters.

```sh
export CROSS_COMPILE=aarch64-linux-gnu-
# Galaxy A52 4G
make O=out-a52 qcom_defconfig qcom-phone.config a52q.config
make O=out-a52 -j4
# Pixel 4a, from the sunfish checkout
make O=out-pixel qcom_defconfig qcom-phone.config google-pixel.config sunfish-handset.config
make O=out-pixel -j4
```

On both builds the DTB model matched the device. The arm64 header in `u-boot-nodtb.bin` contained the ARM64 magic and a text offset of 0x80000. The generated configurations enabled blkmap, EFI boot manager, UMS and Qualcomm watchdog autostart. The Pixel menu environment was compared byte for byte before and after wrapping long source lines. These checks do not establish ABL compatibility or watchdog takeover.

## Gemini PDA

```sh
export CROSS_COMPILE=aarch64-linux-gnu-
make O=out-shared1 gemini-pda_defconfig
make O=out-shared1 -j4
make O=out-shared1 DEVICE_TREE=mt6797-gemini-pda dtbs
make O=out-shared2 gemini-pda_defconfig
scripts/config --file out-shared2/.config --disable GEMINI_CHAINLOAD
make O=out-shared2 olddefconfig
make O=out-shared2 -j4
make O=out-shared2 DEVICE_TREE=mt6797-gemini-pda dtbs
```

Both raw stages built. Each configuration matched its counterpart from [dc2865fe](https://github.com/miromraz/u-boot/tree/dc2865fe38277fd71450769bc0115bb66cba12f4). Both control DTBs matched the earlier stage-one DTB. See [shared fixes and sandbox results](shared-fixes.md). Host checks passed for bootcount, one-shot selection, usable RAM top and reserved memory. A stubbed fastboot test exercised both flash and erase hooks on 15 partition inputs each. This does not test the USB transport or an actual write.

## Review evidence

[SHA256SUMS](SHA256SUMS) identifies the original build outputs. Timestamps and local version strings can change binary hashes on rebuild. The configurations and DTBs provide additional comparison points.

Full branch diffs against next passed `git diff --check`. With sign-off checking disabled, checkpatch reported no errors. Gemini had 40 warnings and 11 checks, A52 had 1 warning and 1 check, and Pixel had 4 warnings and 2 checks. Remaining items include driver style, maintainership and imported device-tree formatting.

## Reproducing the blkmap documentation bug

In U-Boot sandbox at main 901903cd, run the following at the prompt.

```text
setexpr squashblk 3400 / 0x200
printenv squashblk
blkmap create ram
blkmap map ram 0 100 mem 0x1000000
blkmap create sq
blkmap map sq 0 1 linear blkmap 0 ${squashblk}
blkmap map sq 1 1 linear blkmap 0 0x${squashblk}
```

The variable held `1a`. The first mapping reported backing block 0x1 and the second reported the intended 0x1a. The existing `ut dm cmd_blkmap` sandbox test passed. The [documentation patch](https://github.com/miromraz/u-boot/tree/topic/blkmap-doc) uses the explicit prefix and leaves decimal parsing unchanged. Its checkpatch run with sign-off checking disabled had zero errors, warnings or checks.

## Pixel USB console review

The [revised Pixel candidate](https://github.com/miromraz/u-boot/tree/6998f4795a352eead79f8a4fb26a91be6e37363b) uses the same build command as above. The checksums for this revision use the directory name `out-acm`. The earlier `out-pixel` results and branch-wide style counts refer to [95ee5b06](https://github.com/miromraz/u-boot/tree/95ee5b067c96d5209bc511b8694eb3a0e55df73e). The revised configuration and DTB matched byte for byte. The image header still advertises 0x80000 and the menu sets a three-second USB connection timeout.

On [upstream next](https://github.com/u-boot/u-boot/commit/b322dc679d72bbfb5c7fb2690ef198c880054a66), cancelling before a host connects leaves the console private pointer set. A subsequent start can report success without a connection. [Patch 1](https://github.com/miromraz/u-boot/commit/bd23a831372410c3e968510772f2b115b9779cd8) releases the controller and clears the stale state. [Patch 2](https://github.com/miromraz/u-boot/commit/5a5f6b878de11bb97a7d87978e79642e273f7aa1) adds an optional timeout. Both revisions cross-compiled with the generic Qualcomm phone configuration and passed checkpatch with sign-off checking disabled.

Run the following against each checkout on a host with Python 3 and a C compiler supporting AddressSanitizer and UndefinedBehaviorSanitizer.

```sh
python3 verification/test-acm.py /path/to/u-boot/drivers/usb/gadget/f_acm.c
```

The test extracts the stdio start and stop routines and simulates registration, polling and controller ownership. The upstream control failed the assertion immediately after cancellation. Both patched revisions and the integrated handset candidate passed. Coverage includes error returns, repeated starts and stops, legacy and driver-model handles, and, where supported, timeout and retry. The test does not exercise the real USB stack. Actual host disconnects, UMS and fastboot handover still require a physical device.

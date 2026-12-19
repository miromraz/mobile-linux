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
make O=out-gemini-next gemini-pda_defconfig
make O=out-gemini-next -j4
make O=out-gemini-next DEVICE_TREE=mt6797-gemini-pda dtbs
make O=out-gemini2-next gemini-pda_defconfig
scripts/config --file out-gemini2-next/.config --disable GEMINI_CHAINLOAD
make O=out-gemini2-next olddefconfig
make O=out-gemini2-next -j4
```

Both raw stages built. The explicitly generated control DTB matched the prior downstream candidate. Host checks passed for bootcount, one-shot selection, usable RAM top and reserved memory. A stubbed fastboot test exercised both flash and erase hooks on 15 partition inputs each. This does not test the USB transport or an actual write.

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

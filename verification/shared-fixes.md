# Gemini PDA and shared U-Boot changes · 19 December 2026

The [combined build](https://github.com/miromraz/u-boot/tree/cd8971e835607c1971eebb20c5a50bf02fb37e4a) replaces two earlier Gemini workarounds. Use the separate patches below for review. Each passed checkpatch with sign-off checking disabled, with zero errors, warnings or checks. The full board diff still has [review findings](README.md#review-evidence), including missing license identifiers on both reservations test trees. Confirm licensing and authorship before submission.

## Reproduced on main

| Patch | Failure with the regression test and original code | Remaining review |
| --- | --- | --- |
| [Simple framebuffer stride](https://github.com/miromraz/u-boot/commit/0949d89f13506d4b7b8caf98055b43f917f77c92) | A 1360-pixel view used 2720 bytes per row despite a 2732-byte pitch. The test checks both stride and memory extent. | Sandbox exercises the video device. Check the SPL handoff path on a board with padded rows. |
| [MMC completion status](https://github.com/miromraz/u-boot/commit/eb4c987b57f057a4e9dac7665473d6fd68d19d7d) | A one-block write succeeded despite an injected card error. A partial fix checking CMD13 alone still reported a successful two-block write when CMD12 carried the error. | Check native controller timing, extra status traffic, real write protection and SPI regressions. |
| [Device-tree cell index](https://github.com/miromraz/u-boot/commit/d6fa5d77ec914dcc3c0043eec8891da5855597b4) | Asking for cell 1 returned cell 0 (0x12345678 instead of 0x9abcdef0). | Low priority. No affected production caller using a nonzero index was identified. |

The MMC tests inject one-shot card errors and check subsequent successful operations. They cover write and erase completion with and without DAT0 polling. These are simulated responses. No physical card was written.

## Repeat the sandbox run

Use a fresh clone of [miromraz/u-boot](https://github.com/miromraz/u-boot) with the topic branches fetched, native build dependencies and SDL2 development headers. Run from the checkout root. The fixture file below belongs in a new output directory.

```sh
set -e
unset CROSS_COMPILE ARCH
git switch -c review-shared 901903cd41243df6d3c0a724cfe50d504e87ec3b
git cherry-pick 0949d89f1350 d6fa5d77ec91 eb4c987b57f0
mkdir out-stride
make O=out-stride sandbox_defconfig
scripts/config --file out-stride/.config --disable LTO
make O=out-stride olddefconfig
make O=out-stride -j2 NO_LTO=1
ln -s "$PWD/tools/logos" out-stride/tools/logos
cd out-stride
truncate -s 8M mmc1.img
export SDL_VIDEODRIVER=dummy
./u-boot -T -c 'ut dm video*'
./u-boot -T -c 'ut dm mmc*'
./u-boot -T -c 'ut image_fdt'
```

All 34 tests passed on the combined main-based tree, including 28 video, 3 MMC and 3 image FDT tests. The [two Gemini builds](README.md#gemini-pda) use next and were checked separately.

## MT6797 patches on next

Both drivers match the files compiled in the combined Gemini build. Neither standalone branch includes the board port.

* [I²C](https://github.com/miromraz/u-boot/commit/239b0b56fcf0aa0fd0d407757f0def3eb8a6fcf7) matches the primary compatible already present in the imported MT6797 device tree and binding. Check actual transfers to the keyboard expander on I²C5.
* [MSDC](https://github.com/miromraz/u-boot/commit/b7489ab84883e4c5760d0423a52fa543da72dcad) adds controller data for the Gemini eMMC. The [Gemini Linux binding change](https://github.com/miromraz/linux/commit/c2ad1176b2e968e26367ef313acf5797e6ae2f5b) is absent from the [binding imported by this U-Boot revision](https://github.com/miromraz/u-boot/blob/b322dc679d72bbfb5c7fb2690ef198c880054a66/dts/upstream/Bindings/mmc/mtk-sd.yaml). Confirm Linux acceptance and coordinate the binding sync before submission. Verify clocking and read stability before testing writes on expendable media.

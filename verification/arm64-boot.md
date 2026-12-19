# What booted in QEMU on 19 December 2026

All three development kernels ran a test program from an ext4 root disk on QEMU's ARM64 virt machine. The phones still run [their previous kernels](../README.md). Keep those builds for recovery. The test images use device patches on top of [Linux 7.4-rc7](https://github.com/torvalds/linux/commit/a7074f67f842e58e67310f62c9c6cf7f575798ec). The full patch sets and images for this experiment are not published.

| Device | Kernel that reached PID 1 | Boot selection in the virtual machine |
| --- | --- | --- |
| Samsung Galaxy A52 4G | `7.4.0-rc7-sm7125-a52q-review1` | An EFI probe recorded review1, then the n10 entry |
| Google Pixel 4a | `7.4.0-rc7-sm7150-sunfish-review1` | An EFI probe recorded review1, then the integ5h entry |
| Gemini PDA | `7.4.0-rc7-mt6797-review1` | extlinux selected review1 on the first attempt and next75 on a simulated retry |

## What the boot tests covered

The A52 and Pixel keep an EFI System Partition inside a second partition table. The QEMU build used the same U-Boot commands to map the outer `linux` partition on a virtual SCSI disk. The tests used each phone's copy of systemd-boot and a disposable EFI variable file. A small EFI program printed its path and boot arguments. In both cases the one-shot request disappeared before the next start. On the Pixel, both entries passed the same 815 bytes of options. Those options select the intended BengalOS system.

The original phone images gave no usable Linux console in QEMU. In the next test we replaced only the device tree in each EFI image. We compared the kernel, initial ramdisk and embedded command line byte for byte with the originals. A separate boot entry supplied a serial console and selected the virtual root disk. Both one-shot requests cleared. On each run systemd started from the phone's initial ramdisk, mounted the disk and handed control to its test program. The disk contained no BengalOS installation.

For Gemini, U-Boot read the compressed kernels from an ext4 filesystem. The test supplied the label chosen by the boot policy for counts 1 and 2. Both the development kernel and next75 mounted the same disk as root and ran the test program without an initial ramdisk. This bypasses the physical RTC, watchdog and the handoff between the two installed bootloader stages.

The [standalone test](https://github.com/miromraz/mobile-linux-tools/tree/main/arm64-boot) boots a raw kernel directly. It covers the disk handoff and skips the firmware and menu tests described above.

None of these runs proves that an unattended phone will restart after an early hang. The virtual machine also cannot check the phone's USB recovery link, display, charging or radios.

## Two bugs found during testing

### U-Boot command strings

In a checkout of [U-Boot main](https://github.com/u-boot/u-boot/commit/901903cd41243df6d3c0a724cfe50d504e87ec3b), use a scratch file to replace an existing command.

```sh
(
    set -eu
    dir=$(mktemp -d)
    trap 'rm -f "$dir/config" "$dir/config.swp"; rmdir "$dir"' EXIT
    echo 'CONFIG_PREBOOT="usb start"' > "$dir/config"
    scripts/config --file "$dir/config" --set-str PREBOOT 'scsi scan && blkmap create root'
    cat "$dir/config"
)
```

The expected result is `CONFIG_PREBOOT="scsi scan && blkmap create root"`. Each ampersand instead expands to the old assignment. This broke the build when the phone partition mapping commands replaced the QEMU default. Adapting [Daniel Syauqi's fix for Linux kbuild](https://git.kernel.org/pub/scm/linux/kernel/git/kbuild/linux.git/commit/?id=432521d5a634ba80fff1ce890650fda2de697b77) preserved the complete command through configuration and linking.

### Linux power domains

The [governor](https://github.com/torvalds/linux/blob/a7074f67f842e58e67310f62c9c6cf7f575798ec/drivers/pmdomain/governor.c#L304) saves an idle state index in a [boolean field](https://github.com/torvalds/linux/blob/a7074f67f842e58e67310f62c9c6cf7f575798ec/include/linux/pm_domain.h#L183). In a test kernel we gave an empty domain one to eight states, cleared the current index after the first decision and called the governor again. Indices 2 through 7 all came back as 1. Changing the field to unsigned int preserved all eight indices. The test measures the cache behavior. Battery life and time spent in each idle state remain unmeasured.

AI tools helped prepare the builds, run the tests and write these notes.

# TWRP 12.1 for the Galaxy S9+ (G965F / G965N, star2lte) - Exynos 9810

TWRP 3.7.1_12 with zip64 support (flashes ROM zips larger than 4 GB).
One device tree for both variants: the image is built once and repacked with
the matching kernel and DTB for each model.

## Storage

MicroSD and USB-OTG can be formatted as FAT32, exFAT or NTFS (Wipe > Advanced Wipe > select the storage > Repair or Change File System > Change File System). NTFS drives can also be mounted. The NTFS button is added to the Change File System page by tools/patch_ntfs.py (only for removable storage), and NTFS formatting is a quick format.

## TWRP folder

Advanced > Change TWRP folder renames the TWRP folder on the internal storage.
Stock TWRP only lists it after decrypting /data, so it never showed on ROMs
that don't encrypt /data; `tools/patch_folder.py` also lists it when /data is
not encrypted.

## MTP

Files larger than 4 GiB can be copied to the phone over MTP. TWRP's FunctionFS
MTP handle wrote the last chunk of such files at full chunk size, so big ROM zips
copied over MTP ended up to 3 MiB larger and corrupted; `tools/patch_mtp.py`
fixes it during the build.

## Kernel

`prebuilt/F` (G965F) and `prebuilt/N` (G965N): DS-ACK V1.11 kernel, permissive (sec_debug, /proc/last_kmsg)
(recovery only; the ROM keeps its own kernel).

## Build

Run the "Build TWRP star2lte" workflow in GitHub Actions. It syncs the TWRP 12.1
minimal manifest, builds `recoveryimage`, repacks it into the Samsung 9810
format with `twrp_repack.py` (DTBH in the dt slot + SEANDROIDENFORCE) and
publishes to the `builds` branch:

- `twrp-3.7.1_12-0-DR-star2lte.zip` - flash from any TWRP/OrangeFox; picks the F or N image
  from the bootloader name and checks it before and after flashing.
- `twrp-3.7.1_12-0-DR-star2lte.img` / `.img.tar` - image / Odin (AP) for the G965F.
- `twrp-3.7.1_12-0-DR-star2ltekor.img` / `.img.tar` - image / Odin (AP) for the G965N.

Local build:

```sh
repo init --depth=1 -u https://github.com/minimal-manifest-twrp/platform_manifest_twrp_aosp.git -b twrp-12.1
repo sync
git clone <this repo> device/samsung/star2lte
. build/envsetup.sh
lunch twrp_star2lte-eng
mka recoveryimage
python3 device/samsung/star2lte/twrp_repack.py out/target/product/star2lte/recovery.img \
    device/samsung/star2lte/prebuilt/F/Image device/samsung/star2lte/prebuilt/F/dtb.img recovery-F.img
```

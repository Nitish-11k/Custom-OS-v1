#!/bin/bash
set -e

ISO_DIR="/home/nickx/Custom_OS_V1/iso"
OUTPUT_ISO="/home/nickx/Custom_OS_V1/dsecure-os.iso"

echo "=== Building ISO (clean ISO9660 + GRUB El Torito) ==="

# Step 1: Create a GRUB BIOS CD boot image (core.img for CD)
echo "Creating GRUB boot image..."
grub-mkimage \
    -O i386-pc \
    -o grub_core.img \
    -p /boot/grub \
    biosdisk iso9660 part_msdos fat configfile normal search search_fs_file \
    search_fs_uuid search_label gfxterm gfxmenu png all_video boot linux \
    echo test true loopback gzio font

# Step 2: Concatenate cdboot.img + core.img → eltorito.img
cat /usr/lib/grub/i386-pc/cdboot.img grub_core.img > grub_eltorito.img

# Step 3: Copy GRUB modules into the ISO tree
mkdir -p "$ISO_DIR/boot/grub/i386-pc"
cp /usr/lib/grub/i386-pc/*.mod "$ISO_DIR/boot/grub/i386-pc/"
cp /usr/lib/grub/i386-pc/*.lst "$ISO_DIR/boot/grub/i386-pc/" 2>/dev/null || true

# Step 4: Build the ISO with mkisofs (clean ISO9660, no GPT)
echo "Running mkisofs..."
mkisofs \
    -R -J \
    -V "DSECURE" \
    -b boot/grub/eltorito.img \
    -no-emul-boot \
    -boot-load-size 4 \
    -boot-info-table \
    -o "$OUTPUT_ISO" \
    -graft-points \
    boot/grub/eltorito.img=grub_eltorito.img \
    "$ISO_DIR"

# Cleanup
rm -f grub_core.img grub_eltorito.img

echo "ISO created at $OUTPUT_ISO"
echo "Size: $(du -h "$OUTPUT_ISO" | cut -f1)"

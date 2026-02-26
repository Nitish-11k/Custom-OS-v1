#!/bin/bash
# Script to run the custom ISO in QEMU for testing

ISO_FILE="/home/nickx/Custom_OS_V1/dsecure-os.iso"

if [ ! -f "$ISO_FILE" ]; then
    echo "ISO file not found at $ISO_FILE"
    exit 1
fi

echo "Starting QEMU..."
qemu-system-x86_64 -cdrom "$ISO_FILE" -m 4096M -boot d -enable-kvm -cpu host -serial file:qemu_serial.log -vga std

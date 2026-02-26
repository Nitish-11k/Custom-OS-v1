#!/bin/bash
set -e

# ============================================================
# 0. Configuration & Environment
# ============================================================
BASE_DIR="/home/nickx/Custom_OS_V1"
CUSTOM_DIR="$BASE_DIR/custom_initrd"
ISO_DIR="$BASE_DIR/iso"
SOURCE_DIR="$BASE_DIR/source"
TAURI_APP_PATH="/home/nickx/Downloads/d-secure-ui/src-tauri/target/release/app"
BG_COLOR="#060836" # Midnight Blue

echo "=== Initializing D-SecureOS Legacy Remastering (STABLE) ==="
# Handle nested root-owned directories carefully
if [ -d "$CUSTOM_DIR" ]; then
    echo "Clearing custom_initrd (might need sudo if owned by root)..."
    rm -rf "$CUSTOM_DIR" 2>/dev/null || (echo "Permission denied. Please run: sudo rm -rf $CUSTOM_DIR && ./remaster.sh" && exit 1)
fi
mkdir -p "$CUSTOM_DIR/etc/sysconfig"
mkdir -p "$CUSTOM_DIR/etc/skel"
mkdir -p "$CUSTOM_DIR/etc/udev/rules.d"
mkdir -p "$CUSTOM_DIR/opt/dsecure_dashboard"
mkdir -p "$CUSTOM_DIR/sbin"
mkdir -p "$CUSTOM_DIR/etc/init.d"
mkdir -p "$CUSTOM_DIR/usr/share"
mkdir -p "$CUSTOM_DIR/lib64" # Essential for Ubuntu binary compatibility
mkdir -p "$CUSTOM_DIR/usr/local/bin"

# ============================================================
# 1. Aggressive Cleanup of Heavy/Unused Components
# ============================================================
echo "Cleaning up heavy libraries from ISO..."
HEAVY_TCZS=(
    nss.tcz
    alsa.tcz
    llvm15-lib.tcz
    libvdpau.tcz
    elfutils.tcz
    Xorg-7.7-3d.tcz
    perl5.tcz
    python3.9-pip.tcz
    python3.9.tcz
    tcl8.6.tcz
    tk8.6.tcz
    qt-5.x-base.tcz
    dsecure-deps.tcz
)

for tcz in "${HEAVY_TCZS[@]}"; do
    if [ -f "$ISO_DIR/cde/optional/$tcz" ]; then
        echo "  Removing: $tcz"
        rm -f "$ISO_DIR/cde/optional/$tcz"
        rm -f "$ISO_DIR/cde/optional/$tcz.dep" 2>/dev/null || true
        rm -f "$ISO_DIR/cde/optional/$tcz.md5.txt" 2>/dev/null || true
    fi
    sed -i "/^${tcz}$/d" "$ISO_DIR/cde/onboot.lst" 2>/dev/null || true
done

# Iterative Downloader for Tiny Core Extensions (Robust version)
download_tcz_dependencies() {
    local initial_dep=$1
    local queue=("$initial_dep")
    
    while [ ${#queue[@]} -gt 0 ]; do
        local dep="${queue[0]}"
        queue=("${queue[@]:1}") # Shift item
        
        # Skip invalid names or HTML tags
        if [[ "$dep" == "<"* ]] || [[ "$dep" != *".tcz" ]]; then
            continue
        fi

        local target="$ISO_DIR/cde/optional/$dep"
        
        # If file exists, verify it's not HTML or empty
        if [ -f "$target" ]; then
            if head -n 5 "$target" | grep -qi "<html"; then
                echo "  Removing invalid HTML file: $dep"
                rm -f "$target"
            elif [ ! -s "$target" ]; then
                echo "  Removing empty file: $dep"
                rm -f "$target"
            fi
        fi

        if [ ! -f "$target" ]; then
            echo "  Downloading: $dep..."
            if ! (cd "$ISO_DIR/cde/optional/" && curl -L -O -s -f "http://repo.tinycorelinux.net/15.x/x86_64/tcz/$dep"); then
                echo "    WARNING: Failed to download $dep"
                continue
            fi
            
            # Double check after download
            if head -n 5 "$target" | grep -qi "<html"; then
                echo "    Downloaded file is HTML (404)! Removing: $dep"
                rm -f "$target"
                continue
            fi
        fi

        # Always verify/download .dep file if needed
        local dep_file="$target.dep"
        if [ -f "$dep_file" ]; then
            if head -n 5 "$dep_file" | grep -qi "<html"; then
                echo "  Cleaning invalid .dep file: $dep_file"
                rm -f "$dep_file"
            fi
        fi
        
        if [ ! -f "$dep_file" ]; then
            if (cd "$ISO_DIR/cde/optional/" && curl -L -O -s -f "http://repo.tinycorelinux.net/15.x/x86_64/tcz/$dep.dep" 2>/dev/null); then
                if head -n 5 "$dep_file" | grep -qi "<html"; then
                    rm -f "$dep_file"
                fi
            fi
        fi
            
        # Add sub-dependencies to queue
        local dep_file="$target.dep"
        if [ -f "$dep_file" ]; then
            mapfile -t sub_deps < <(sed 's/\r//g' "$dep_file" | grep -v '^#' | grep -v '^$')
            for sub_dep in "${sub_deps[@]}"; do
                sub_dep=$(echo "$sub_dep" | xargs) # trim
                if [[ ! -z "$sub_dep" ]] && [[ "$sub_dep" == *".tcz" ]] && [[ "$sub_dep" != "<"* ]]; then
                    queue+=("$sub_dep")
                fi
            done
        fi
    done
}

echo "Ensuring full dependency tree for Tauri requirements..."
# webkitgtk-gtk3.tcz provides libwebkit2gtk-4.1.so.0 and libjavascriptcoregtk-4.1.so.0
NEW_DEPS=(
    libGL.tcz 
    libGLESv2.tcz 
    libEGL.tcz 
    gtk3.tcz 
    webkitgtk-gtk3.tcz
    libsoup3.tcz 
    libsoup.tcz
    librsvg.tcz 
    cairo.tcz 
    gdk-pixbuf2.tcz 
    pango.tcz
    at-spi2-core.tcz
    dbus.tcz
    fontconfig.tcz
    libsecret.tcz
    icu74.tcz
    gudev-lib.tcz
    openssl.tcz
    shared-mime-info.tcz
    gst-plugins-bad.tcz
    libavif.tcz
    libseccomp.tcz
    libxkbcommon.tcz
    libXcomposite.tcz
    libXdamage.tcz
    libidn2.tcz
    libnghttp2.tcz
    gcc_libs.tcz
)

for dep in "${NEW_DEPS[@]}"; do
    download_tcz_dependencies "$dep"
    if ! grep -q "$dep" "$ISO_DIR/cde/onboot.lst"; then
        echo "$dep" >> "$ISO_DIR/cde/onboot.lst"
    fi
done

# Final check: Remove any entries in onboot.lst that don't exist in optional/
# This cleans up the "webkit2gtk-4.1.tcz" error from previous attempts
TMP_LST=$(mktemp)
while read -r line; do
    if [ -f "$ISO_DIR/cde/optional/$line" ]; then
        echo "$line" >> "$TMP_LST"
    fi
done < "$ISO_DIR/cde/onboot.lst"
mv "$TMP_LST" "$ISO_DIR/cde/onboot.lst"
chmod 644 "$ISO_DIR/cde/onboot.lst"

# ============================================================
# 2. Build Splash Screen & Early Init Logic
# ============================================================
echo "Building Splash Screen binary..."
gcc -O3 "$BASE_DIR/tiny_splash.c" -o "$BASE_DIR/tiny_splash" -lm -static
cp "$BASE_DIR/tiny_splash" "$CUSTOM_DIR/sbin/"
cp "$BASE_DIR/splash.raw" "$CUSTOM_DIR/usr/share/splash.raw"

# Early Init - Minimal and Fast
cat <<'EOF' > "$CUSTOM_DIR/etc/init.d/rcS"
#!/bin/sh
# Start splash instantly
/sbin/tiny_splash > /dev/null 2>&1 &
setterm -cursor off > /dev/null 2>&1

[ -f /proc/cmdline ] || /bin/mount /proc
/bin/mount -o remount,rw /
/bin/mount -a
/bin/mount -t sysfs sysfs /sys

# Run system config (loads extensions)
/etc/init.d/tc-config > /dev/ttyS0 2>&1

# Start DBus system bus
if [ -f /usr/local/etc/init.d/dbus ]; then
    /usr/local/etc/init.d/dbus start > /dev/ttyS0 2>&1
fi

echo "[SYSTEM] rcS FINISHED. Starting X..." > /dev/ttyS0
EOF
chmod +x "$CUSTOM_DIR/etc/init.d/rcS"

# ============================================================
# 3. System Configuration & Startup
# ============================================================
echo "tc" > "$CUSTOM_DIR/etc/sysconfig/tcuser"
echo "Xorg" > "$CUSTOM_DIR/etc/sysconfig/Xserver"
echo "flwm" > "$CUSTOM_DIR/etc/sysconfig/desktop"

cat <<'EOF' > "$CUSTOM_DIR/etc/inittab"
::sysinit:/etc/init.d/rcS
::ctrlaltdel:/sbin/reboot
::shutdown:/sbin/swapoff -a
::shutdown:/bin/umount -a -r
::restart:/sbin/init
tty1::respawn:/sbin/getty -n -l /sbin/autologin 38400 tty1
EOF

cat <<'EOF' > "$CUSTOM_DIR/sbin/autologin"
#!/bin/sh
exec /bin/login -f tc
EOF
chmod +x "$CUSTOM_DIR/sbin/autologin"

cat <<'EOF' > "$CUSTOM_DIR/etc/skel/.profile"
export PATH=$HOME/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
[ -d /etc/sysconfig/tcedir/ondemand ] && export PATH=$PATH:/etc/sysconfig/tcedir/ondemand
export PS1=''
if [ ! -f /tmp/.X_started ]; then
    touch /tmp/.X_started
    echo "Starting X" > /dev/ttyS0
    sudo touch /tmp/splash_done 2>/dev/null
    sudo pkill -9 tiny_splash 2>/dev/null || true
    startx > /dev/ttyS0 2>&1
fi
EOF

# .xsession — Launch Native Tauri Dashboard
cat <<XEOF > "$CUSTOM_DIR/etc/skel/.xsession"
#!/bin/sh
# Terminate hardware splash
sudo touch /tmp/splash_done 2>/dev/null
echo "Ending splash..." > /dev/ttyS0
sudo pkill -9 tiny_splash 2>/dev/null || true

# Set root window color (Diagnostic)
xsetroot -solid "$BG_COLOR" 2>/dev/null

# Start WM in background
flwm &
sleep 2

# Paths
export DISPLAY=:0.0
export LD_LIBRARY_PATH=/usr/local/lib:/usr/lib:/lib

echo "[SYSTEM] Starting Tauri Dashboard with D-Bus..." > /dev/ttyS0
# DEBUG: List libraries to verify loading
echo "[DEBUG] Libraries in /usr/local/lib:" > /dev/ttyS0
ls /usr/local/lib/libgdk-3.so* > /dev/ttyS0 2>&1 || echo "libgdk-3 NOT FOUND" > /dev/ttyS0

sudo chmod +x /usr/local/bin/d-secure-app
ldd /usr/local/bin/d-secure-app > /dev/ttyS0 2>&1

# Ensure we have a session DBus for Tauri/WebKit
if ! pgrep -x "dbus-daemon" > /dev/null; then
    dbus-run-session -- /usr/local/bin/d-secure-app > /dev/ttyS0 2>&1
else
    /usr/local/bin/d-secure-app > /dev/ttyS0 2>&1
fi

# Fallback keep-alive loop
while true; do
    sleep 3600
done
XEOF
chmod 755 "$CUSTOM_DIR/etc/skel/.xsession"
cp "$CUSTOM_DIR/etc/skel/.xsession" "$CUSTOM_DIR/etc/skel/.xinitrc"

# ============================================================
# 4. Handle Application Binary
# ============================================================
mkdir -p "$CUSTOM_DIR/usr/local/bin"
if [ -f "$TAURI_APP_PATH" ]; then
    echo "Copying Tauri binary..."
    cp "$TAURI_APP_PATH" "$CUSTOM_DIR/usr/local/bin/d-secure-app"
    chmod +x "$CUSTOM_DIR/usr/local/bin/d-secure-app"
    # Essential link for Ubuntu binaries
    mkdir -p "$CUSTOM_DIR/lib64"
    ln -sf /lib/ld-linux-x86-64.so.2 "$CUSTOM_DIR/lib64/ld-linux-x86-64.so.2"
else
    echo "ERROR: Tauri binary not found at $TAURI_APP_PATH!"
    exit 1
fi

# ============================================================
# 5. Final Packaging (Slim Mode - Fast Boot)
# ============================================================
echo "Packaging custom initrd (Slim Mode)..."
# We keep initrd small. Extensions remain in /cde on ISO.
# Tiny Core loads them from /cde automatically on boot.
cd "$CUSTOM_DIR"
find . | cpio -o -H newc --owner 0:0 | gzip > "$ISO_DIR/boot/custom.gz"
cp "$SOURCE_DIR/corepure64.gz" "$ISO_DIR/boot/corepure64.gz"
cp "$SOURCE_DIR/vmlinuz64"     "$ISO_DIR/boot/vmlinuz64"

echo "=== Remastering Complete (Performance Mode) ==="
echo "ISO size will be: $(du -sh "$ISO_DIR" | cut -f1)"

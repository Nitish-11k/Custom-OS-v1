#!/bin/sh
# Terminate hardware splash
sudo touch /tmp/splash_done 2>/dev/null
echo "Ending splash..." > /dev/ttyS0
sudo pkill -9 tiny_splash 2>/dev/null || true

# Set root window color (Diagnostic)
xsetroot -solid "#060836" 2>/dev/null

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

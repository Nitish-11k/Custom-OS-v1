#!/bin/sh

# D-Secure Dashboard Launcher

# Ensure X is running. If this script is called from .profile or similar, 
# X might need to be started first, or this script is called BY .xsession.

echo "Starting D-Secure Dashboard..."

# Standard Tiny Core way to start graphical apps is usually via .xsession or after X start.
# Assuming this runs inside the X session:

# Navigate to dashboard directory
cd /opt/dsecure_dashboard

# Run the dashboard
python3 dashboard.py

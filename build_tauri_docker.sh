#!/bin/bash
set -e

APP_DIR="/home/nickx/Downloads/d-secure-ui"

# We must use debian 12 or Ubuntu 22.04 because of glibc <= 2.38 requirements
# Ubuntu 22.04 uses glibc 2.35.
docker run --rm -v "$APP_DIR:/app" ubuntu:22.04 bash -c "
  export DEBIAN_FRONTEND=noninteractive
  apt-get update
  apt-get install -y curl wget build-essential libwebkit2gtk-4.1-dev libssl-dev libgtk-3-dev libayatana-appindicator3-dev librsvg2-dev patchelf pkg-config sudo
  
  curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
  source ~/.cargo/env
  
  curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
  apt-get install -y nodejs
  
  cd /app
  npm install
  npm run tauri build
  chown -R $(id -u):$(id -g) /app
"

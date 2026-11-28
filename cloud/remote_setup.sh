#!/usr/bin/env bash
# Runs only on the rented GPU machine: libraries, Blender 5.2.1 (checksum verified), then one render.
set -euo pipefail
cd /root
t0=$(date +%s)
step() { echo "STEP $1 at $(( $(date +%s) - t0 ))s"; }
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq libx11-6 libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libsm6 libice6 \
  libxkbcommon0 libxext6 libxrandr2 libxinerama1 libxcursor1 libegl1 xz-utils unzip curl >/dev/null
step libraries
curl -fsSL -o blender.tar.xz https://download.blender.org/release/Blender5.2/blender-5.2.1-linux-x64.tar.xz
echo "a31f524fa99a527d3d52b7f5aaa68c34e1a19d5a1c9473f79c5cc610fd5b10e9  blender.tar.xz" | sha256sum -c -
step download
tar -xf blender.tar.xz
rm blender.tar.xz
step unpack
mkdir -p studio
cd studio
unzip -oq ../cloud_package.zip
# one picture by default; VIEWS= (set but empty) renders the full set, including standing and walking
VIEWS="${VIEWS-01}" BLENDER=/root/blender-5.2.1-linux-x64/blender bash cloud/run_on_gpu.sh
step render
ls -la out/renders

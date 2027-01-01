#!/usr/bin/env bash
# Rebuilds everything the reels need in /home/claude/{dl,assets,work}.
# Needs Python 3.13 and access to: PyPI, polyhaven.com (api. and dl.polyhaven.org), extensions.blender.org, raw.githubusercontent.com
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT=/home/claude; mkdir -p $ROOT/{dl,assets,work}
python3.13 -m pip install --break-system-packages bpy==5.3.1 scipy opencv-python-headless pillow kokoro-onnx soundfile
cp -r "$HERE"/. $ROOT/work/
python3 "$HERE/fetch_assets.py"
cd $ROOT/dl
curl -sSL -o mpfb.zip "https://extensions.blender.org/download/sha256:c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad/add-on-mpfb-v2.0.18.zip"
echo "c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad  mpfb.zip" | sha256sum -c
mkdir -p mpfb_x && unzip -qo mpfb.zip -d mpfb_x
for i in 02_03 08_01 02_01 09_08 14_14 86_02 42_01; do s=$(printf "%03d" $((10#${i%_*}))); curl -sSL -o $i.bvh https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/$s/$i.bvh; done
mkdir -p $ROOT/voice; V=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
curl -sSL -o $ROOT/voice/voices.bin $V/voices-v1.0.bin; curl -sSL -o $ROOT/voice/kokoro.onnx $V/kokoro-v1.0.onnx
cd $ROOT/work
python3.13 human.py; python3.13 hands.py; python3.13 char2.py
for m in walk jog knee bend swing over mid heel quick; do MOTION=$m python3.13 char3.py; done

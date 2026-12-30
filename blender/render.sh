#!/usr/bin/env bash
# usage: bash render.sh 01      (run it in /home/claude/work after setup.sh)
set -e
EP=$1; python3.13 voice.py $EP; python3.13 audio.py $EP
for i in 1 2 3 4 5 6; do python3.13 reel.py ep=$EP shot=$i res=0.6667 spp=5 frames=0-119 out=ep$EP skip=1; done
python3 post.py $EP ep$EP reel_$EP.mp4

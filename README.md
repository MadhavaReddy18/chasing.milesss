# chasing.milesss

3D reels that help beginners start running. Every reel is 30 seconds, vertical 1080x1920, made of 6 shots of 5 seconds.

- `reels/` : the finished videos, each with an Instagram caption and the voiceover lines
- `later/` : reels kept for later
- `SERIES.md` : the list of reels and what is done
- `blender/` : the code that makes them (Blender Cycles through Python)

## Making a reel

```
bash blender/setup.sh            # once: Blender, assets, runner (about 15 minutes)
cd /home/claude/work
bash render.sh 01                # about 2 hours on 2 CPU cores
```

A reel is two files in `blender/eps/`: `epNN.json` (captions, voiceover, which motion) and `epNN.py` (the cameras).

## Credits

- Skies, textures and models: [Poly Haven](https://polyhaven.com) (CC0)
- Runner body: [MPFB / MakeHuman](https://static.makehumancommunity.org/mpfb.html)
- Running and walking motion: CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu)
- Voice: [Kokoro](https://github.com/thewh1teagle/kokoro-onnx), an open text-to-speech voice (computer generated)

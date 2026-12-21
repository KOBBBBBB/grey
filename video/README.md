# Stickman reel (Blender)

* `src/build_scene.py` – gradi celu Blender scenu (bpy): 2D stickman rigovi, 7 različitih 3D lokacija,
  kamera se približava/odmiče po scenama, titlovi reč po reč u centru (rastu odozdo nagore, uz fade).
* `src/words.json` – vremena reči (iz ElevenLabs glasa). Za drugi tekst/glas samo zameni ovo + `assets/voice.mp3`.
* `src/render.py` – renderuje opseg kadrova (Cycles, CPU).
* `src/make_video.sh` – frejmovi + glas → MP4 1080×1920.
* `script_sr.md` – tekst i storyboard.

```
python build_scene.py -- reel.blend
python render.py -- reel.blend frames 0 1109 67 12      # 67 = 720x1280, 12 uzoraka
./make_video.sh frames out.mp4
```

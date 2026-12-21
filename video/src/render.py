"""python render.py -- scene.blend outdir start end [pct] [samples]   (inclusive frame range)"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]
blend, outdir, f0, f1 = a[0], a[1], int(a[2]), int(a[3])
pct = int(a[4]) if len(a) > 4 else 100
smp = int(a[5]) if len(a) > 5 else 24
step = int(a[6]) if len(a) > 6 else 1
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.render.use_persistent_data = False
if pct == 67: sc.render.resolution_x = 720; sc.render.resolution_y = 1280; sc.render.resolution_percentage = 100
else: sc.render.resolution_percentage = pct
sc.cycles.samples = smp
os.makedirs(outdir, exist_ok=True)
t0 = time.time(); n = 0
for f in range(f0, f1 + 1, step):
    out = os.path.join(outdir, 'f_%04d.png' % f)
    if os.path.exists(out): continue
    sc.frame_set(f); sc.render.filepath = out
    bpy.ops.render.render(write_still=True); n += 1
    print('FRAME', f, round(time.time() - t0, 1), flush=True)
print('DONE', n, 'frames', round(time.time() - t0, 1), 's')

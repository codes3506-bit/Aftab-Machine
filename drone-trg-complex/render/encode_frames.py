"""Encode finished frame folders build/proposal4/frames/NN/*.jpg into build/proposal4/clip_NN_name.mp4.
Prints the clips still missing frames and exits 1 if any are incomplete."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(HERE, '..', 'build', 'proposal4')
clips = json.loads(subprocess.check_output(['node', '-e', "const {CLIPS}=require('./proposal_timeline');console.log(JSON.stringify(CLIPS.map(c=>[c.name,Math.round(c.dur*30)])))"], cwd=HERE))
missing = 0
for i, (name, n) in enumerate(clips):
    out = os.path.join(V, 'clip_%02d_%s.mp4' % (i, name)); d = os.path.join(V, 'frames', '%02d' % i)
    have = sum(os.path.exists(os.path.join(d, '%05d.jpg' % f)) for f in range(n))
    if os.path.exists(out) and have < n and not os.path.isdir(d): continue  # encoded earlier by the old renderer
    if have < n: print(f'{i:02d} {name}: {have}/{n}'); missing += n - have; continue
    if os.path.exists(out) and os.path.getmtime(out) > max(os.path.getmtime(os.path.join(d, '%05d.jpg' % f)) for f in range(n)): continue
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', os.path.join(d, '%05d.jpg'), '-vf', 'scale=3840:2160:flags=lanczos',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', out])
    print('encoded', out)
print('frames missing:', missing); sys.exit(1 if missing else 0)

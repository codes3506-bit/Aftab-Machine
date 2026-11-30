"""v5 (2 min): encode new frame folders (build/proposal5/frames/NN) and the reused v4 interior frames into clips,
join them with 0.5 s crossfades, add the score -> deliverables/Drone_Simulator_Trg_Complex_44_Div_Proposal_v5_4K.mp4 (< 400 MB)."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(HERE, '..', 'build', 'proposal5'); V4 = os.path.join(HERE, '..', 'build', 'proposal4')
OUTF = os.path.join(HERE, '..', 'deliverables', 'Drone_Simulator_Trg_Complex_44_Div_Proposal_v5_4K.mp4')
clips = json.loads(subprocess.check_output(['node', '-e', "const {CLIPS}=require('./proposal_timeline');console.log(JSON.stringify(CLIPS.map(c=>[c.name,Math.round(c.dur*30),c.reuse||null])))"], cwd=HERE))
files, missing = [], 0
for i, (name, n, reuse) in enumerate(clips):
    out = os.path.join(V, 'clip_%02d_%s.mp4' % (i, name)); files.append(out)
    if reuse: d, f0 = os.path.normpath(os.path.join(V, 'frames', reuse['dir'])), reuse['f0']
    else: d, f0 = os.path.join(V, 'frames', '%02d' % i), 0
    have = sum(os.path.exists(os.path.join(d, '%05d.jpg' % f)) for f in range(f0, f0 + n))
    if have < n: print(f'{i:02d} {name}: {have}/{n}'); missing += n - have; continue
    if os.path.exists(out): continue
    subprocess.check_call(['nice', '-n', '19', 'ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-start_number', str(f0), '-i', os.path.join(d, '%05d.jpg'), '-frames:v', str(n),
                           '-vf', 'scale=3840:2160:flags=lanczos', '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', out + '.tmp.mp4'])
    os.rename(out + '.tmp.mp4', out); print('encoded', out, flush=True)
print('frames missing:', missing)
if missing or '--encode-only' in sys.argv: sys.exit(1 if missing else 0)
durs = [float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f])) for f in files]
XF = 0.5
inputs = sum([['-i', f] for f in files], []) + ['-i', os.path.join(V4, 'soundtrack.wav')]
fc, prev, off = [f'[{i}:v]settb=AVTB,fps=30,format=yuv420p[v{i}]' for i in range(len(files))], '[v0]', 0.0
for i in range(1, len(files)):
    off += durs[i - 1] - XF
    fc.append(f'{prev}[v{i}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]'); prev = f'[x{i}]'
total = off + durs[-1]
fc.append(f'{prev}fade=t=in:st=0:d=0.8,fade=t=out:st={total - 1.2:.3f}:d=1.2[v]')
fc.append(f'[{len(files)}:a]atrim=0:{total:.3f},afade=t=in:st=0:d=0.5,afade=t=out:st={total - 3:.3f}:d=3[a]')
subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                       '-c:v', 'libx264', '-preset', 'medium', '-b:v', '24M', '-maxrate', '30M', '-bufsize', '48M', '-tune', 'film', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                       '-c:a', 'aac', '-b:a', '192k', OUTF])
print(OUTF, round(total, 2), 's', os.path.getsize(OUTF) // 1024 // 1024, 'MB')

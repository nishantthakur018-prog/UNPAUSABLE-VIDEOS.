"""Render on a Windows PC with your own Blender (GPU).  blender -b --python pc_render.py -- test | render s3 s5 ...
Finished frames are skipped, so it can be stopped and started again at any time. It only writes inside this folder."""
import bpy,sys,os,time
H=os.path.dirname(os.path.abspath(__file__)); N=dict(s1=165,s3=330,s5=480,s6=465)
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['test']; LOG=[]
def say(*x):
    m=' '.join(map(str,x)); print(m,flush=True); LOG.append(m)
def blend(k):
    for p in(f'{H}/{k}.blend',f'{H}/../project/{k}.blend'):
        if os.path.exists(p): return p
    raise SystemExit(k+'.blend is missing: unzip the whole folder first')
def gpu():
    try: p=bpy.context.preferences.addons['cycles'].preferences
    except KeyError: say('Cycles preferences not found, using processor'); return 'CPU'
    for t in('OPTIX','CUDA'):
        try: p.compute_device_type=t; p.refresh_devices()
        except Exception: continue
        g=[d for d in p.devices if d.type==t]
        if g:
            for d in p.devices: d.use=d.type==t
            say('Graphics card:',g[0].name,'using',t); return 'GPU'
    say('No usable NVIDIA card found, using processor'); return 'CPU'
def load(k):
    bpy.ops.wm.open_mainfile(filepath=blend(k)); dev=gpu(); s=bpy.context.scene; s.cycles.device=dev
    if dev=='GPU' and hasattr(s.cycles,'denoising_use_gpu'): s.cycles.denoising_use_gpu=True
    for q in s.objects:
        if q.get('beam'): q.hide_render=True      # light beams are already rendered
    r=s.render; r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,int(os.environ.get('BQ_SCALE',100)); return s
def frame(s,k,f,d):
    p=f'{H}/{d}/{k}/{f:04d}.png'; os.makedirs(os.path.dirname(p),exist_ok=True); t=time.time(); s.frame_set(f); s.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p); return time.time()-t
say('Blender',bpy.app.version_string)
if bpy.app.version<(5,0,0): say('This Blender is too old for these files. Please install the newest version from blender.org.'); raise SystemExit(1)
if A[0]=='test':
    tot=0
    for k,fs in(('s3',(150,151,152)),('s5',(300,301,302)),('s6',(200,201,202))):
        s=load(k); q=[frame(s,k,f,'test_frames') for f in fs]; a=sum(q[1:])/2; tot+=a*N[k]; say(f'{k}: {a:.1f} seconds per picture, whole scene about {a*N[k]/60:.0f} minutes')
    say(f'These three scenes together: about {tot/3600:.1f} hours'); open(f'{H}/speed_result.txt','w').write('\n'.join(LOG))
else:
    for k in A[1:]:
        s=load(k)
        for f in range(N[k]):
            if not os.path.exists(f'{H}/pc_frames/{k}/{f:04d}.png'): print(k,f+1,'of',N[k],round(frame(s,k,f,'pc_frames'),1),'s',flush=True)

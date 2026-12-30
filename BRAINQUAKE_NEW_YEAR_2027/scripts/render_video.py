"""Render every scene separately, resumable: existing frames are skipped.  python render_video.py s2 s5 ... [--beam]
Delete a scene's frame folder (or single frames) to re-render just that part."""
import subprocess,sys,os
SC=dict(s1=(['room.py','s1'],165),s2=(['room.py','s2'],330),s3=(['hourglass.py'],330),s4=(['doors.py'],480),s5=(['path.py'],480),s6=(['room.py','s6'],465))
H=os.path.dirname(os.path.abspath(__file__)); a=sys.argv[1:]; beam='--beam' in a
for k in [q for q in a if q in SC]:
    cmd,n=SC[k]; subprocess.run([sys.executable,*cmd,'--frames',f'0:{n}']+(['--beam','--out',f'/tmp/bq/{k}_beam'] if beam else ['--out',f'/tmp/bq/{k}']),cwd=H,check=True,stdout=open(f'/tmp/bq/{k}{"_beam" if beam else ""}.log','a'),stderr=subprocess.STDOUT)

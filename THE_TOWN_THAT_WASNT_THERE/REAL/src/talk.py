"""talk.py picture audio outdir [pose=.7] [crop=2.3] : makes the person in the picture say the audio (25 pictures a second, whole picture kept)"""
import sys,os,time;sys.path.insert(0,'joy');import numpy as np,cv2,torch;torch.set_num_threads(int(os.environ.get('TH',4)))
import mediapipe as mp;from types import SimpleNamespace as NS
from src.config.inference_config import InferenceConfig;from src.live_portrait_wmg_wrapper import LivePortraitWrapper;from src.utils.crop import crop_image,prepare_paste_back,paste_back;from src.utils.camera import get_rotation_matrix
pic,aud,out=sys.argv[1:4];K=float(sys.argv[4]) if len(sys.argv)>4 else .7;SC=float(sys.argv[5]) if len(sys.argv)>5 else 2.3;os.makedirs(out,exist_ok=True)
im=cv2.cvtColor(cv2.imread(pic),cv2.COLOR_BGR2RGB);H,W=im.shape[:2];O=mp.tasks.vision
with O.FaceLandmarker.create_from_options(O.FaceLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path='m/face.task'))) as f:L=f.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=im)).face_landmarks[0]
P=lambda *i:np.mean([[L[k].x*W,L[k].y*H] for k in i],0);p5=np.array([P(33,133),P(362,263),P(1),P(61),P(291)],np.float32)
w=LivePortraitWrapper(InferenceConfig(flag_force_cpu=True,flag_use_half_precision=False));torch.manual_seed(int(os.environ.get('SEED',1)))
mo=w.gen_motion_sequence(NS(audio=aud,cfg_mode='incremental',cfg_cond=None,cfg_scale=float(os.environ.get('CFG',2.8)),is_smooth_motion=True));M=mo['motion'];n=len(M);print('frames',n,flush=True)
c=crop_image(im,p5,dsize=512,scale=SC,vx_ratio=0,vy_ratio=-.125,flag_do_rot=True);src=c['img_crop'];I=w.prepare_source(cv2.resize(src,(256,256),interpolation=cv2.INTER_AREA));s=w.get_kp_info(I);R0=get_rotation_matrix(s['pitch'],s['yaw'],s['roll']);f=w.extract_feature_3d(I);xs=w.transform_keypoint(s);T=lambda a:torch.tensor(a)
cfg=w.inference_cfg;mask=prepare_paste_back(cfg.mask_crop,c['M_c2o'],dsize=(W,H));np.save(out+'/M.npy',c['M_c2o'])
md={k:T(np.mean([m[k] for m in M],0)) for k in('exp','scale','t','pitch','yaw','roll')};t0=time.time();LP=float(os.environ.get('LIP',.72));A=int(os.environ.get('FROM',0));B=int(os.environ.get('TO',9999))
for i,m in enumerate(M):
    o=f'{out}/{i:04d}.png'
    if os.path.exists(o) or not A<=i<B:continue
    Rd=get_rotation_matrix(K*(T(m['pitch'])-md['pitch']),K*(T(m['yaw'])-md['yaw']),K*(T(m['roll'])-md['roll']));d=s['exp']+.8*(T(m['exp'])-md['exp'])
    for j in(6,12,14,17,19,20):d[:,j]=(1-LP)*s['exp'][:,j]+LP*T(m['exp'])[:,j]
    x=s['scale']*(1+K*(T(m['scale'])/md['scale']-1))*(s['kp']@(Rd@R0)+d);tt=s['t']+K*(T(m['t'])-md['t']);tt[...,2]=0;x=w.stitching(xs,x+tt[:,None] if tt.ndim==2 else x+tt)
    a=w.parse_output(w.warp_decode(f,xs,x)['out'])[0];cv2.imwrite(f'{out}/f{i:04d}.png',a[:,:,::-1]);r=paste_back(a,c['M_c2o'],im,mask);cv2.imwrite(o,r[:,:,::-1])
    if i in(1,10):print('each',round((time.time()-t0)/(i+1),2),'s',flush=True)
print('done',round(time.time()-t0))

import subprocess as sp,numpy as np,re
N='output/final/BRAINQUAKE_THE_DISAPPEARING_DOT.mp4'
print(sp.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate:format=duration,size','-of','compact',N],capture_output=True,text=True).stdout)
e=sp.run(['ffmpeg','-hide_banner','-i',N,'-vf','blackdetect=d=0.03:pic_th=0.999:pix_th=0.12','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
print('empty frames:',re.findall('black_start.*',e) or 'none');print('loudness',re.findall(r'I:\s+(\S+) LUFS',e)[-1],'LUFS, peak',re.findall(r'Peak:\s+(\S+)',e)[-1],'dB')
v=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',N,'-vf','crop=1080:100:0:650,scale=in_color_matrix=bt709','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(-1,100,1080,3)
b=v[:342].astype(np.int16);print('0 to 11.4 s: biggest change in the cross area',abs(b[:,:,100:200]-b[0,:,100:200]).max(),'and the dot area',abs(b[:,:,880:980]-b[0,:,880:980]).max(),'(of 255; under about 12 is only compression)')
print('background colour',b[0,2,500],'wanted [8 11 18]')
f=lambda n:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',N,'-vf',f"select=eq(n\\,{n})",'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).astype(int)
print('last frame vs first frame:',round((abs(f(599)-f(0))>40).mean()*100,2),'% of the picture differs')

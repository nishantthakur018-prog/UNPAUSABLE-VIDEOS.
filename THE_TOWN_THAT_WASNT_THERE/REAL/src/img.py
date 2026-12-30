"""img.py jobs.json : makes pictures with FLUX.2 klein on the processor. job: {out,prompt,w,h,seed,ref:[files]}"""
import sys,json,time,torch,gc,os;from diffusers import Flux2KleinPipeline;from PIL import Image
torch.set_num_threads(4);J=[j for j in json.load(open(sys.argv[1])) if not os.path.exists(j['out'])];M='m/klein';t=time.time()
p=Flux2KleinPipeline.from_pretrained(M,transformer=None,vae=None,torch_dtype=torch.bfloat16);E=[]
with torch.no_grad():
    for j in J:E.append(p.encode_prompt(prompt=j['prompt'],device='cpu')[0].clone())
print('text',round(time.time()-t),flush=True);del p;gc.collect()
p=Flux2KleinPipeline.from_pretrained(M,text_encoder=None,tokenizer=None,torch_dtype=torch.bfloat16);p.set_progress_bar_config(disable=True)
print('loaded',round(time.time()-t),flush=True)
for j,e in zip(J,E):
    a=time.time();kw={}
    if j.get('ref'):kw['image']=[Image.open(f).convert('RGB') for f in j['ref']]
    with torch.no_grad():im=p(prompt_embeds=e,width=j['w'],height=j['h'],num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(j['seed']),**kw).images[0]
    im.save(j['out']);print(j['out'],round(time.time()-a),'s',flush=True)

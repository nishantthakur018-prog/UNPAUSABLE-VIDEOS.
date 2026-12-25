# renders the recorded sound bank with earshot (one process per slice, run in parallel):  sounds.py <scratch> <k> <n>
import sys,subprocess,os
S,k,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.makedirs('audio/bank',exist_ok=True)
B=dict(flap1='flick/paper',flap2='paper/page',flap3='cloth/flag',flap4='swipe/paper',flap5='page/turn',slide='slide/paper',crumple='paper/crumple',pencil='pencil/write',stamp='stamp/press',relay='switch/electronic',relay2='switch/panel',step='step/floorboard',tick='tick/metal',clock='clock/mechanical',creak='swing/creak',creak2='floor/creak',gate='gate/metal',latch='lock/latch',pipe='anvil/strike',wind='wind/open',wind2='wind/mountain',grass='wind/trees',crickets='night/crickets',birds='forest/morning',room='room_tone/quiet',hum='fridge/hum',machine='space_hum/ship',motor='garage_door/open',printer='fax/machine',typekey='typewriter/key',impact='impact/deep',impact2='impact/swell',soft='bass_drum/orchestral',boomw='boom/wide',whoosh='pro_whoosh_big/windy',whoosh2='whoosh_big/thump_airy',gong='swell/gong',quake='rumble/quake',bowl='note/singing_bowl',door='boom/door',dead='downlifter/tape',shutter='switch/heater',far='explosion/far')
for i,(name,d) in enumerate(sorted(B.items())):
    if i%n!=k or os.path.exists(f'audio/bank/{name}.wav'): continue
    r=subprocess.run([S+'/ven/bin/earshot','make','--sound',d,'-o',f'audio/bank/{name}.wav','--threads','1'],capture_output=True,text=True)
    if r.returncode: print(name,d,r.stderr[-200:])

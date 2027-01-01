s=open('/home/claude/projects/ep005/src/voice_run.py').read()
LL=[('h','This broccoli looks clean. So why wash it?',1.12,.06),('a1','It grew outside, where soil carries bacteria.',1.16,.22),('a2','Then it passed through a lot of hands.',1.16,.18),('b','But a quick splash is not enough.',1.04,.36),('c','Broccoli is waxy, so water rolls right off.',1.12,.26),('d','And tiny aphids can hide deep inside.',1.08,.24),('e','So flip it head down, and swish it in cool water.',1.14,.28),('f','Then rinse it under the tap, and rub. No soap.',1.14,.20),('g',"It won't remove every germ. But it does cut them down.",1.12,.28)]
a=s.index('LL=');b=s.index('\nP=[]');s=s[:a]+'LL='+repr(LL)+s[b:];s=s.replace("pe+.7)","pe+.55)").replace("'../audio/","'audio/")
exec(s)

import sys,time; sys.path.insert(0,'.')
from bigear import *
reset(); build(); world(sky=(7,115),strength=.12); light('SUN',(0,0,50),3.6,(1,.72,.45),.01,target=(-60,28,40.5-0))
grass(75,-70,34,34)
c=camera(28); look(c,(82,-78,1.5),(0,25,9)); O=sys.argv[1]
t=time.time(); render(O+'/be1.png',1280,720,24); print('T',time.time()-t); t=time.time()
look(c,(120,-95,62),(0,5,2)); render(O+'/be2.png',1280,720,24); print('T',time.time()-t); t=time.time()
look(c,(9,45,3.2),(0,62,3)); render(O+'/be3.png',1280,720,24); print('T',time.time()-t)

import sys
def ed(f,ps):
    s=open(f).read()
    for a,b in ps:
        assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
    open(f,'w').write(s)

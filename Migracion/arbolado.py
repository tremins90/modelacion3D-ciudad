# Vegetación instanciada a partir de los centros de tronco del modelo Detalle.
from terraprinter import root,out,groups,export,palette,layers,tube,quad,json
import math,random
from math import sin,cos,pi
raw=(root/'Assets/LaSerena/Referencias/Detalle.obj').read_text().split('o Hedges_Trees\n')[1].split('o Fences')[0]
import itertools
verts=[tuple(map(float,l.split()[1:])) for l in raw.splitlines() if l.startswith('v ')]
base=[list(g) for bottom,g in itertools.groupby(verts,lambda v:v[1]==-1.4814) if bottom]
rng=random.Random(39)
U=rng.uniform
trees=[]
for ring in base:
    x,_,z=[sum(a)/len(a) for a in zip(*ring)]
    if 36<x<440 and abs(z-.01*x)<2.7:z=.01*x+(3.95 if z>.01*x else -3.95)
    trees.append([x*100,z*100,U(0,360),U(.76,1.15)])
(out/'arbolado.json').write_text(json.dumps(trees))
palette.update(Corteza=('594337',.9),Follaje=('3f5427',.85),Brotes=('6b7a39',.88))
def branch(a,b,w,r):
    # Orientar el eje de las secciones en cada bifurcación.
    v=[p-q for p,q in zip(b,a)];d=math.hypot(*v)
    x,y,z=[i/d for i in v]
    l=math.hypot(x,y) or 1
    u=(y/l,-x/l,0);t=(-z*x/l,-z*y/l,l)
    n=9 if w>.07 else 5
    def ring(pt,rad,j):
        f=2*pi*j/n
        return tuple(p+rad*(i*cos(f)+k*sin(f)) for p,i,k in zip(pt,u,t))
    for j in range(n):quad('Corteza',ring(a,w,j),ring(b,r,j),ring(b,r,j+1),ring(a,w,j+1))
branch((0,-.16,0),(.07,.65,-.04),.47,.33)
branch((.07,.65,-.04),(-.12,2.65,.12),.34,.26)
branch((-.12,2.65,.12),(.28,5.5,-.17),.27,.15)
branch((.28,5.5,-.17),(.06,8.5,.17),.17,.065)
for i in range(16):
    a=i*2.4
    h=2.65+i*.34
    p=(.04,h,0)
    R=U(2.7,4.1) if i<11 else U(1.4,2.9)
    q=(R*.55*cos(a),h+U(.8,1.55),R*.55*sin(a))
    branch(p,q,.15-.005*i,.079)
    for j in range(5):
        b=a+U(-.78,.78)
        r=R*U(.73,1.19)
        top=(r*cos(b),q[1]+U(.38,2.3),r*sin(b))
        branch(q,top,.068,.021)
        for l in range(7):
            f=U(0,6.28);m=U(.34,1.33)
            c=(top[0]+m*cos(f),top[1]+U(-.59,1.38),top[2]+m*sin(f))
            branch(top,c,.023,.006)
            for _ in range(39):
                angle=U(0,6.28);rad=U(0,.93)
                x=c[0]+rad*cos(angle);z=c[2]+rad*sin(angle);y=c[1]+U(-.56,.56)-rad*.31
                a1=U(0,6.28);length=U(.14,.30);w=length*.53
                dx=cos(a1)*length;dz=sin(a1)*length;dy=U(-.18,.21)
                quad('Brotes' if U(0,1)<.28 else 'Follaje',(x-dx,y-dy,z-dz),(x-sin(a1)*w,y+.035,z+cos(a1)*w),(x+dx,y+dy,z+dz),(x+sin(a1)*w,y-.035,z-cos(a1)*w))
for k in ['Corteza','Follaje','Brotes']:export(k,layers[k])
print(len(trees),'arboles')

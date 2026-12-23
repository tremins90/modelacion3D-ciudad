"""Prepara la variante del cruce. Coordenadas en metros al oeste, norte y arriba."""
from cruce import glb,tt,walk,alias,mallas,trim,pal,tex,root
from collections import defaultdict
import math,json
from math import sin,cos,pi
tt.out=tt.out.parent/'Plazas'
tt.out.mkdir(exist_ok=True)
ref={a['id']:a for a in json.loads((root/'Unreal/imagenes/inventario_gemini.json').read_text(encoding='utf8'))['objetos']}
def xy(k):
    p=ref[k]['posicion_m']
    return p['x'],p['y']
pal.update(Sidewalk='bd887a',BaldosaGris='aaa6a0',BaldosaArena='c6b8a0',Reja='304f3d',Kiosk='375739',Tierra='937851',Pino='335443',Marfil='eae8dc',Ocre='d6c08b',Gabinete='929da0',Azul='2d568d',Rosa='b68ba6',Blanco='ecebdd',Bandera='bd3228',Verde='19604e',CurbYellow='dab24c')
def local(x,h,y):
    return x-.108*y,y,h
def pos(x,y,h):return (x+.108*y,h,y)
def work():
    for path,pts,uv,subs in walk():
        if 'Ramas_y_copa' in path or 'Fondo_urbano' in path:continue
        kind=path[:2]
        if kind=='05' and ('/NE_' in path or '/SE_' in path or 'Quiosco' in path):continue
        if kind=='02' and 'Vereda_O' in path:continue
        if kind=='04' and 'Oeste_' in path and 'Portada' not in path:continue
        if kind=='06' and 'Francisco_de_Aguirre' in path:continue
        g={'01':'Calzada','02':'Veredas','04':'Bandejon','06':'Mobiliario'}.get(kind,'Casona' if '/SO_' in path else 'Palacio')
        transform=lambda x,h,y:(x,h+.017,y)
        if 'Portada' in path:
            transform=lambda x,h,y:(x+2.28,.316+(h-.15)*.9,1.55*(y-.08))
        if g=='Casona':
            transform=lambda x,h,y:(8.05+(x-.108*y-7)*.614+.108*(y+14.5),h+.017,y-10.5)
        if g=='Palacio':
            transform=lambda x,h,y:(24.5+(y-14.4)*.6,h+.017,-21-(x-.108*y-10.5)*.54)
        if kind=='06' and 'Semaforos' in path:
            mx=sum(q[0] for q in pts)/len(pts);my=sum(q[2] for q in pts)/len(pts)
            if mx-.108*my>0:
                shift=4 if my>0 else -4
                transform=lambda x,h,y:(x+shift*.108,h+.017,y+shift)
        if kind=='06' and 'Plazoleta_' in path:
            transform=lambda x,h,y:(x+.108*4,h+.017,y+4) if x-.108*y>0 else (x,h+.017,y)
        if kind=='06' and 'Grifo_' in path:
            transform=lambda x,h,y:(x+4.95,h+.017,y-2.38) if abs(x-2.55)<.65 and abs(y+18.14)<.65 else (x,h+.017,y)
        v=[transform(*q) for q in pts]
        for mat,idx in subs:
            k=alias.get(mat,mat)
            if k in ('?','Asphalt'):continue
            for i in range(0,len(idx),3):
                a,b,c=idx[i:i+3]
                t=v[a],v[c],v[b]
                if kind=='01' and t[0][0]>.108*t[0][2]+3:continue
                mallas[g][k].extend(trim(t))
    # Recortar el firme y la pintura heredados solo en el lado de la playa.
    for k,tri in list(mallas['Calzada'].items()):
        result=[]
        for t in tri:
            a=[local(*p) for p in t]
            for f in trim(a,True,[(0,3.5,1)]):
                result.append(tuple(pos(*p) for p in f))
        mallas['Calzada'][k]=result
    # Unir las pistas de 7.5 m con el plano de TerraPrinter al poniente.
    def strip(a,b,y0,y1,w0,w1,k='Asphalt',h=.017):
        quad(k,(a+.108*y0,y0,h),(a+.108*y1,y1,h),(b+.108*w1,w1,h),(b+.108*w0,w0,h))
    global group
    group='Calzada'
    for s in [-1,1]:
        for a,b,w,z in [(3.5,8.5,15,15),(8.5,26,15,15),(26,45,15,19.7)]:
            strip(a,b,0,w*s,0,z*s)
        for a in (10,17,24,31):
            y=lambda x:s*(11.25+max(0,x-26)*.235)
            strip(a,a+2.3,y(a)-.055,y(a)+.055,y(a+2.3)-.055,y(a+2.3)+.055,'PinturaGastada',.026)
        for j in range(6):
            for x in [11.9,14.1]:
                strip(x,x+.14,(7.68+j*1.2)*s,(8.2+j*1.2)*s,(7.68+j*1.2)*s,(8.2+j*1.2)*s,'RoadMarkWhite',.026)
        for j in range(6):
            for d in (19.05,21.1):
                strip(-3.38+j*1.2,-2.85+j*1.2,d*s,(d+.13)*s,d*s,(d+.13)*s,'PinturaGastada',.029)
    group='Veredas'
    for s in (-1,1):
        for a,b,start,end in [(3.5,4,17,15.8),(4,5.4,15.8,15),(5.4,26,15,15),(26,45,15,19.7)]:
            for h0,h1,k in [(0,.18,'CurbYellow'),(.18,.87,'Sidewalk'),(.87,1.12,'BaldosaGris'),(1.12,4.6,'Sidewalk')]:
                strip(a,b,s*(start+h0),s*(start+h1),s*(end+h0),s*(end+h1),k,.167)
            quad('Cantera',pos(a,s*start,.167),pos(b,s*end,.167),pos(b,s*end,0),pos(a,s*start,0),raw=True)
        # Piso de plazoletas hasta el plano de las fachadas.
        strip(3.5,26,19.6*s,(43 if s>0 else -50),19.6*s,(43 if s>0 else -50),'Sidewalk' if s>0 else 'BaldosaArena',.167)
        strip(26,45,19.6*s,(43 if s>0 else -50),24.3*s,(43 if s>0 else -50),'BaldosaGris',.167)
        strip(3.5,3.68,17*s,43*s,17*s,43*s,'CurbYellow',.17)
    group='Bandejon'
    # Cabecera curva de 15 m con bandas en baldosa de 40 cm.
    for i in range(48):
        y=-7.5+15*i/48;z=y+15/48
        tip=lambda t:8.5+3.3*(1-math.sqrt(max(0,1-(t/7.5)**2)))
        a,b=tip(y),tip(z)
        quad('Sidewalk',(a,y,.167),(b,z,.167),(26,z,.167),(26,y,.167))
        quad('CurbYellow',(a,y,.17),(b,z,.17),(b+.18,z,.17),(a+.18,y,.17))
        quad('CurbYellow',(a,y,.17),(b,z,.17),(b,z,.017),(a,y,.017))
    for s in [-1,1]:
        for i in (2.0,6.0):
            plane('BaldosaGris',10.2 if i>5 else 8.91,26,s*i,s*(i+.4),.171)
        plane('CurbYellow',11.8,26,s*7.32,s*7.5,.174)
        quad('CurbYellow',(11.8,s*7.5,.17),(26,s*7.5,.17),(26,s*7.5,.017),(11.8,s*7.5,.017))
        quad('Grass',(26,0,.152),(26,7.5*s,.152),(38,9.45*s,.152),(38,0,.152))
    plane('BaldosaArena',26,38,-1.85,1.85,.17)
    for i in range(36):
        def arc(t,h):return (22+2.28*cos(t*pi/18),5.87*sin(t*pi/18),h)
        add('BaldosaGris',[(22,0,.306),arc(i,.306),arc(i+1,.306)])
        quad('Cantera',arc(i,.167),arc(i,.306),arc(i+1,.306),arc(i+1,.167))
group='Plazas'
def add(k,t):
    mallas[group][k].extend(trim([(x,h,y) for x,y,h in t]))
def quad(k,a,b,c,d,raw=False):
    if raw:a,b,c,d=[(x,y,h) for x,h,y in [a,b,c,d]]
    add(k,[a,b,c]);add(k,[a,c,d])
def plane(k,a,b,c,d,h):quad(k,(a,c,h),(a,d,h),(b,d,h),(b,c,h))
def box(k,x,y,h,w,d,l):
    tt.box(k,x,y,h,w,d,l)
    mallas[group][k].extend(tt.layers.pop(k))
def pole(k,x,y,h,H,r=.055):
    tt.tube(k,(x,h,y),(x,H,y),r,r*.93)
    mallas[group][k].extend(tt.layers.pop(k))
def beam(k,a,b,r):
    x,y,z=[i-j for i,j in zip(b,a)]
    n=math.hypot(x,y,z)
    if not n:return
    x,y,z=x/n,y/n,z/n
    m=math.hypot(x,y)
    u=(y/m,-x/m,0) if m else (1,0,0)
    v=(-x*z/m,-y*z/m,m) if m else (0,1,0)
    def pt(c,t):return tuple(q+r*(i*cos(t*pi/4)+j*sin(t*pi/4)) for q,i,j in zip(c,u,v))
    for i in range(8):quad(k,pt(a,i),pt(b,i),pt(b,i+1),pt(a,i+1))
tt.layers.clear()
work()
for name,parts in mallas.items():
    if name in ('Casona','Palacio','Calzada','Veredas','Bandejon','Mobiliario'):glb(name,parts)
group='Galeria'
box('Marfil',27.7,27,.16,22.4,9.6,8)
box('Marfil',27.7,21.55,4,22.4,1.5,4.2)
for z,w in [(3.91,.22),(4.16,.12),(7.82,.15),(8.04,.25)]:
    box('Blanco',27.7,21,z,22.55,1.19,w)
for i in range(8):
    x=16.5+3.2*i
    box('Marfil',x,21.25,.16,.46,.61,3.9)
    for z,h in [(.16,.45),(2.53,.22),(4.3,1)]:
        box('Blanco',x,21.16 if z<4 else 20.31,z,.58,.68 if z<4 else .4,h)
    if i==7:break
    x+=1.6
    for j in range(16):
        def arch(t):return (x+1.39*cos(t*pi/16),20.94,2.73+1.19*sin(t*pi/16))
        a,b=arch(j),arch(j+1)
        quad('Marfil',a,b,(b[0],20.94,4.03),(a[0],20.94,4.03))
        quad('Marfil',a,b,(b[0],21.52,b[2]),(a[0],21.52,a[2]))
        beam('Blanco',a,b,.085)
    for z,y in [(.18,22.16),(4.33,20.77)]:
        box('Madera',x,y,z,1.66,.13,2.75)
        for s in (-1,1):
            box('Glass',x+s*.367,y-.077,z+.38,.66,.04,2.16)
        box('Blanco',x,y-.05,z+2.76,1.98,.28,.16)
        box('Madera',x,y-.122,z+1.55,1.54,.065,.065)
    for j in range(1,12):
        pole('Blanco',x-1.6+j*3.2/12,20.31,4.27,5.25,.053)
        pole('Blanco',x-1.6+j*3.2/12,20.31,4.35,4.76,.083)
box('Blanco',27.7,20.31,5.22,22.4,.26,.12)
for y in [23.4,26.4,29.4]:
    for z in (1,5):
        box('Blanco',16.43,y,z, .2,1.7,2.45)
        box('Glass',16.31,y,z+.13,.09,1.4,2.16)
        box('Madera',16.23,y,z+.13,.07,.08,2.16)
add('Marfil',[(16.5,20.7,8),(16.5,26.25,11.55),(16.5,31.8,8)])
for y in (20.13,32.37):
    quad('RoofTile',(16.04,y,7.99),(39,y,7.99),(39,26.25,11.6),(16.04,26.25,11.6))
    beam('Trim_Red',(16.04,y,7.99),(16.04,26.25,11.6),.15)
    for j in range(104):
        x=16.1+j*.22
        beam('RoofTile',(x,y,8),(x,26.25,11.6),.055)
group='Jardin'
box('Grass',15,-20.5,.166,14,8,.049)
import random
rng=random.Random(159)
for i in range(85):
    x,y=rng.uniform(8.7,21.3),rng.uniform(-24,-17)
    pts=[(x+cos(j*pi/4)*rng.uniform(.2,.7),y+sin(j*pi/4)*rng.uniform(.12,.46),.218+i*.00003) for j in range(8)]
    for j in range(8):add('Tierra',[pts[j-1],pts[j],(x,y,pts[j][2])])
for x,y in [(16,18.5),(6.7,-22.5)]:
    box('Kiosk',x,y,.17,2.14,1.74,2.46)
    for j in range(31):
        for s in [-1,1]:
            box('Reja',x-1.02+j*.068,y+s*.877,.22,.028,.023,2.09)
            box('Reja',x+s*1.077,y-.81+j*.054,.22,.022,.023,2.09)
    for h in [.19,1.17,2.31]:box('Gabinete',x,y,h,2.24,1.84,.073)
    box('Azul',x,y,2.35,2.36,1.99,.48)
    for j in range(16):box('Rosa' if y<0 or j%2 else 'Azul',x-1.125+.15*j,y,2.13,.151,2.23,.21)
    box('Reja',x,y,2.83,2.42,2.06,.09)
    pole('Acero',x,y,2.9,5.4,.023)
    for j in range(8):
        box('Azul',x+.04+j*.07,y+.065*sin(j*.74),3.42,.075,.052,1.94-.007*j*j)
for x,y in [(4.63,-21.88),(9.2,-.34)]:
    box('Stone',x,y,.167,1.02,.72,.18)
    box('Gabinete',x,y,.347,.85,.55,1.55)
    box('Acero',x,y,1.897,.92,.61,.055)
    for j in range(6):box('Metal_Black',x-.43,y,.54+j*.042,.025,.32,.017)
    for j in range(4):box('Glass',x-.43,y+(j%2-.5)*.2,1.29+j//2*.21,.04,.15,.15)
def rail(x,y,X,Y,n,h):
    for z in [.3,h]:beam('Reja',(x,y,z),(X,Y,z),.036)
    for i in range(n+1):pole('Reja',x+(X-x)*i/n,y+(Y-y)*i/n,.19,h,.037 if i%8==0 else .016)
rail(15,15.44,27.6,15.44,80,1.24)
rail(27.6,15.44,38,17.94,65,1.24)
rail(22,-24.4,22,-17,16,.59)
for x,y in [(9.2,1.55),(9,-2)]:
    pole('Gabinete',x,y,.17,10.67,.105)
    pole('Acero',x,y,.17,.71,.16)
for x,y in [(4.6,-16.6),(10.4,16.3),(15.5,-4)]:
    pole('Acero',x,y,.17,6.4,.074)
    for s in ([-1,1] if y==-4 else [-1]):
        def curve(i):return (x+s*1.76*(1-cos(i*pi/20)),y,6.4+1.63*sin(i*pi/20))
        for i in range(10):beam('Acero',curve(i),curve(i+1),.05)
        box('Acero',x+s*1.94,y,7.98,.77,.33,.125)
        box('Lamp_Glow',x+s*1.94,y,7.95,.69,.28,.04)
for x in (9.8,12.2):pole('Acero',x,16,.167,3.62)
box('Verde',11,16,2.23,3.31,.105,1.34)
box('Acero',12.5,3.8,.17,.68,.68,.017)
for name in ('Galeria','Jardin'):glb(name,mallas[name])

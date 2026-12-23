from pathlib import Path
import struct, math, json, zlib, random
root=Path(__file__).resolve().parents[2]
out=root/'Unreal/MyProject/SourceArt/TerraPrinter'
out.mkdir(parents=True,exist_ok=True)
# Coordenadas OBJ en metros: oeste, altura, norte. Interchange cambia Y por Z y pasa a cm.
palette={
'Suelo':('b0a897',.88),'Buildings':('e1d7c5',.80),'Roads':('48494a',.52),
'Trails':('c3ae93',.86),'Water':('467583',.13),'Rail':('574e46',.55),
'Roofs_grey':('777978',.70),'Roofs_terracotta':('a9573b',.77),'Windows_and_doors':('375366',.18),
'Piers_Paved_areas':('a09689',.83),'Sports_fields':('698357',.94),'Sports_courts':('99654b',.75),
'Swimming_pools':('49adc0',.16),'Monuments':('c6bfa8',.72),'Waterfalls':('abc8cc',.29),
'Bare_rock':('968775',.91),'Ruins':('958875',.88),'Hedges_Trees':('49603d',.91),'Fences_and_walls':('a09888',.79),
'Baldosa':('c4b4a1',.71),'Pasto':('697546',.94),'Pintura':('ede6ce',.58),'Solera':('aaa399',.81),
'Acero':('393f43',.36),'Madera':('8b5e3d',.64),'Luminaria':('fff5db',.23)}
def texture(k,c):
    rng=random.Random(k)
    n=256
    rgb=bytes.fromhex(c)
    def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    grids=[(s,[rng.uniform(-1,1) for _ in range(s*s)]) for s in [4,16,64]]
    b=bytearray()
    for i in range(n):
        b.append(0)
        for j in range(n):
            v=rng.gauss(0,10 if k in ('Roads','Pasto') else 4)
            for s,a in grids:
                y,x=i*s/n,j*s/n
                iy,ix=int(y),int(x)
                dy,dx=y-iy,x-ix
                u=iy*s;w=(iy+1)%s*s;h=(ix+1)%s
                v+=8*((1-dy)*((1-dx)*a[u+ix]+dx*a[u+h])+dy*((1-dx)*a[w+ix]+dx*a[w+h]))
            if k=='Baldosa' and (i%32==0 or j%32==0):v-=47
            if k=='Roofs_terracotta':v+=16*math.sin(j*math.pi/8)-26*(i%16==0)
            if k=='Madera':v+=12*math.sin(i*3.2+math.sin(j*math.pi/64))
            b.extend(max(0,min(255,int(q+v))) for q in rgb)
    return bytes.fromhex('89504e470d0a1a0a')+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b))+chunk(b'IEND',b'')
def export(k,tri):
    if not tri:return
    buf=bytearray();views=[];acc=[]
    def view(b):
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b)))
        buf.extend(b);buf.extend(bytes(-len(buf)%4));return len(views)-1
    def attrib(v):
        m=len(v[0])
        idx=view(b''.join(struct.pack('<'+'f'*m,*a) for a in v))
        acc.append(dict(bufferView=idx,componentType=5126,count=len(v),type='VEC'+str(m),min=list(map(min,zip(*v))),max=list(map(max,zip(*v)))))
        return len(acc)-1
    positions=[];normals=[];uv=[]
    for a,b,c in tri:
        x,y,z=[p-q for p,q in zip(b,a)]
        i,j,l=[p-q for p,q in zip(c,a)]
        N=(y*l-z*j,z*i-x*l,x*j-y*i)
        size=math.hypot(*N)
        if size<1e-8:continue
        normal=tuple(t/size for t in N)
        axis=max(range(3),key=lambda t:abs(N[t]))
        scale=4 if k=='Baldosa' else 3
        for pt in (a,b,c):
            positions.append(pt);normals.append(normal)
            uv.append((pt[2 if axis==0 else 0]/scale,pt[2 if axis==1 else 1]/scale))
    col,rough=palette[k]
    attrs=dict(POSITION=attrib(positions),NORMAL=attrib(normals),TEXCOORD_0=attrib(uv))
    mat=dict(name='M_LS_'+k,doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),roughnessFactor=rough,metallicFactor=.72 if k=='Acero' else 0))
    if k=='Luminaria':mat['emissiveFactor']=[1,.88,.66]
    img=view(texture(k,col))
    name='SM_LS_'+k
    glb=dict(asset=dict(version='2.0',generator='La Serena - TerraPrinter',copyright=credit),
        scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=name,mesh=0)],meshes=[dict(name=name,primitives=[dict(attributes=attrs,material=0)])],
        materials=[mat],textures=[dict(source=0)],images=[dict(name='T_LS_'+k,mimeType='image/png',bufferView=img)],
        buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=acc)
    js=json.dumps(glb).encode();js+=b' '*(-len(js)%4)
    (out/(name+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    print(k,len(positions)//3,flush=True)
v=[None];groups={}
for line in (root/'Assets/LaSerena/Referencias/Detalle.obj').read_text().splitlines():
    if line.startswith('# Made'):credit=line[2:]
    if line.startswith('o '):group=groups.setdefault(line.split()[1],[])
    if line.startswith('v '):v.append(tuple(map(float,line.split()[1:])))
    if line.startswith('f '):group.append(tuple(v[int(i)] for i in line.split()[1:]))
import sys
if __name__=='__main__' and '--avenida' not in sys.argv:
    for name,faces in groups.items():export(name,faces)
# Secciones medidas en la capa vial. Distancias en m. Altura referida al suelo.
from collections import defaultdict
layers=defaultdict(list)
def quad(k,a,b,c,d):
    layers[k].extend([(a,b,c),(a,c,d)])
def box(k,x,z,y,w,d,h):
    a,b=x-w/2,x+w/2
    c,e=z-d/2,z+d/2
    p=[(a,y,c),(a,y,e),(b,y,e),(b,y,c)]
    t=[(i,y+h,j) for i,_,j in p]
    quad(k,*t);quad(k,*p[::-1])
    for i in range(4):quad(k,p[i-1],p[i],t[i],t[i-1])
def tube(k,a,b,r,s):
    from math import sin,cos,pi
    x,y,z=a;X,Y,Z=b
    ang=math.atan2(Z-z,Y-y)
    def ring(i,c,r):
        w=i*math.pi/6
        return (c[0]+r*cos(w),c[1]-r*sin(ang)*sin(w),c[2]+r*cos(ang)*sin(w))
    for i in range(12):
        quad(k,ring(i,a,r),ring(i,b,s),ring(i+1,b,s),ring(i+1,a,r))
def norte(x):return 14.4-.009*(x-50) if x<148 else 13.52+.013*(x-148)
def sur(x):return -14.2+.0066*x
def eje(x):return (norte(x)+sur(x))/2
def banda(k,a,b,l,r,h):
    quad(k,(a,h,l(a)),(a,h,r(a)),(b,h,r(b)),(b,h,l(b)))
for a,b in [(38,141),(155,254),(269,388),(409,432)]:
    for s in [-1,1]:
        lane=sur if s<0 else norte
        left=lambda x:eje(x)+s*1.85
        right=lambda x:lane(x)-s*5.03
        banda('Pasto',a,b,left,right,.105)
        banda('Solera',a,b,right,lambda x:right(x)+s*.24,.13)
        for i in range(a+3,b-2,7):
            banda('Pintura',i,i+2.9,lambda x:lane(x)-.06,lambda x:lane(x)+.06,.063)
        for t in (-1,1):
            banda('Pintura',a,b,lambda x:lane(x)+t*2.48,lambda x:lane(x)+t*2.57,.061)
        for x in (a+1,b-1):
            for j in range(-3,4):
                box('Pintura',x,lane(x)+j*.75,.055,2.1,.36,.011)
    banda('Baldosa',a,b,lambda x:eje(x)-1.85,lambda x:eje(x)+1.85,.128)
    for x in range(a+5,b-2,20):
        z=eje(x)+2.35
        tube('Acero',(x,0,z),(x,6.5,z),.095,.052)
        tube('Acero',(x,0,z),(x,.55,z),.16,.13)
        for t in (-1,1):
            tube('Acero',(x,5.85,z),(x,6.75,z+t*1.5),.045,.037)
            box('Acero',x,z+t*1.62,6.69,.36,.82,.12)
            box('Luminaria',x,z+t*1.62,6.65,.28,.68,.04)
        if x+6<b:
            z=eje(x+4)-2.21
            for t in (-1,1):
                box('Acero',x+4+t*.72,z,.1,.065,.49,.42)
                box('Acero',x+4+t*.72,z-.22,.1,.06,.055,.83)
            for j in range(5):box('Madera',x+4,z-.2+.10*j,.52,1.85,.083,.04)
            for j in range(3):box('Madera',x+4,z-.19,.65+.109*j,1.85,.045,.094)
if __name__=='__main__':
    for k,faces in layers.items():export(k,faces)

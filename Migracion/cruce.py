from empalme import trim,tt
from leer_escena import walk,rgb,root
import math,struct,json,collections,random
from functools import lru_cache
from terraprinter import texture,credit
mallas=collections.defaultdict(lambda:collections.defaultdict(list))
pal={
'WallWhite':'e4dfd2','Trim_White':'f1ecda','WallBeige':'d1b79b','WallRed':'a05243','Trim_Red':'8f3c31','RoofTile':'9a5034','Metal_Black':'252729','Madera':'694635','Glass':'465764','Stone':'918680','Kiosk':'235340','Grass':'627044','CurbYellow':'ceb14d','Asphalt':'525257','Sidewalk':'c0957e','BaldosaArena':'c7ae93','BaldosaGris':'878079','Signal_Red':'ff2706','Signal_Green':'11df86','Signal_Yellow':'ffb106','LenteApagada':'191c1e','Parche':'494846','RoadMarkWhite':'d4ceb7','Lamp_Glow':'ece2c5','PinturaGastada':'bfbba9','Banner_Red':'ac2922','AzulBus':'174668','Laurel':'455935'}
alias={'Jacaranda':'Laurel','Olivo':'Laurel','Molle':'Laurel','Metal':'Metal_Black','Granito':'Stone','Grafito':'Metal_Black','Marfil':'Trim_White','OroViejo':'Laton','MarmolPaseo':'WallWhite','Patina':'Metal_Black','Tierra':'Cantera','Sombra':'Metal_Black','SombraVerde':'Laurel'}
@lru_cache(None)
def tex(k):
    if k in ('RetratoTorre','Mural'):return (root/'Assets/LaSerena/Textures'/(k+'.png')).read_bytes()
    tag={'RoofTile':'Roofs_terracotta','Asphalt':'Roads','BaldosaArena':'Baldosa','Sidewalk':'Baldosa','BaldosaGris':'Baldosa','Grass':'Pasto'}.get(k,k)
    return texture(tag,pal.get(k,rgb.get(k,'95938c')))
def glb(name,batches):
    buf=bytearray();views=[];acc=[];mats=[];images=[];textures=[];prims=[]
    def view(b):
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b)))
        buf.extend(b);buf.extend(bytes(-len(buf)%4));return len(views)-1
    def attrib(v):
        m=len(v[0]);idx=view(b''.join(struct.pack('<'+'f'*m,*a) for a in v))
        acc.append(dict(bufferView=idx,componentType=5126,count=len(v),type='VEC'+str(m),min=list(map(min,zip(*v))),max=list(map(max,zip(*v)))))
        return len(acc)-1
    for k,tri in sorted(batches.items()):
        pos=[];ns=[];uv=[]
        for a,b,c in tri:
            x,y,z=[p-q for p,q in zip(b[:3],a)]
            i,j,l=[p-q for p,q in zip(c[:3],a)]
            N=(y*l-z*j,z*i-x*l,x*j-y*i);size=math.hypot(*N)
            if size<1e-7:continue
            normal=tuple(t/size for t in N)
            axis=max(range(3),key=lambda t:abs(N[t]))
            scale={'RoofTile':4,'Asphalt':6,'BaldosaArena':3.2,'Sidewalk':3.2}.get(k,2.5)
            for pt in (a,b,c):
                pos.append(pt[:3]);ns.append(normal)
                uv.append(pt[3:] if k in ('RetratoTorre','Mural') else (pt[2 if axis==0 else 0]/scale,pt[2 if axis==1 else 1]/scale))
        if not pos:continue
        n=len(mats)
        prims.append(dict(attributes=dict(POSITION=attrib(pos),NORMAL=attrib(ns),TEXCOORD_0=attrib(uv)),material=n))
        m=dict(name='M_'+k,doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=n),roughnessFactor={'Glass':.135,'Acero':.32,'Asphalt':.59,'Metal_Black':.41,'Laton':.35}.get(k,.79),metallicFactor={'Glass':.42,'Acero':.71,'Metal_Black':.58,'Laton':.67}.get(k,0)))
        if k.startswith('Signal_'):m['emissiveFactor']=[1,.023,.006] if k=='Signal_Red' else [.005,.96,.24]
        mats.append(m);images.append(dict(name='T_'+k,mimeType='image/png',bufferView=view(tex(k))));textures.append(dict(source=n))
    name='SM_LS_'+name
    d=dict(asset=dict(version='2.0',generator='La Serena - Balmaceda',copyright=credit),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=name,mesh=0)],meshes=[dict(name=name,primitives=prims)],materials=mats,textures=textures,images=images,buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=acc)
    js=json.dumps(d).encode();js+=b' '*(-len(js)%4)
    (tt.out/(name+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    print(name,len(mats),sum(len(f) for f in batches.values()),flush=True)
def generar():
 for path,points,uv,subs in walk():
    if 'Ramas_y_copa' in path or 'Fondo_urbano' in path:continue
    g={'01':'Calzada','02':'Veredas','04':'Bandejon','06':'Mobiliario'}.get(path[:2],'Esquinas')
    if path.startswith('05'):g={'SE':'Bomberos','NE':'TorreMural','SO':'Casona','NO':'Palacio'}[path.split('/')[1][:2]]
    for mat,indices in subs:
        k=alias.get(mat,mat)
        if k=='?' or k=='Asphalt':continue
        pts=[(x,y+.017,z,*((uv[i][0],1-uv[i][1]) if uv else (0,0))) for i,(x,y,z) in enumerate(points)]
        for j in range(0,len(indices),3):
            a,b,c=indices[j:j+3]
            mallas[g][k].extend(trim((pts[a],pts[c],pts[b])))
if __name__=='__main__':generar()
def quad(k,a,b,c,d,g='Calzada'):
    for tri in [(a,b,c),(a,c,d)]:mallas[g][k].extend(trim(tri))
def p(x,z,h=.017):
    return (x+.108*z,h,z+(.004*x if x>=-5.7 else -.0228+.213*(x+5.7)))
def rect(k,x1,x2,z1,z2,h=.017):
    quad(k,p(x1,z1,h),p(x1,z2,h),p(x2,z2,h),p(x2,z1,h))
for a,b in [(-60,-5.7),(-5.7,60)]:rect('Asphalt',a,b,-11,11)
for s in [-1,1]:
    rect('Asphalt',-3.5,3.5,s*11,s*66)
    for j in range(17,52,6):
        rect('PinturaGastada',-.051,.051,s*j,s*(j+2.1),.023)
        for side in (-1,1):
            z=side*(7.47 if s>0 else 6.3)
            rect('PinturaGastada',s*j,s*(j+2.25),z-.052,z+.052,.023)
    for j in range(6):
        for offset in (-.99,.99):
            rect('RoadMarkWhite',-3.45+j*1.2,-2.91+j*1.2,s*16+offset,s*16+offset+.14,.026)
    for side in [-1,1]:
        for j in range(6):
            for offset in (-1.15,1.15):
                x=s*12.95+offset
                rect('RoadMarkWhite',x,x+.135,side*(4.03+1.2*j),side*(4.59+1.2*j),.025)
    rect('PinturaGastada',s*14.77,s*15.04,-s*4,-s*10.86,.025)
rect('PinturaGastada',-3.32,3.32,-18.3,-18,.025)
# Conexión con el paseo de TerraPrinter y las dos calzadas al poniente.
for s in (-1,1):
    rect('Asphalt',30,46,s*10.98,s*18.5)
if __name__=='__main__':
    for g,parts in mallas.items():glb(g,parts)

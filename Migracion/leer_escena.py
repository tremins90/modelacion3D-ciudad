from pathlib import Path
import re,struct,math,collections
root=Path(__file__).resolve().parents[2]
def field(b,k):return b.split('  '+k+': ',1)[1].split('\n',1)[0]
def ref(b,k):return int(re.search(r'\d+',field(b,k))[0])
def xyz(b,k):return [float(i) for i in re.findall(r': ([^,}]+)',field(b,k))]
def tf(t,p):
    while t:
        _,t,(i,j,k,w),o,s=tr[t]
        a,b,c=[v*u for v,u in zip(p,s)]
        x,y,z=2*(j*c-k*b),2*(k*a-i*c),2*(i*b-j*a)
        p=(o[0]+a+w*x+j*z-k*y,o[1]+b+w*y+k*x-i*z,o[2]+c+w*z+i*y-j*x)
    return -p[0],p[1],p[2]
def path(t):
    n=[]
    while t:
        g,t=tr[t][:2]
        n.append(names[g])
    return '/'.join(n[::-1][1:])
mats={};rgb={}
for p in (root/'Assets/LaSerena/Materials').glob('*.mat'):
    mats[re.search('guid: (.*)',Path(str(p)+'.meta').read_text())[1]]=p.stem
    m=re.search('_BaseColor: {r: (.*?), g: (.*?), b: (.*?),',p.read_text())
    if m:rgb[p.stem]=bytes(min(255,round(255*float(x))) for x in m.groups()).hex()
meshes={};names={};tr={};transforms={};filters={};renderers={}
src=(root/'Assets/Scenes/Balmaceda_Aguirre_Slice.unity').read_text(encoding='utf8')
for data in src.split('--- !u!')[1:]:
    h,b=data.split('\n',1)
    k,id=map(int,h.split(' &'))
    if k==1:names[id]=field(b,'m_Name')
    if k in (4,224):
        g=ref(b,'m_GameObject');transforms[g]=id
        tr[id]=(g,ref(b,'m_Father'),xyz(b,'m_LocalRotation'),xyz(b,'m_LocalPosition'),xyz(b,'m_LocalScale'))
    if k==43:meshes[id]=b
    if k==33:filters[ref(b,'m_GameObject')]=ref(b,'m_Mesh')
    if k==23:renderers[ref(b,'m_GameObject')]=[mats.get(i,'?') for i in re.findall('guid: (.{32})',b.split('m_Materials:')[1].split('m_StaticBatchInfo')[0])]
del src
def walk():
    for g,m in filters.items():
        t=transforms[g];name=path(t)
        if not name.startswith(('01_','02_','03_','04_','05_','06_')) or m not in meshes or not renderers.get(g):continue
        b=meshes[m];num=int(field(b,'m_VertexCount'))
        if not num:continue
        arr=bytes.fromhex(field(b,'_typelessdata'))
        stride=len(arr)//num
        pts=[tf(t,struct.unpack_from('<fff',arr,i*stride)) for i in range(num)]
        if not any(-76<x<54 and -72<z<72 for x,y,z in pts) and not name.startswith(('01','02','03','04')):continue
        uv=[struct.unpack_from('<ff',arr,i*stride+40) for i in range(num)] if stride>=48 else []
        idx=bytes.fromhex(field(b,'m_IndexBuffer').rstrip('y'))
        fmt='H' if field(b,'m_IndexFormat')=='0' else 'I'
        subs=[]
        for material,(offset,n) in zip(renderers[g],re.findall(r'firstByte: (\d+)\s+indexCount: (\d+)',b)):
            subs.append((material,struct.unpack_from('<'+n+fmt,idx,int(offset))))
        yield name,pts,uv,subs
if __name__=='__main__':
 for name,pts,uv,subs in walk():
    print(name,[(round(min(z),1),round(max(z),1)) for z in zip(*pts)],len(pts),','.join(m for m,i in subs))

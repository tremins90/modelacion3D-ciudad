from terraprinter import groups,export,out,palette
import terraprinter as tt
tt.out=out.parent/'Balmaceda'
tt.out.mkdir(exist_ok=True)
# Separar los triángulos que cruzan el límite para mantener intacto el resto.
limits=[(0,-45,-1),(0,39,1),(2,-50,-1),(2,43,1)]
def split(poly,i,edge,s):
    inside=[];outside=[]
    for j,b in enumerate(poly):
        a=poly[j-1];u=(a[i]-edge)*s;v=(b[i]-edge)*s
        if (u>0)!=(v>0):
            p=tuple(x+(y-x)*u/(u-v) for x,y in zip(a,b))
            inside.append(p);outside.append(p)
        (outside if v>0 else inside).append(b)
    return inside,outside
def trim(tri,inner=True,edges=limits):
    def fan(p):
        for j in range(2,len(p)):yield (p[0],p[j-1],p[j])
    for i,e,s in edges:
        if not tri:break
        tri,outer=split(tri,i,e,s)
        if not inner:yield from fan(outer)
    if inner:yield from fan(tri)
if __name__=='__main__':
 for k in ['Buildings','Windows_and_doors','Roofs_grey','Roofs_terracotta','Roads','Trails','Fences_and_walls','Monuments','Piers_Paved_areas']:
    src=groups[k]
    if not any(any(-45<x<39 and -50<z<43 for x,y,z in t) for t in src):continue
    dst=[f for t in src for f in trim(t,False)]
    palette['Ext_'+k]=palette[k]
    export('Ext_'+k,dst)

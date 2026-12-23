from cruce import glb,p,tt,collections,math
from terraprinter import layers,box,tube
layers.clear()
# Cierres laterales en el perímetro del recorte y carpinterías de transición
def bloque(k,x0,x1,y0,y1,z0,z1):
    box(k,(x0+x1)*.5,(z0+z1)*.5,y0,x1-x0,z1-z0,y1-y0)
def cierre(x,a,b,h,n,pisos):
    s=1 if x<0 else -1
    box('WallBeige',x,(a+b)/2,0,.24,b-a,h)
    box('Cantera',x+.13*s,(a+b)/2,0,.075,b-a,.86)
    for i in range(pisos):
        y=1.2+i*3.28
        box('Trim_White',x+.12*s,(a+b)/2,y+2.04,.18,b-a,.18)
        for j in range(n):
            z=a+(j+.5)*(b-a)/n
            box('Madera',x+.14*s,z,y,.14,1.46,1.91)
            box('Glass',x+.208*s,z,y+.08,.028,1.27,1.72)
            box('Trim_White',x+.2*s,z,y-.07,.30,1.65,.14)
            box('Madera',x+.226*s,z,y+.06,.03,.061,1.76)
            box('Madera',x+.226*s,z,y+1.28,.03,1.32,.05)
    box('Trim_Red',x+.115*s,(a+b)/2,h-.23,.35,b-a,.22)
cierre(-45,-3.29,18.26,13.09,7,3)
cierre(-45,-34.8,-26,8.18,3,2)
cierre(39,26.25,39.62,10.18,4,2)
cierre(39,-42.1,-21.4,3.67,6,1)
for a,b,z,h in [(-25,-14,-50,8.12),(-1.1,2.7,-50,5.14),(12.4,26,43,5.15)]:
    box('WallWhite',(a+b)/2,z,0,b-a,.18,h)
    box('Cantera',(a+b)/2,z,.02,b-a,.24,.62)
    for j in range(int((b-a)/2.8)):
        box('Madera',a+1.4+j*2.8,z,1.12,1.46,.23,1.8)
        box('Glass',a+1.4+j*2.8,z,1.23,1.21,.265,1.6)
# Líneas suspendidas con flecha central y soportes
for s in (-1,1):
    for z in [-28,28]:
        pos=p(s*4.15,z,.16)
        tube('Metal_Black',pos,p(s*4.15,z,8.2),.092,.062)
        box('Acero',pos[0],pos[2],7.82,1.65,.08,.088)
        for off in [-.65,0,.65]:
            box('Cantera',pos[0]+off,pos[2],7.91,.078,.079,.15)
    for off in [-.65,0,.65]:
        def cable(j):
            t=j/20
            return p(s*4.15+off,-28+56*t,8.04-3.67*t*(1-t))
        for j in range(20):tube('Metal_Black',cable(j),cable(j+1),.013,.013)
# Bordes y refuerzos de la base del quiosco y el portal.
for x,z in [(6.6,-17.36),(7.8,-17.36),(9,-17.36)]:
    tube('Metal_Black',(x,.03,z),(x,.94,z),.064,.054)
    tube('CurbYellow',(x,.72,z),(x,.81,z),.069,.066)
glb('Remates',layers)

import math, sys
E=(0.58,2.76,1.72); T=(0.58,2.36,31.72)
f=[T[i]-E[i] for i in range(3)]; L=math.sqrt(sum(v*v for v in f)); f=[v/L for v in f]
r=[-0.9999,0,0]
u=[0,0.99991,0.01333]
# orthonormalize
def dot(a,b): return sum(x*y for x,y in zip(a,b))
u=[u[i]-dot(u,f)*f[i] for i in range(3)]; lu=math.sqrt(dot(u,u)); u=[v/lu for v in u]
def proj(p):
    d=[p[i]-E[i] for i in range(3)]
    xc=dot(d,r); yc=dot(d,u); zc=dot(d,f)
    return (720 + (xc/zc)/1.0592*720, 450 - (yc/zc)/0.6622*450)
def ray(px,py,z=None,y=None):
    xn=(px-720)/720*1.0592; yn=(450-py)/450*0.6622
    d=[f[i]+xn*r[i]+yn*u[i] for i in range(3)]
    if z is not None:
        t=(z-E[2])/d[2]
    else:
        t=(y-E[1])/d[1]
    return tuple(round(E[i]+d[i]*t,3) for i in range(3))
if __name__=='__main__':
    pts={
     'wheel center (0.58,2.48,2.72)':(0.58,2.48,2.72),
     'wheel top (0.58,2.693,2.823)':(0.58,2.48+0.235*math.cos(math.radians(28)),2.72+0.235*math.sin(math.radians(28))),
     'wheel bottom':(0.58,2.48-0.235*math.cos(math.radians(28)),2.72-0.235*math.sin(math.radians(28))),
     'wheel left(+x)':(0.58+0.235,2.48,2.72),
     'wheel right(-x)':(0.58-0.235,2.48,2.72),
     'cluster ctr (0.58,2.60,2.97)':(0.58,2.60,2.97),
     'cluster top (0.58,2.69,2.97)':(0.58,2.69,2.97),
     'cluster bottom (0.58,2.51,2.97)':(0.58,2.51,2.97),
     'cluster left(+x)':(0.58+0.225,2.60,2.97),'cluster right(-x)':(0.58-0.225,2.60,2.97),
     'center screen (x=-0.26,y=2.60,z=2.65)':(-0.26,2.60,2.65),
     'stack bottom (-0.28,2.25,2.62)':(-0.28,2.25,2.62),
     'console deck (-0.28,2.14,2.82)':(-0.28,2.14,2.82),
     'dash top rear edge (0.58,2.46,2.50)':(0.58,2.46,2.50),
     'dash top front (0.58,2.48,3.05)':(0.58,2.48,3.05),
     'windshield base ctr (0.58,2.50,3.08)':(0.58,2.50,3.08),
     'header ctr (0.0,3.17,2.72)':(0.0,3.17,2.72),
     'A-pillar L base (1.13,2.52,3.06)':(1.13,2.52,3.06),
     'A-pillar L top (0.98,3.22,2.72)':(0.98,3.22,2.72),
     'A-pillar L mid (1.055,2.87,2.90)':(1.055,2.87,2.90),
     'mirror L (1.45,2.42,2.66)':(1.45,2.42,2.66),
     'door belt L (1.20,2.42,2.2)':(1.20,2.42,2.2),
     'door belt L (1.20,2.42,2.0)':(1.20,2.42,2.0),
     'door belt L (1.20,2.42,1.8)':(1.20,2.42,1.8),
     'door armrest (1.16,2.0,2.05)':(1.16,2.0,2.05),
     'left door mid (1.20,2.2,2.1)':(1.20,2.2,2.1),
     'headliner (0.58,3.24,2.62)':(0.58,3.24,2.62),
     'passenger dash (-0.6,2.46,2.7)':(-0.6,2.46,2.7),
     'right vent (-0.85,2.3,2.72)':(-0.85,2.3,2.72),
     'left vent (1.02,2.36,2.75)':(1.02,2.36,2.75),
     'center vent L (-0.50,2.34,2.66)':(-0.50,2.34,2.66),
     'cup holder (-0.34,2.16,2.86)':(-0.34,2.16,2.86),
     'gear knob (-0.22,2.25,2.86)':(-0.22,2.25,2.86),
    }
    for k,v in pts.items(): print('%-46s -> px=(%6.1f,%6.1f)'%(k,*proj(v)))
    print('ray px(720,900) at z=2.8:',ray(720,900,z=2.8),' at z=2.6:',ray(720,900,z=2.6))
    print('ray px(0,900) at z=2.8:',ray(0,900,z=2.8))
    print('ray px(1440,900) at z=2.8:',ray(1440,900,z=2.8))
    print('ray px(1440,450) at z=2.8:',ray(1440,450,z=2.8))
    print('ray px(0,450) at z=2.8:',ray(0,450,z=2.8))
    print('ray px(0,450) at z=2.3:',ray(0,450,z=2.3))
    print('ray px(0,0) at z=2.7:',ray(0,0,z=2.7))
    print('ray px(1440,0) at z=2.7:',ray(1440,0,z=2.7))

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math

P=Path(__file__).parent
S=4
BLACK=(15,15,15)
GRAY=(135,135,135)
WHITE=(255,255,255)
FONT=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',15*S)
FONT_SM=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',12*S)

def prepare(name,pad=(0,0,0,0)):
    im0=Image.open(P/name).convert('RGB')
    l,t,r,b=pad
    im=Image.new('RGB',((im0.width+l+r)*S,(im0.height+t+b)*S),WHITE)
    im.paste(im0.resize((im0.width*S,im0.height*S),Image.Resampling.LANCZOS),(l*S,t*S))
    return im,ImageDraw.Draw(im),l,t

def line(d,a,b,c=BLACK,w=1):
    d.line((round(a[0]*S),round(a[1]*S),round(b[0]*S),round(b[1]*S)),fill=c,width=w*S)

def dash(d,a,b,c=BLACK,w=1,on=6,off=4):
    L=math.dist(a,b)
    if not L:return
    ux=(b[0]-a[0])/L;uy=(b[1]-a[1])/L
    v=0
    while v<L:
        u=min(v+on,L)
        line(d,(a[0]+ux*v,a[1]+uy*v),(a[0]+ux*u,a[1]+uy*u),c,w)
        v+=on+off

def arc_dashed(d,pts,c=BLACK,w=1):
    for a,b in zip(pts[::2],pts[1::2]):line(d,a,b,c,w)

# Problem 1: original is retained. Draw missing hidden bore and bolt-hole edges.
im,d,ox,oy=prepare('作业4_image1.png')
def p1(x,y):return x+ox,y+oy
# Vertical bore in front: run to the already drawn inner arch, with its
# solid inner-arch line visually retaining priority at each meeting.
for x in (256,350):
    yend=278-math.sqrt(95**2-(x-303)**2)
    dash(d,p1(x,74),p1(x,yend-2),BLACK,1)
# Two mounting holes through the flange. Their outlines in plan are circles;
# the corresponding front-view sides are hidden in the 48-px-thick base.
for x in (69,131,477,539):
    dash(d,p1(x,232),p1(x,276),BLACK,1,on=5,off=4)
# Vertical bore in left-side projection.
for x in (806,900):
    dash(d,p1(x,74),p1(x,181),BLACK,1)
# The arched tunnel's hidden roof in side view; the central section meets
# the bored cylinder and follows its intersection with the tunnel roof.
dash(d,p1(737,183),p1(804,183),BLACK,1)
dash(d,p1(902,183),p1(969,183),BLACK,1)
pts=[]
for i in range(31):
    xx=806+(900-806)*i/30
    ydepth=xx-853
    xcross=math.sqrt(max(0,47**2-ydepth**2))
    yy=278-math.sqrt(max(0,95**2-xcross**2))
    pts.append(p1(xx,yy))
arc_dashed(d,pts,BLACK,1)
im.save(P/'第1题_补齐缺线_可照抄.png')

# Problem 2: the plan supplied in Word is already geometrically complete;
# redraw only its engineering lines, omitting the printed 1–5 leaders.
plan=Image.new('RGB',(320*S,220*S),WHITE)
pd=ImageDraw.Draw(plan)
def q2(x,y):return x-70,y-290
def q2line(a,b,c=BLACK,w=2):line(pd,q2(*a),q2(*b),c,w)
def q2dash(a,b):dash(pd,q2(*a),q2(*b),BLACK,1,7,5)
# Thin chain centre line is laid down first; hidden edges retain priority at crossings.
for ya,yb in [(289,317),(323,349),(355,379),(385,399),(405,417)]:
    q2line((214,ya),(214,yb),BLACK,1)
q2dash((196,320),(196,394))
q2dash((233,320),(233,394))
q2dash((103,394),(326,394))
for a,b in [((103,320),(326,320)),((103,320),(103,469)),((326,320),(326,469)),
            ((103,469),(326,469)),((103,431),(326,431)),((103,449),(326,449))]:
    q2line(a,b,BLACK,2)
plan.save(P/'第2题_俯视图_可照抄.png')

# Problem 3: all dimensions are measured from the Word-embedded image's
# physical width: 3.9166667 in / 644 px = 0.15450 mm/px.
im,d,ox,oy=prepare('作业4_image3.png',(95,55,205,135))
def p3(x,y):return x+ox,y+oy
def text(d,x,y,s,small=False):
    d.text((x*S,y*S),s,font=FONT_SM if small else FONT,fill=BLACK,stroke_width=2,stroke_fill=WHITE)
def arrow(d,tip,ang):
    L=9;w=3
    ux=math.cos(ang);uy=math.sin(ang)
    vx=-uy;vy=ux
    back=(tip[0]-L*ux,tip[1]-L*uy)
    poly=[(tip[0]*S,tip[1]*S),((back[0]+w*vx)*S,(back[1]+w*vy)*S),((back[0]-w*vx)*S,(back[1]-w*vy)*S)]
    d.polygon(poly,fill=BLACK)
def dim_h(xa,xb,y_obj,y_dim,label):
    line(d,p3(xa,y_obj),p3(xa,y_dim-7),BLACK,1)
    line(d,p3(xb,y_obj),p3(xb,y_dim-7),BLACK,1)
    line(d,p3(xa-7,y_dim),p3(xb+7,y_dim),BLACK,1)
    arrow(d,p3(xa,y_dim),0)
    arrow(d,p3(xb,y_dim),math.pi)
    text(d,(xa+xb)/2+ox-24,y_dim+oy-25,label)
def dim_v(ya,yb,x_obj,x_dim,label):
    line(d,p3(x_obj,ya),p3(x_dim-7,ya),BLACK,1)
    line(d,p3(x_obj,yb),p3(x_dim-7,yb),BLACK,1)
    line(d,p3(x_dim,ya-7),p3(x_dim,yb+7),BLACK,1)
    arrow(d,p3(x_dim,ya),math.pi/2)
    arrow(d,p3(x_dim,yb),-math.pi/2)
    text(d,x_dim+ox+8,(ya+yb)/2+oy-10,label)
dim_v(54,164,450,487,'17')
dim_v(164,207,450,531,'7')
dim_h(103,450,521,825,'Φ54')
# Diameter leaders terminate at the indicated circle, leaving the original
# centre lines and all final outlines unobscured.
def leader(a,b,label,tx,ty,small=False):
    line(d,p3(*a),p3(*b),BLACK,1)
    theta=math.atan2(a[1]-b[1],a[0]-b[0])
    arrow(d,p3(*a),theta)
    text(d,tx+ox,ty+oy,label,small)
leader((342,470),(499,388),'Φ24',505,374)
leader((315,485),(499,438),'Φ15',505,423)
leader((420,510),(500,493),'3×Φ8 均布',505,478,True)
leader((155,500),(30,385),'节圆Φ39',4,360,True)
im.save(P/'第3题_量图尺寸标注_可照抄.png')

print('created 3 figures')

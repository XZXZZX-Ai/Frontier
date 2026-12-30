"""Animated analogies for DolphinGemma and molecular structure predictions.

Coordinates and sound patterns are illustrations, not research measurements.
Each shot uses local progress p for its story and elapsed seconds t for motion.
"""
from functools import lru_cache
from math import cos, sin, pi, sqrt, exp
from random import Random

from PIL import Image, ImageDraw, ImageFont, ImageColor


W, H = 1280, 720
TAU = 2*pi
ICE = '#e4fcff'
GOLD = '#ffd456'
AQUA = '#48efd5'
PINK = '#ff8c97'
VIOLET = '#a892ff'
PALETTE = (AQUA, GOLD, PINK, VIOLET)


def ease(a):
    a = min(1., max(0., a))
    return a*a*(3-2*a)


@lru_cache(None)
def rgb(c):
    return ImageColor.getrgb(c)


def blend(a, b, f):
    return tuple(round(x+(y-x)*f) for x, y in zip(a, b))


@lru_cache(None)
def font(size):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',
                              size, index=2)


def label(d, x, y, words, color=ICE, size=32):
    d.text((x, y), words, color, font(size), anchor='mm',
           stroke_width=2, stroke_fill='#071738')


@lru_cache(maxsize=2)
def backdrop(ocean):
    # A low resolution light field, followed by the high-frequency silhouettes.
    img = Image.new('RGB', (160, 90))
    colors = []
    base = rgb('#03162f' if ocean else '#090d23')
    light = rgb('#20c4d8' if ocean else '#313864')
    for j in range(90):
        for k in range(160):
            x, y = k/160, j/90
            if ocean:
                r = exp(-((x-.63+y*.18)**2*3.9+(y+.06)**2*3.25))
                v = (x-.63+y*.21) / (1+y*1.3)
                rays = max(0, sin(v*68+sin(v*119))*sin(v*35))**2
                f = min(1, r*(.77 + .24*rays))
            else:
                f = exp(-((x-.5)**2*7+(y-.42)**2*6))
            colors.append(blend(base, light, f))
    img.putdata(colors)
    img = img.resize((W, H), Image.Resampling.BICUBIC)
    d = ImageDraw.Draw(img, 'RGBA')
    rand = Random(74)
    if ocean:
        for _ in range(115):
            x, y = rand.randrange(W), rand.uniform(-10, 130)
            l = rand.uniform(10, 167)*(1-y/148)
            d.ellipse((x-l, y, x+l, y+rand.uniform(.5, 4)),
                      fill=(135, 255, 247, int((1-y/146)*88)))
        for z, color in enumerate(['#0b5068', '#083354', '#071d36']):
            coast = [(x, 510+38*z+100*sin(pi*x/W)+12*sin(.023*x+z*.4)
                      +13*cos(.06*x-z*.6)+rand.uniform(-5, 5)) for x in range(0, 1290, 11)]
            d.polygon(coast + [(1280, 720), (0, 720)], color)
        for edge in [1, -1]:
            for _ in range(32):
                dis = rand.randrange(238)
                x = (0 if edge == 1 else W) + edge*dis
                y = 638 + rand.randint(-10, 80)
                h = (240-dis)*rand.uniform(.4, 1.38)
                stem = rand.choice(['#0a4860','#0b6670','#0c7f82','#073148'])
                sw = rand.uniform(-18, 32)
                points = [(x+edge*(sw*a+8*sin(6*a)), y-h*a) for a in [j/20 for j in range(21)]]
                d.line(points, stem, 4)
                for j in range(1, 21):
                    u, v = points[j]
                    sign = (-1)**j
                    l = min(45, h/4)*(1-.02*j)
                    d.polygon([(u,v), (u+l*.5*sign,v-l*.2),
                               (u+l*sign, v-l), (u+l*.27*sign,v-l*.6)], stem)
    else:
        # Barely visible laboratory coordinate grid.
        for x in range(0, W, 50):
            for y in range(10, H, 50):
                d.ellipse((x, y, x+2, y+2), (198, 214, 255, 30))
        for x,y,r in [(510, 355, 365),(1140,360,300),(130,110,210)]:
            d.ellipse((x-r, y-r, x+r, y+r), outline=(110,153,213,26), width=2)
    for _ in range(640):
        x, y = rand.randrange(W), rand.randrange(H)
        d.point((x, y), (233,255,250,rand.randrange(38,136)))
    return img


def environment(im, ocean, t):
    im.paste(backdrop(ocean))
    d = ImageDraw.Draw(im, 'RGBA')
    for j in range(57):
        x = (j*401 + 18*sin(t*.6+j) + 5*t) % W
        y = (j*181 - (10+j%15)*t) % H
        r = (2 + j%5) if ocean and j%3 == 0 else 1.5
        col = (189, 254, 251, int(65+34*cos(t+j)))
        if r > 2:
            d.ellipse((x-r, y-r, x+r, y+r), outline=col, width=1)
            d.ellipse((x-r*.65, y-r*.7, x-r*.23, y-r*.3), fill=col)
        else:
            d.ellipse((x-r, y-r, x+r, y+r), fill=col)
    if ocean:
        for j in range(19):
            x, y = (j*61 + t*26) % 1500-150, 152+37*sin(j*7)+13*cos(j+t)
            l, h = 9+j%6, 3+j%2
            d.polygon([(x-l, y), (x+1, y-h), (x+l, y), (x-1,y+h),
                       (x-l,y),(x-1.5*l,y+5),(x-1.5*l,y-5)], (3,50,87,86))


def _path(start, *curves):
    result = [start]
    for xa,ya,xb,yb,x,y in curves:
        xx, yy = result[-1]
        for j in range(1, 15):
            v = j/14
            a,b,c,g = (1-v)**3, 3*v*(1-v)**2, 3*v*v*(1-v), v**3
            result.append((xx*a+xa*b+xb*c+x*g, yy*a+ya*b+yb*c+y*g))
    return result


path = lru_cache(None)(_path)


@lru_cache(None)
def spots():
    rd = Random(6042)
    return [(rd.uniform(-102,92),rd.uniform(-18,18),rd.uniform(.7,2.5)) for _ in range(50)]


def dolphin(d, x, y, scale, t, facing=1, angle=0):
    # Each outline shares the same spinal curve. The peduncle flexes vertically
    # and the near flipper rocks around the shoulder as the animal swims.
    tilt = angle + .045*sin(2.3*t)
    ct, st = cos(tilt), sin(tilt)
    beat = sin(3.5*t)
    def at(u, v):
        v += 43*beat*(max(0, -u-55)/210)**1.65
        return x+scale*facing*(u*ct-v*st), y+scale*(u*st+v*ct)
    def shape(c, start, *curves, width=0):
        pts = [at(u,v) for u,v in path(start,*curves)]
        if width:
            d.line(pts, c, width=round(max(1, scale*width)), joint='curve')
        else:
            d.polygon(pts, c)
    shape('#133154', (69,32),(20,87,75,98,87,104),(78,80,126,66,127,20))
    shape('#22537a', (-175,23),(-234,-17,-257,3,-276,-12),
          (-266,9,-247,25,-228,31),(-226,46,-228,67,-251,87),
          (-196,76,-196,40,-174,34))
    shape('#6cb6cd', (-175,23),(-231,-14,-265,-3,-276,-12),
          (-228,13,-223,-2,-175,23))
    shape('#356995', (-87,-16),(-42,-44,-99,-91,-110,-94),
          (-45,-105,-27,-48,21,-46))
    shape('#a3e5e8', (-110,-94),(-47,-94,-57,-54,12,-45),
          (-27,-49,-52,-103,-110,-94))
    shape('#4682aa', (-210,24),(-118,-3,-52,-74,81,-57),
          (149,-50,154,-14,177,-9),(197,-6,223,-15,227,-3),
          (229,13,182,17,162,31),(23,111,-81,1,-208,37))
    shape('#76b8d2', (-175,21),(-70,-21,106,-93,174,-4),
          (183,12,174,23,156,27),(53,87,-84,-5,-175,21))
    shape('#b7f0ed', (-170,13),(-79,-28,-7,-66,96,-52),
          (145,-41,153,-15,169,-11),(150,-18,134,-41,92,-44),
          (-53,-58,-116,3,-170,13))
    shape('#e8f8ed', (-174,31),(-55,4,47,41,121,15),
          (156,1,214,14,223,2),(209,13,187,15,165,32),
          (67,95,-63,6,-174,31))
    shape('#91d9d7', (-156,30),(-53,9,29,76,131,43),
          (30,92,-67,12,-156,30))
    for u,v,r in spots():
        m,n = at(u,v+u*.00085*u-11)
        r *= scale
        d.ellipse((m-r,n-r,m+r,n+r), '#5596b8' if v>0 else '#8ccad8')
    shape('#13395d',(140,6),(151,19,177,12,223,3),width=2)
    shape('#bce8df', (114,2),(125,-8,132,-6,143,0),
          (134,9,125,13,114,2))
    for u,v,r,c in [(130,1,6,'#08203b'),(131,-1,2.2,ICE)]:
        a,b = at(u,v)
        r *= scale
        d.ellipse((a-r,b-r,a+r,b+r),c)
    # Near flipper.
    end = -19 + 12*cos(t*3.5)
    tip = 104 + 9*sin(t*3.5)
    points = [(56,21),(8,42,-2,90,end,tip),(24,99,86,56,94,32)]
    d.polygon([at(u,v) for u,v in _path(*points)], '#2c547c')
    points = [(57,21),(8,42,-2,90,end,tip),(15,81,26,45,57,21)]
    d.polygon([at(u,v) for u,v in _path(*points)], '#72bad1')


def signal(d, x, y, facing, t, c=AQUA):
    for j in range(3):
        a = (t*.47+j/3) % 1
        r = 18+132*a
        deg = 0 if facing==1 else 180
        d.arc((x-r,y-r,x+r,y+r), deg-43, deg+43,
              (*rgb(c),round(248*sin(a*pi))), 6)


def microphone(d, x, y):
    d.line([(x,-10),(x,y-53)], '#1b435d', 9)
    d.line([(x-2,-10),(x-2,y-53)], '#86a7b7', 2)
    d.rounded_rectangle((x-13,y-69,x+13,y-28),8,'#19365c')
    d.rounded_rectangle((x-35,y-46,x+35,y+84),25,'#173251','#09243b',3)
    d.rounded_rectangle((x-32,y-43,x+30,y+35),15,GOLD)
    d.rounded_rectangle((x-23,y-32,x-9,y+28),6,'#fff3ae')
    for j in range(5):
        d.line((x-18,y+44+j*7,x+18,y+44+j*7),'#809eb0',3)


def trace(d,x,y,w,h,t,phase=0,color=AQUA):
    # Illustrative whistle sweeps.
    for k in range(1,5):
        d.line((x,y+h*k/5,x+w,y+h*k/5),(165,225,245,40),1)
    for k in range(1,11):
        d.line((x+w*k/11,y,x+w*k/11,y+h),(165,225,245,36),1)
    n = int(w/3)
    for j in range(n):
        a = j/n
        u = (a+t*.19+phase)*3
        r = u % 1.
        if r>.82:
            continue
        m = (.48 + .23*cos(r*5) + .17*sin(r*8+int(u)*4))
        v = y+h*m
        z = 3+6*abs(sin(j*69.21))
        xj = x+w*a
        d.line((xj,v-z*2,xj,v+z*2), (*rgb(color),42), 4)
        d.line((xj,v-z,xj,v+z), (*rgb(color),117), 4)
        d.line((xj,v-2,xj,v+2), color, 4)


def wave(d, x, y, idx, radius, t, c):
    for j in range(11):
        a = (j-5)/5
        m = abs(sin((idx+1)*a*3+.9))*cos(a*1.45)*(.89+.11*sin(t*4+j))
        h = radius*(.11+m*.64)
        xj = x+a*radius*.7
        d.line((xj, y-h, xj, y+h), c, 5)


def tokens(d, i, p, t):
    kinds = [1,0,2,1,0,2,1,0,2] if i==3 else [2,0,1,3,2,1,0,2,3]
    selected = ease((p-.56)*4)
    for j, k in enumerate(kinds):
        xx = 180+j*115
        if i==2:
            m = ease((p*1.55-.07*j)*1.65)
            yy = 246+180*m+6*sin(t*1.9+j)
        else:
            m = 1
            yy = 281+5*sin(t*2+j)
            if j==8:
                d.ellipse((xx-51,yy-51,xx+51,yy+51),(10,51,75,187),GOLD,4)
                label(d, xx, yy, '？', GOLD, 43)
                continue
        c = PALETTE[k]
        r = int(12+33*m)
        if m>0:
            d.ellipse((xx-r, yy-r+7, xx+r, yy+r+7), (0,13,30,120))
            d.ellipse((xx-r, yy-r, xx+r, yy+r), (*rgb(c),round(254*m)))
            if m>.5:
                d.arc((xx-r+5,yy-r+5,xx+r-5,yy+r-5),202,306,(255,255,255,130),3)
        if i==2:
            wave(d, xx, 246, k, 56, t, (*rgb(c),int(m*110+135)))
        if m>.1:
            if i == 2 and m>.95:
                text(d,xx,yy-2,str(k+1),'#0f3554',37)
            else:
                wave(d, xx, yy, k, 56-m*21, t,'#0f3554' if m>.57 else c)
    if i==2:
        label(d, 640, 135, '把声音切成小段')
        label(d, 640, 522, '给声音片段编号', GOLD)
    if i==3:
        label(d, 611, 153, '接下来，最可能听到什么？', ICE, 38)
        for j,k in enumerate([0,2,1]):
            xx, yy = 535+j*149, 459
            if k==2:
                xx += (1100-xx)*selected
                yy += (281-yy)*selected + sin(t*2+8)*selected - 100*sin(pi*selected)
            c=rgb(PALETTE[k])
            a = 255 if k==2 else int(255-175*selected)
            d.ellipse((xx-45,yy-45,xx+45,yy+45), (*c,a))
            wave(d,xx,yy,k,35,t,'#0f3554')


def underwater(im, i, p, t):
    environment(im, True, t)
    d = ImageDraw.Draw(im, 'RGBA')
    if i==0:
        for sign, x0, y0, size, off in [(1,334,322,1.08,0),(-1,1135-262*ease(2*p),365,.67,1.5)]:
            y = y0+24*sin(t*1.4+off)
            x = x0+sin(.7*t+off)*22
            dolphin(d, x, y, size, t+off, sign)
            if (p < .44 or p > .74) == (sign>0):
                signal(d,x+217*sign*size,y,sign,t,GOLD if sign==1 else AQUA)
    elif i==1:
        y = 318+16*sin(t*1.65)
        dolphin(d,282,y,.91,t)
        signal(d,482,y,1,t)
        microphone(d,632,292)
        d.line((665,324,759,324), GOLD, 3)
        d.rounded_rectangle((750,206,1191,438),20,'#0a2b45','#4b9caa',3)
        trace(d,771,225,400,191,t)
        label(d,630,429,'水下麦克风',GOLD)
        label(d,964,474,'声音的频率变化')
    elif i in (2,3):
        tokens(d, i, p, t)
    else:
        x = 350+176*(p-.5)
        for k in (0,1):
            y = 228+k*180+18*sin(t*1.5+k*.6)
            dolphin(d,x-k*76,y,.81-k*.13,t+k*.32)
            signal(d,x-k*76+179-k*24,y,1,t+k*.32,GOLD if k==0 else AQUA)
        d.rounded_rectangle((786,171,1158,444),24,'#0b2c4b','#5dacc0',2)
        trace(d,807,194,329,95,t,color=GOLD)
        trace(d,807,317,329,95,t,phase=.25)
        label(d,x,528,'一起游动')
        label(d,975,504,'含义仍待验证',GOLD)


@lru_cache(maxsize=96)
def ball(c, radius):
    """Pre-shaded bead for molecular diagrams, lit from the upper left."""
    r = radius
    pic = Image.new('RGBA',(2*r+1,2*r+1))
    pix = []
    for y in range(-r,r+1):
        for x in range(-r,r+1):
            norm = (x*x+y*y)/(r*r)
            if norm > 1:
                pix.append((0,0,0,0))
                continue
            z = sqrt(1-norm)
            main = .33+.67*max(0,.81*z-.32*x/r-.47*y/r)
            edge = (1-z)**3*.5
            spec = exp(-((x/r+.29)**2+(y/r+.4)**2)*36)
            col = blend((7,16,46),rgb(c),main)
            pix.append((*blend(col,rgb('#ffffff'), min(1, spec*.9+edge)),255))
    pic.putdata(pix)
    return pic


def place(im, x, y, r, c):
    bead = ball(c,r)
    im.paste(bead,(round(x-r),round(y-r)),bead)


def molecule(im, x, y, s, t):
    d = ImageDraw.Draw(im)
    yaw, tilt, roll = .55*sin(t*.58),.52*cos(t*.53),.52*sin(t*.74)
    def project(a,b,z):
        u, h = a*cos(yaw)-z*sin(yaw), z*cos(yaw)+a*sin(yaw)
        v, dep = b*cos(tilt)-h*sin(tilt), h*cos(tilt)+b*sin(tilt)
        return (x+s*(u*cos(roll)-v*sin(roll)),
                y+s*(v*cos(roll)+u*sin(roll)),dep)
    atoms = [(51*cos(j*pi/3), 51*sin(j*pi/3), 0, GOLD) for j in range(6)]
    atoms.extend([(89,-27,22,PINK), (135,-8,38,ICE), (-97,-22,-20,AQUA),
                  (-112,-72,-12,PINK),(-115,-5,-62,ICE), (59,78,7,ICE),
                  (-52,74,19,ICE),(53,-76,17,ICE),(-38,-78,-14,ICE)])
    coords = [project(a,b,z) for a,b,z,c in atoms]
    links = [(k,(k+1)%6) for k in range(6)]+[(0,6),(6,7),(3,8),(8,9),(8,10),
                                              (1,11),(2,12),(5,13),(4,14)]
    for m,n in links:
        d.line([coords[m][:2],coords[n][:2]], '#62769f', max(2,round(s*13)))
        d.line([coords[m][:2],coords[n][:2]], '#c0d8f1', max(1,round(s*7)))
    for k in sorted(range(len(atoms)),key=lambda j:coords[j][2]):
        a,b,dep = coords[k]
        c = atoms[k][3]
        place(im,a,b,round(s*(16 if c==ICE else 23)*(1+.001*dep)),c)


def protein_path():
    """A synthetic folded chain with helical regions and connecting loops."""
    rd = Random(4322)
    samples = []
    colors = [rgb(c) for c in ('#74deff','#55efe4','#2d9ef7','#8f82ff',
                                '#ed86f8','#fd88b2','#b289ff','#52c0fb','#81fff1')]
    for j in range(737):
        a = j/736*TAU
        k = j/736*8
        m = k%1
        # Three-dimensional backbone and helical ribbon across it.
        spin = k*TAU*2.5
        rr = 119+27*sin(3*a+.21)+16*cos(5*a)
        height = ease(m*6)*ease((.92-m)*4) * (32+10*sin(a*3))
        r = rr+height*cos(spin)
        x = 1.12*r*cos(a)
        y = r*sin(a)
        z = 75*sin(3*a)+29*cos(7*a)+height*sin(spin)
        width = 4+height*.24
        dx,dy,dz = -width*sin(a),width*cos(a),width*.5*cos(2*a)
        c = blend(colors[min(7,int(k))],colors[min(8,int(k)+1)],m)
        shade = (.86+.13*sin(spin-.65)+.04*cos(a))*(.85+.0011*z)
        dark = blend((16,14,53),c,shade)
        lit = blend(dark,rgb(ICE),.33)
        jitter = (rd.gauss(0,325),rd.gauss(0,178))
        samples.append((x,y,z,dx,dy,dz,dark,lit,*jitter))
    return samples


BACKBONE = protein_path()


def protein(d, x0, y0, s, t, formation=1., open_view=False):
    ang = .28*sin(t*.61)+.13*t
    tilt, yaw = .46*cos(t*.38),.57*sin(t*.54)
    if open_view:
        tilt, yaw = .16*cos(t*.4),.11*sin(t*.38)
    ct,st,cy,sy,ca,sa = cos(tilt),sin(tilt),cos(yaw),sin(yaw),cos(ang),sin(ang)
    # Rows of the rotation matrix.
    ux,uy,uz = ca*cy+sa*st*sy, -sa*ct, -ca*sy+sa*st*cy
    vx,vy,vz = sa*cy-ca*st*sy, ca*ct, -sa*sy-ca*st*cy
    zx,zy,zz = ct*sy, st, ct*cy
    faces = []
    prev = None
    for j,(x,y,z,dx,dy,dz,c,lit,jx,jy) in enumerate(BACKBONE):
        depth = x*zx+y*zy+z*zz
        size = s*(1+.0007*depth)
        xx = x0+size*(x*ux+y*uy+z*uz)
        yy = y0+size*(x*vx+y*vy+z*vz)
        if formation<1:
            # The scattered points follow coherent but individual paths into
            # place. During the last part of the shot the ribbon resolves.
            m = 1-ease(formation*1.26)
            xx += m*(jx+34*cos(3*t+j))
            yy += m*(jy+28*sin(3*t+2*j))
        if formation<.74:
            r = 3+.008*depth
            d.ellipse((xx-r,yy-r,xx+r,yy+r),lit)
            continue
        f = size*ease((formation-.73)*5.5)
        wx = f*(dx*ux+dy*uy+dz*uz)
        wy = f*(dx*vx+dy*vy+dz*vz)
        curr = ((xx-wx,yy-wy),(xx+wx,yy+wy))
        if prev:
            faces.append((depth, (prev[0],prev[1],curr[1],curr[0]),c,lit))
        prev = curr
    for depth,quad,c,lit in sorted(faces,key=lambda face:face[0]):
        d.polygon(quad, c, outline=c)
        d.line((quad[0],quad[3]),lit, max(1,round(s*1.75)))


def helix(im,x0,y0,t):
    d = ImageDraw.Draw(im)
    layers = []
    last = [None,None]
    for j in range(119):
        u = j/118
        theta = u*TAU*1.54 + t*1.14
        x, y = x0+75*(u-.5), y0+338*(u-.5)
        a, b = 97*cos(theta),-21*cos(theta)
        for k,side in enumerate((1,-1)):
            z = side*sin(theta)
            point = (x+side*a,y+side*b)
            if last[k]:
                c = blend((18,34,73), rgb([AQUA,VIOLET][k]), .7+.3*z)
                layers.append((z, (last[k],point),c,16))
            if j%7==3:
                col = (GOLD,PINK) if (j//7)%2 else (PINK,GOLD)
                layers.append((z*.42, (point,(x,y)),rgb(col[k]),8))
            last[k]=point
    for z, segment, c, width in sorted(layers,key=lambda seg:seg[0]):
        d.line(segment,c,width)
        if width==16:
            d.ellipse((segment[1][0]-8,segment[1][1]-8,segment[1][0]+8,segment[1][1]+8),c)
            d.line([(u-4,v-1) for u,v in segment],blend(c,rgb(ICE),.52),3)


def laboratory(d, t):
    # Three transparent test tubes and a pipette dispensing separate droplets.
    d.rounded_rectangle((676,465,1145,505),12,'#2e4776','#627bb3',3)
    d.rounded_rectangle((686,343,711,477),7,'#536e9f')
    d.rounded_rectangle((1107,343,1132,477),7,'#536e9f')
    for k, col in enumerate([AQUA, GOLD, VIOLET]):
        x = 765+147*k
        d.rounded_rectangle((x-42,251,x+42,454),41,'#244267','#95cde3',3)
        d.rectangle((x-42,240,x+42,305),'#244267')
        for off in [-41,40]:
            d.line((x+off,245,x+off,334),'#95cde3',3)
        d.rounded_rectangle((x-50,236,x+50,251),7,'#83b8d6','#cde6f1',2)
        y = 340+11*cos(t*1.55+k*2)
        d.rounded_rectangle((x-35,y-21,x+35,445),34,(*rgb(col),210))
        d.rectangle((x-35,y-15,x+35,y+34),(*rgb(col),220))
        d.ellipse((x-35,y-22,x+35,y-9),col)
        d.rounded_rectangle((x-31,263,x-22,408),4,(254,255,255,118))
        for j in range(7):
            a = (j*.43+t*.65) % 1
            xx, yy = x+17*cos(j+t), 413-85*a
            r = (j%3+2)*sin(a*pi)
            d.ellipse((xx-r,yy-r,xx+r,yy+r),outline=(255,255,255,165),width=2)
    d.rounded_rectangle((665,360,1157,386),7,'#476193','#9aafd4',3)
    d.line((679,381,1140,381),'#182546',4)
    # Glass pipette.
    x, y = 912, 190+6*cos(t*3.2)
    d.polygon([(x-7,y),(x+6,y),(x+71,y-79),(x+47,y-94)],'#abe4f0')
    d.line((x+15,y-19,x+64,y-101),'#e0f6ff',6)
    d.line((x+49,y-78,x+91,y-143),'#849aba',31)
    d.line((x+60,y-96,x+79,y-128),'#344976',32)
    a = (t*.85)%1
    yy = y+131*a*a
    d.ellipse((x-8,yy-5,x+8,yy+13),GOLD)
    d.polygon([(x-8,yy+3),(x,yy-11),(x+8,yy+3)],GOLD)
    d.ellipse((x-4,yy-2,x,yy+4),ICE)


def structures(im, i, p, t):
    environment(im, False, t)
    d = ImageDraw.Draw(im, 'RGBA')
    if i==0:
        protein(d,394,316,1.03,t)
        molecule(im,902+23*cos(t*.7),312+17*sin(t),1.28,t)
        label(d,390,548,'蛋白质',AQUA)
        label(d,918,548,'小分子',GOLD)
    elif i==1:
        protein(d,244,317,.86,t)
        molecule(im,640,316+16*sin(t*1.64),1.06,t)
        helix(im,1032,318,t)
        for x, words, col in [(244,'蛋白质',AQUA),(640,'小分子',GOLD),(1032,'核酸',VIOLET)]:
            label(d,x,546,words,col)
    elif i==2:
        protein(d,640,323,1.13,t,min(1,p*1.32))
    elif i==3:
        m = ease((p-.09)*1.51)
        x = 430+200*m
        protein(d,x,333,1.22,t,open_view=True)
        r = 100+6*sin(3*t)
        for j in range(18):
            a = t*15+j*20
            d.arc((x-r,333-r,x+r,333+r),a,a+11,(*rgb(GOLD),160),3)
        molecule(im,986+(x-986)*m,318+15*m-60*sin(m*pi),1.07-.41*m,t)
        if p<.35:
            label(d,992,508,'能放进去吗？',GOLD)
    else:
        protein(d,365,317,1.05,t,open_view=True)
        molecule(im,365,317,.53,t)
        laboratory(d,t)
        label(d,364,556,'结构预测',AQUA)
        label(d,912,556,'实验验证',GOLD)


def draw(im, key, i, p, t):
    if key=='dolphin':
        underwater(im,i,p,t)
    elif key=='fold':
        structures(im,i,p,t)
    else:
        raise ValueError(f'Unknown science short {key!r}')


def text(d, x, y, message, c=ICE, size=32):
    d.text((x, y),message,c, font(size),anchor='mm')


def card(d, x, y, w, h, color='#13254a', edge='#455e8c', r=24):
    d.rounded_rectangle((x-3,y+8,x+w+3,y+h+10), r, (2,7,24,106))
    d.rounded_rectangle((x,y,x+w,y+h),r,color,edge,3)


def lock(d, x, y, c=AQUA):
    d.arc((x-12,y-21,x+12,y+8),180,360,c,5)
    d.rounded_rectangle((x-18,y-7,x+18,y+19),6,c)
    d.ellipse((x-4,y-1,x+4,y+7),'#0d2034')
    d.line((x,y+4,x,y+11),'#0d2034',3)

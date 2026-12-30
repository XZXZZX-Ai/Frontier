"""Simulated valley, cyclone forecasts and action planning in a 1280x720 frame."""
from functools import lru_cache
from math import cos, exp, hypot, pi, sin, sqrt, tau
from random import Random

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 720
INK, PAPER, LEMON = "#101c36", "#fff9e5", "#ffda63"


def ramp(x):
    x = max(0.0, min(1.0, x))
    return x*x*(3-2*x)


def blend(a, b, u):
    return tuple(round(v+(w-v)*u) for v, w in zip(a, b))


def oval(d, x, y, w, h, fill):
    d.ellipse((x-w, y-h, x+w, y+h), fill)


def line(d, points, fill, size):
    d.line(points, fill, width=max(1, round(size)), joint="curve")


@lru_cache(maxsize=8)
def font(size):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', size, index=2)


def tag(d, label, color=LEMON, x=1165, y=120):
    w = d.textlength(label, font(33)) + 45
    d.rounded_rectangle((x-w, y-31, x, y+31), 17, INK)
    d.text((x-w/2, y-1), label, color, font(33), anchor='mm')


@lru_cache(maxsize=2)
def sky(canyon):
    """Prepaint the portions of each backdrop that stay in the same place."""
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    if canyon:
        stops = [(0, (56, 33, 75)), (135, (198, 74, 86)),
                 (325, (253, 160, 80)), (440, (255, 224, 159))]
        x, y, radius = 881, 263, 123
    else:
        stops = [(0, (13, 40, 85)), (155, (21, 129, 170)),
                 (301, (113, 212, 214)), (430, (255, 241, 192))]
        x, y, radius = 377, 226, 86
    for (a, c), (b, f) in zip(stops, stops[1:]):
        for row in range(a, b):
            d.line((0, row, W, row), blend(c, f, (row-a)/(b-a)))
    rng = Random(613)
    g = ImageDraw.Draw(im, 'RGBA')
    for _ in range(170):
        u, v = rng.randrange(W), rng.randrange(163)
        r = rng.choice((0, 0, 0, 0, 1))
        oval(g, u, v, r+.4, r+.4, (255, 244, 187, rng.randrange(45, 216)))
    for i in range(9, 0, -1):
        r = radius + (i*i)*1.8
        oval(g, x, y, r, r, (255, 231, 136, 13))
    oval(d, x, y, radius, radius, '#ffe69b' if canyon else '#fffad5')
    if canyon:
        for j in range(5):
            yy = y+25+j*16
            d.rectangle((x-radius, yy, x+radius, yy+j+2), (252, 150+4*j, 81))
    return im


def clouds(d, shift, desert=False):
    for i, (x, y, s) in enumerate([(50, 140, .8), (1350, 176, .65),
                                    (203, 258, .55), (997, 232, .52),
                                    (664, 300, .38), (75, 323, .5)]):
        x = ((x + shift*(1.1+.15*sin(i*5)) + 370) % 2020)-370
        color = '#ffa577' if desert else '#fff2c6'
        shadow = '#eb7465' if desert else '#b3e3dc'
        if desert:
            s *= .83
        def a(h, k):
            return x+h*s, y+k*s*(.31 if desert else 1)
        for dx, dy, r in [(-178, -14, 20), (-148, -13, 38), (-85, -29, 64),
                          (-42, -66, 48), (4, -37, 60), (65, -31, 30),
                          (81, -23, 36), (127, -15, 18)]:
            u, v = a(dx, dy)
            oval(d, u, v, s*r, s*r*(.31 if desert else 1), color)
        d.polygon([a(-253, 1), a(-93, -31), a(213, -15), a(40, -3),
                   a(136, 6), a(-94, 14)], color)
        d.polygon([a(-244, 4), a(-123, -12), a(-96, -40), a(-29, -48),
                   a(-53, -34), a(37, -39), a(2, -23), a(129, -24),
                   a(70, -14), a(221, -3), a(19, 12), a(-125, 10)], shadow)
        d.polygon([a(-330, -22), a(-241, -29), a(-183, -23)], color)


def birds(d, t, shift):
    for j in range(9):
        x = 288 + (t*20 % 1120) + shift*.5 + j*32
        y = 186 + 9*abs(4-j) + 6*sin(j*9 + t) - .035*x
        size = 9-.65*j
        flap = sin(t*5+j*.9)*.78
        line(d, [(x-size, y-size*flap), (x, y), (x+size, y-size*flap)], '#264361', 2)


def pine(d, x, y, h, col, light):
    if -h/2 < x < W+h/2:
        pts = [(0, 0), (-.19, .45), (-.1, .41), (-.26, .72),
               (-.15, .68), (-.33, 1), (0,.96), (.29, 1), (.14,.68),
               (.24, .72), (.09, .4), (.17, .45)]
        d.polygon([(x+a*h, y+h*(b-1)) for a, b in pts], col)
        d.polygon([(x+a*h, y+h*(b-1)) for a, b in pts[:7]], light)


def mountains(d, yaw, t):
    for i in range(-3, 9):
        x = 33+273*i+yaw*.45
        y = 230+55*sin(i*9+2)
        if x < -420 or x > W+420:
            continue
        def a(u, v):
            return x+u, y+v
        d.polygon([a(-330, 274), a(-129, 111), a(-93, 97), a(-29, 21),
                   a(-23, 34), a(0,0), a(72,73), a(107,88), a(283,260),
                   (x+283,480), (x-330,480)], '#599cba')
        d.polygon([a(-222, 203), a(-93, 97), a(-32, 36), a(0,0),
                   a(-32,80), a(-21,74), a(-67,142)], '#90cbcf')
        d.polygon([a(-102, 102), a(-29, 21), a(-23,34), a(0,0),
                   a(71,73), a(34,61), a(18,33), a(15,50), a(-4,24),
                   a(-55,98), a(-55,69)], '#e0f1df')
    for level, (fg, light) in enumerate([('#397f9b','#589da8'),
                                        ('#205d79','#286e7f'), ('#123949','#195463')]):
        pts = []
        for i in range(-39, 83):
            x = i*29 + yaw*(.53+level*.13)
            if not -180 < x < W+180:
                continue
            y = 338 + level*45 + 35*sin(i*.17 + 3*level) + 8*cos(i*2.43)
            if level == 2:
                y += 48 - .00034*(x-640)**2
            pts.append((x, y))
            h = (level+1)*(12+6*cos(i*7))
            pine(d, x, y+7, h, fg, light)
            pine(d, x+11, y+7, h*1.27, fg, light)
        if pts:
            d.polygon([*pts, (W, 590), (0,590)], fg)
    # Sunlit lake behind the ridge.
    d.polygon([(254,408), (994,408), (1039,518), (174,518)], '#52bec0')
    for i in range(38):
        x = 279 + (i*101 % 674) + 7*sin(t+i)
        y = 413 + i%7*6
        d.line((x, y, x+13+i%9*4,y), '#b1e4cc', 2)


def meadow(d, yaw, zoom, branch):
    # Distant green bank and a fork in the road, with two vanishing points.
    d.polygon([(0,403), (237,441), (455,454), (745,441), (1030,421),
               (1280,442), (1280,H), (0,H)], '#52a875')
    d.polygon([(0,414), (226,449), (432,468), (675,475), (1280,441),
               (1280,H), (0,H)], '#8bb95b')
    d.polygon([(0,560), (350,486), (632,499), (1105,447), (1280,475),
               (1280,H), (0,H)], '#419367')
    d.polygon([(0,540), (458,527), (1083,499), (1280,496),
               (1280,H), (0,H)], '#297566')
    for side in (-1, 1):
        path = []
        for j in range(25):
            z = j/24
            x = 640 + yaw*(1-z) + (side*270+branch*156)*(1-ramp(z*1.72)) + 46*sin(z*9)
            w = (3+205*(z**1.57)) * (1+.06*zoom)
            path.append((x, 445+z*283, w))
        d.polygon([(x-w,y) for x,y,w in path]+[(x+w,y) for x,y,w in path[::-1]], '#e6be74')
        for j in range(0,len(path)-1,3):
            x,y,w = path[j]
            line(d, [(x+w,y),(x+.76*w, y+9), (x+.51*w, y+10)], '#b48359', 4)
    rng = Random(928)
    for i in range(168):
        z = (rng.random()+zoom*.22) % 1
        x = (680 + rng.uniform(-910,910)*(.85+.58*z) + yaw*(1+z*1.3))%1360-40
        y = 455+z*242
        if 265-166*z < x < 1010+175*z and z < .3 or abs(640-x)<195*z:
            continue
        a = (7+z*z*28)
        d.polygon([(x-a,y), (x-a*.42,y-a*.6), (x, y-a*.22),
                   (x+a*.51,y-a*.76), (x+a*.39, y-a*.21), (x+a*1.4,y-a*.31),
                   (x+1.07*a,y+a*.08)], '#16555a' if i%3 else '#95bb54')
        if i%4 == 0:
            oval(d, x+a*.55, y-a*.83, a*.19, a*.17, LEMON)


def amber_tree(d, x, y, s, t, wind):
    # All branches (including the trunk) taper, and leaves move in the wind.
    if x < -370*s or x > W+280*s:
        return
    def a(u, v):
        return (x+s*u, y+s*v)
    def shape(pts, color):
        d.polygon([a(u,v) for u,v in pts], color)
    oval(d, x+48*s, y+3*s, 149*s, 11*s, '#28604e')
    shape([(-77,4), (-37,-13), (-16,-49), (-21,-108), (-71,-151),
           (-101,-188), (-95,-190), (-54,-157), (-19,-145), (-39,-237),
           (-24,-260), (5,-181), (21,-154), (79,-202), (80,-187),
           (34,-122), (14,-95), (18,-40), (43,-13), (80,6), (15,0),
           (-6,9), (-28,0)], '#452e39')
    shape([(-77,4), (-37,-13), (-16,-49), (-21,-108), (-71,-151),
           (-45,-140), (-5,-105), (-10,-63), (-4,-48), (-26,-10)], '#b36b39')
    shape([(1,-8), (9,-58), (15,-46), (18,-21), (55,0), (17,-8)], '#755034')
    for u, v, k in [(-84,-192,-1), (9,-180,1), (57,-160,1), (-24,-168,-1)]:
        line(d, [a(u,v),a(u+k*45,v-9),a(u+k*79,v-52)], '#472f3b',8*s)
        line(d, [a(u+k*39,v-8),a(u+k*39,v-51)], '#472f3b',5*s)
    rng = Random(161)
    crowns = [(-108,-229,70),(-53,-268,71), (29,-267,83), (106,-237,62),
              (146,-203,42),(-150,-189,65),(-40,-214,88),(59,-186,65)]
    for j, (u,v,r) in enumerate(crowns):
        u += 4*sin(t*1.4+j)
        v += 1.5*cos(t*1.9+j)
        for h, c in enumerate(('#bc4926', '#e8781e', '#ffb625','#ffda4b')):
            radius = r*(1-h*.16)
            nx, ny = a(u-h*7, v-h*.21*r)
            oval(d,nx,ny,s*radius*1.14,s*radius*.79,c)
            for k in range(8):
                angle = tau*k/8
                xx = nx+s*radius*cos(angle)*.99
                yy = ny+s*radius*sin(angle)*.69
                rr = s*radius*rng.uniform(.2,.47)
                oval(d,xx,yy,rr,rr*.75,c)
        for k in range(13):
            xx,yy = a(rng.uniform(-r,r)+u,rng.uniform(-r*.89,r*.43)+v)
            q = rng.uniform(2,7)*s
            d.polygon([(xx-q,yy),(xx,yy-.84*q),(xx+q*1.5,yy),(xx,yy+q*.65)], '#fff083')
    # Red scarf landmark.
    for j in (1,0):
        strip = []
        for k in range(19):
            q = k/18
            u = -9 + (117+57*j+wind*23)*q
            v = -86+q*(33-55*j) + 9*sin(q*9-t*4)*q + 8*sin(q*5-t*2)
            strip.append((u,v))
        shape(strip+[(u,v+12+6*j) for u,v in strip[::-1]], '#e73326' if j else '#991e2c')
    shape([(-23,-97),(23,-93),(19,-74),(-19,-77)], '#fb4121')
    line(d,[a(-17,-92),a(20,-87)],'#ff8961',3*s)
    for j in range(20):
        u = (j*735+t*56)%451-174
        v = -207+(j*103+t*31)%217
        f = 6*cos(t*4+j)
        shape([(u-6,v),(u,v-f),(u+10,v-3),(u,v+2)], '#ffb023' if j%2 else '#fff07f')


def valley(im, t, yaw, zoom, branch=0, gravity=0):
    im.paste(sky(False))
    d = ImageDraw.Draw(im)
    clouds(d, t*4+yaw*.2)
    birds(d, t, yaw)
    mountains(d, yaw, t)
    meadow(d, yaw, zoom, branch)
    for j, side in enumerate((-1,1)):
        for k in range(5):
            z = (k/5 + zoom*.22)%1
            x = 640+side*(342+z*470)+yaw*(1.25+z*.7)+21*sin(k*9+j)
            y = 431+z*144
            pine(d, x, y, 89+z*278, '#123a46' if z>.4 else '#245661',
                 '#1a5762' if z>.4 else '#38826e')
    amber_tree(d, 701+zoom*183+yaw, 446+zoom*82, .48+.61*zoom, t, branch)
    # A simple impossibility: stones fall upwards, against their own shadows.
    for j,(x,y,r) in enumerate([(264,544,63), (205,563,27), (399,512,37)]):
        x += 1.25*yaw
        h = gravity*(221+j*29)
        oval(d,x+8,y+3,r*.95,r*.17,'#154854')
        y -= h
        if h>10:
            line(d,[(x-r*.39,y+14),(x-r*.39,y+13+h*.31)],PAPER,3)
            line(d,[(x+r*.32,y+19),(x+r*.32,y+19+h*.55)],PAPER,2)
        d.polygon([(x-r,y),(x-.76*r,y-r*.71),(x+.28*r,y-r),
                   (x+.92*r,y-.39*r),(x+r,y)],'#2c3d54')
        d.polygon([(x-r,y),(x-.76*r,y-r*.71),(x+.28*r,y-r),(x,y-r*.47)],'#759196')
        d.polygon([(x,y-r*.47),(x+.28*r,y-r),(x+.92*r,y-.39*r),(x+r,y)],'#526577')


def glitch(im, t, power):
    if power < .01:
        return
    for j in range(8):
        y = (j*159 + int(14*t)*53)%394+140
        offset = int(power*(33+7*j))*(-1)**j
        im.paste(im.crop((0,y,W,y+13+j%3*12)), (offset,y))


def genie(im, i, p, t):
    if i == 0:
        valley(im, t, 34*sin(p*pi), .2+.8*ramp(p))
    elif i == 1:
        turn = sin(p*tau)
        valley(im, t, turn*234, .82+.18*cos(p*tau), turn)
        rain=ramp((p-.40)/.35)
        d = ImageDraw.Draw(im, 'RGBA')
        if rain:
            d.rectangle((0,0,W,H),(3,21,49,int(115*rain)))
            for j in range(265):
                x=(j*97-216*t)%1320
                y=(j*311+812*t)%740-20
                d.line((x,y,x-5,y+19),(222,244,255,int(rain*148)),2)
            d.rounded_rectangle((510,98,770,166),30,INK)
            d.text((640,129),'来一场雨',PAPER,font(36),anchor='mm')
        for k in (1,-1):
            active = turn*k>.01
            x,y = 640-60*k,501 + 6*active
            d.rounded_rectangle((x-48,y-43,x+48,y+50),17,INK,outline=PAPER,width=2)
            d.rounded_rectangle((x-46,y-43,x+46,y+41),15,LEMON if active else '#1c3453')
            line(d,[(x+11*k,y-17),(x-9*k,y),(x+11*k,y+17)], INK if active else PAPER, 8)
    elif i == 2:
        im.paste(sky(False))
        # The next frame resolves from right to left as the camera passes the tree.
        im.paste('#11233d', (0,0,W,H))
        d = ImageDraw.Draw(im)
        d.line((117,322,1163,322),'#386382',5)
        for k in range(3):
            show = ramp((p-k*.31)/.18)
            x = 232+408*k
            d.rounded_rectangle((x-190,188,x+190,456),16, '#1f3850',outline='#3f6377', width=2)
            if show <= 0:
                continue
            s = .68+k*.22+.12*show
            frame = Image.new("RGB", (W,H))
            valley(frame,t,120-k*260-44*show,s)
            w = round(367*show)
            if w>0:
                im.paste(frame.crop((115,44,1165,654)).resize((368,215),Image.Resampling.BILINEAR)
                         .crop((0,0,w,215)), (x-184,214))
            for side in (-1,1):
                for j in range(10):
                    a, b = x-167+j*36, 318+side*120
                    d.rounded_rectangle((a,b,a+13,b+7),2,'#80a1b5')
            if k == min(2,int(p/.31)):
                d.rounded_rectangle((x-190,188,x+190,456),16,outline=LEMON,width=5)
            d.text((x,511),['刚才','现在','下一帧'][k],PAPER,font(34),anchor='mm')
    elif i == 3:
        rot = ramp(p/.39)-ramp((p-.55)/.40)
        valley(im,t,-1185*rot,1)
    elif i == 4:
        power = ramp((p-.27)/.25)*(1-ramp((p-.72)/.18))
        valley(im,t,0,1-.10*ramp(p),gravity=power)
        glitch(im,t,ramp((p-.64)/.08)*(1-ramp((p-.76)/.09)))


def draw(im, key, i, p, t):
    if key == 'genie':
        genie(im,i,p,t)
    elif key == 'weather':
        weather(im,i,p,t)
    elif key == 'predict':
        predict(im,i,p,t)
    else:
        raise ValueError(f"Unknown short: {key}")


@lru_cache(maxsize=1)
def ocean():
    """An invented coast, not a chart of any real storm or place."""
    im = Image.new("RGB", (W,H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        col = blend((12,28,67), (18,92,121), sin(pi*y/H))
        d.line((0,y,W,y),col)
    rng = Random(285)
    # Sea-floor contours, continental shelf, coast, land.
    coast = [(264,0),(289,64),(442,79),(522,139),(414,160),(425,219),
             (381,240),(302,259),(292,301),(328,340),(309,383),
             (228,422),(216,484),(130,540),(177,629),(81,720)]
    points = []
    for (x,y),(u,v) in zip(coast,coast[1:]):
        for j in range(14):
            points.append((x+(u-x)*j/14+rng.uniform(-10,10),
                           y+(v-y)*j/14+rng.uniform(-8,8)))
    for z,c in ((66,'#116078'),(46,'#13758a'),(31,'#17838b'),(4,'#6cc6a2'),
                (0,'#216f69'),(-21,'#1d575f'),(-87,'#213f5a')):
        d.polygon([(0,0),*((x+z,y) for x,y in points),(0,H)], c)
    for j in range(33):
        x,y = (j*16+411+18*sin(j*3), 155+56*cos(j*.1)-j*3+14*sin(2*j))
        r = 3+j%5*2
        oval(d,x,y,r,r*.55,'#76b59b')
        oval(d,x,y,r*.76,r*.45,'#256968')
    for i in range(15):
        x,y = 376+18*sin(i*3)-i*3,419+i*17
        r = 2+11*sin(i)**2
        oval(d,x,y,r*.73,r,'#76b59b')
        oval(d,x,y,r*.55,r*.78,'#256968')
    g = ImageDraw.Draw(im, 'RGBA')
    for x in range(15,W,68):
        g.line((x,0,x,H),(106,210,214,44),1)
    for y in range(0,H,68):
        g.line((0,y,W,y),(106,210,214,44),1)
    for _ in range(95):
        x,y = rng.choice(points)
        x -= rng.uniform(4,100)
        oval(d,x,y,1,1,LEMON)
    return im


@lru_cache(maxsize=3)
def spiral(size):
    rng = Random(52)
    storm = Image.new("RGBA", (560,560), (209,238,252,0))
    g = ImageDraw.Draw(storm)
    # Per-arm turbulence, a dense cloud wall, and a clear eye.
    for k in range(6):
        for j in range(1450):
            u = rng.random()
            r = 21+226*u**1.34
            a = 4.5*u+k*pi/3+rng.gauss(0,.06+.14*u)
            x,y = 280+r*cos(a),280+r*sin(a)
            b = 1+rng.uniform(1,14)*(1-u*.5)
            val = rng.random()
            col = blend((104,173,206,55),(255,255,255,255),val)
            oval(g,x,y,b,b*.77,(*col[:3],int(col[3]*(1-u**1.25))))
    for j in range(1300):
        r = 17+44*rng.random()
        a = rng.random()*tau
        b = rng.uniform(2,7)
        x,y = 280+r*cos(a),280+r*sin(a)
        v = rng.randint(190,255)
        oval(g,x,y,b,b,(v,239,252,240))
    return storm.filter(ImageFilter.GaussianBlur(1.6)).resize((size,size),Image.Resampling.LANCZOS)


def chart_tracks(im, x0, y0, how_far, split, update=0):
    rng = Random(15)
    d = ImageDraw.Draw(im,'RGBA')
    for j in range(50):
        side = 1 if j%2 else -1
        width = rng.uniform(.75,1.09)
        variation = rng.uniform(-.85,.85)
        bias = rng.uniform(-.71,.71)
        points = []
        for k in range(52):
            q = k/51*how_far
            x = x0 - 532*q*width
            drift = (sin(6*q)*32 + bias*37)*q
            scatter = variation*213*q**1.15
            alternate = side*144*ramp((q-.3)/.63)+scatter*.22
            dy = (1-split)*scatter+split*alternate
            y = y0 - 51*q + drift + (1-update)*dy-update*(132*q+19*sin(q*4))
            points.append((x,y))
        color = ((255,161,83,145) if side>0 and split>.2 else (107,243,242,155))
        if j%5==0:
            color = (254,255,247,218)
        line(d,points,color,2)
        oval(d,*points[-1],3,3,color)


def weather(im,i,p,t):
    im.paste(ocean())
    d = ImageDraw.Draw(im)
    x,y = 910,354
    size = 136
    if i == 0:
        x,y = 777-p*119,341-13*p
        size = int(595-98*p)
        # Scale a single cloud rather than generating a fresh texture at each zoom.
        s = spiral(595).resize((size,size),Image.Resampling.BILINEAR)
    else:
        if i==1:
            x,y = 1075-165*ramp(p),440-86*ramp(p)
            for k,(u,v,txt,c) in enumerate([(570,238,'气压','#85eaff'),(590,453,'海温','#ffab55')]):
                for j in range(4):
                    a = 61+32*j+7*sin(2*t)
                    b = a*.55
                    d.ellipse((u-a,v-b,u+a,v+b),outline=c,width=2)
                d.text((u,v),txt,c,font(35),anchor='mm',stroke_width=3,stroke_fill=INK)
        if i in (2,3,4):
            recent = ramp((p-.22)/.55) if i==4 else 0
            if i==4:
                x -= 161*recent
                y -= 45*recent
            chart_tracks(im,x,y,ramp(p/.76) if i==2 else (.12+.88*ramp(p/.85) if i==3 else 1),
                         int(i>=3),.71*recent)
        # Existing observations end at the storm's current position.
        for j in range(42):
            q = j/40
            u,v = x+322*q, y+112*q+21*q*q+9*sin(q*3.5)
            oval(d,u,v,7 if j%6==0 else 2,7 if j%6==0 else 2,LEMON)
        s = spiral(size)
    if i==0:
        for r in range(135,300,74):
            d.ellipse((x-r,y-r,x+r,y+r),outline='#70b8c8',width=2)
    s = s.rotate(18*t,resample=Image.Resampling.BILINEAR)
    im.paste(s,(round(x-size/2),round(y-size/2)),s)
    if i>0:
        oval(d,x,y,9,9,LEMON)
        oval(d,x,y,5,5,INK)
    tag(d,['气旋示意','历史轨迹 · 示意','部分路径 · 示意','路径分岔 · 示意','新观测 · 示意'][i])


@lru_cache(maxsize=1)
def lab():
    im = Image.new("RGB",(W,H))
    d = ImageDraw.Draw(im)
    for j in range(525):
        d.line((0,j,W,j),blend((12,24,55),(42,100,129), j/524))
    for i in range(29):
        x = i*49-13
        for j in range(1,11):
            y = 49*j
            d.line((x-3,y,x+3,y),'#4287a1')
            d.line((x,y-3,x,y+3),'#4287a1')
    d.rectangle((0,507,W,H),'#214167')
    for i in range(-11,12):
        d.line((640+94*i,508,640+181*i,H),'#34657b',2)
    for j in (515,529,550,581,637):
        d.line((0,j,W,j),'#34657b',2)
    d.line((0,507,W,507),'#5cb0bc',3)
    return im


def arm(d,x,y):
    """Solve the elbow position from a two-link arm and wrist target."""
    wrist = x,y-89
    a,b = 227,420
    u,v = wrist[0]-a,wrist[1]-b
    length = hypot(u,v)
    h = sqrt(max(0,306**2-(length*.5)**2))
    elbow = a+u*.5+v/length*h, b+v*.5-u/length*h
    joints = [(a,b),elbow,wrist]
    for k in (0,1):
        pair = joints[k:k+2]
        line(d,pair,'#0a223d',83)
        line(d,pair,'#89aacd',72)
        line(d,[(m,n-8) for m,n in pair],'#f8f5e2',54)
        line(d,[(m,n-24) for m,n in pair],'#ffffff',6)
    line(d,[wrist,(x,y-45)],INK,43)
    d.rounded_rectangle((x-33,y-67,x+33,y-29),9,'#f5ae35')
    line(d,[(x+14,y-42),(x+14,y-22),(x+34,y-19),(x+34,y+6)],INK,18)
    line(d,[(x+14,y-42),(x+14,y-22),(x+34,y-19),(x+34,y+6)],PAPER,10)
    for k,(m,n) in enumerate(joints):
        for r,color in [(53,INK),(46,'#f4b039'),(37,'#fcdc69'),(27,'#243457'),(18,'#426481'),(6,'#b6deef')]:
            radius = r*(1 if k<2 else .71)
            oval(d,m,n,radius,radius,color)
    oval(d,a,519,123,14,'#10223a')
    d.polygon([(132,515),(149,477),(180,439),(276,439),(302,480),(319,515)],'#adc4d3')
    d.rounded_rectangle((119,484,332,518),9,INK)
    d.rounded_rectangle((133,494,222,502),4,'#7debd2')


def cube(d,x,y,ghost=False):

    front = [(x-55,y-37),(x+23,y-37),(x+23,y+39),(x-55,y+39)]
    top = [(x-55,y-37),(x-21,y-58),(x+55,y-58),(x+23,y-37)]
    side = [(x+23,y-37),(x+55,y-58),(x+55,y+18),(x+23,y+39)]
    if ghost:
        for e in (front,top,side):
            d.line(e+e[:1],LEMON,3)
        return
    oval(d,x,y+36,76,10,'#132c4e')
    d.polygon(top,'#ffac94')
    d.polygon(side,'#bb2837')
    d.polygon(front,'#fc4945')
    d.rounded_rectangle((x-32,y-15,x,y+17),6,'#9f1b32')
    oval(d,x-16,y+1,8,8,PAPER)


def predict(im,i,p,t):
    im.paste(lab())
    d = ImageDraw.Draw(im)
    x,y = 555,468
    tx,ty = 484,337
    if i==0:
        tx = 470+117*ramp(p)
        ty = 258+136*ramp(p)
        x = 711
        cube(d,988,y,True)
    elif i==1:
        q = (2*p)%1
        x = 555+284*ramp(q/.77)
        tx,ty = x-95,455-182*ramp((q-.77)/.21)
        for k in range(3):
            u = 555+96*k
            if u < x-47:
                d.rectangle((u-41,435,u+27,503),outline='#58b6bf',width=2)
        if q>.81:
            tx -= 250*ramp((q-.81)/.19)
    elif i==2:
        tx,ty = 465,456
    elif i==3:
        cube(d,981,y,True)
        d.text((985,549),'目标',LEMON,font(33),anchor='mm')
        for j,(ex,ey) in enumerate([(828,233),(997,316),(980,447)]):
            col = LEMON if j==2 and p>.59 else '#7cc9da'
            show = ramp((p-.09*j)/.39)
            for n in range(int(39*show)):
                q = n/38
                u,v = x+(ex-x)*q, 413+(ey-413)*q-(61 if j<2 else 31)*sin(q*pi)
                oval(d,u,v,4,4,col)
            if show >= 1:
                oval(d,ex,ey,13,13,col)
                oval(d,ex,ey,7,7,INK)
        tx,ty = 426+35*ramp(p),430
    else:
        cube(d,847,y,True)
        move = ramp((p-.13)/.50)
        x = 555+276*move+16*ramp((p-.81)/.15)
        tx,ty = x-95,454-95*(1-ramp(p/.16))
        if p>.59:
            r = 76+39*((p-.59)*5%1)
            for k in range(4):
                d.arc((x-r,451-r,x+r,451+r),k*90+24,k*90+66,LEMON,5)
    arm(d,tx,ty)
    cube(d,x,y)
    if i==2:
        # Occlude the interaction region. Abstract feature bars carry coarse
        # motion, shape and position information without revealing the pixels.
        if p>.13:
            d.rounded_rectangle((373,332,642,533),12,'#111f3e',outline='#acc8d8',width=3)
            for j in range(5):
                for k in range(4):
                    a,b = 386+50*j,344+46*k
                    d.rounded_rectangle((a,b,a+43,b+40),5,'#26395d')
            d.text((508,423),'?',LEMON,font(78),anchor='mm')
            for j,txt in enumerate(['轮廓','位置','运动']):
                amount = ramp((p-.24-.1*j)/.35)
                yy=242+j*100
                d.text((770,yy),txt,PAPER,font(32),anchor='lm')
                for k in range(16):
                    a = 861+16*k
                    intensity = 18+14*sin(1.03*k+j)**2
                    d.rounded_rectangle((a,yy-intensity,a+10,yy+intensity),4,
                                        '#63efd0' if k<amount*(13-j*3) else '#355a79')
    tag(d,['先在脑中试一遍','观察运动','预测特征 · 示意','比较路径 · 示意','执行后再观察'][i])

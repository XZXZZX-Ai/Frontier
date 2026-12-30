"""Animated object tracking with an illustrative street scene."""
from functools import lru_cache
from math import sin, cos, pi, exp
from random import Random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H = 1280, 720
DARK, PAPER, GOLD, JADE, PINK = '#0b1835', '#fff5d9', '#ffcb49', '#4dffce', '#fd74a7'


def ease(x):
    x = min(1, max(0, x))
    return x*x*(3-2*x)


@lru_cache(maxsize=20)
def face(n):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', n, index=2)


def text(d, x, y, s, n=35, color=PAPER, stroke=2):
    d.text((x,y), s, font=face(n), fill=color, anchor='mm',
           stroke_width=stroke, stroke_fill=DARK)


def disc(d, x, y, r, c, h=None, line=None, w=2):
    h = r if h is None else h
    d.ellipse((x-r, y-h, x+r, y+h), fill=c, outline=line, width=w)


def gradient(d, stops):
    for (a, c), (b, f) in zip(stops, stops[1:]):
        for y in range(a, b):
            v = (y-a)/(b-a)
            d.line((0, y, W, y), tuple(round(u*(1-v)+v*w) for u,w in zip(c,f)))


@lru_cache(1)
def street():
    im=Image.new('RGB',(W,H))
    d=ImageDraw.Draw(im)
    gradient(d,[(0,(30,100,156)),(145,(109,215,222)),(310,(255,243,197)),
                (395,(250,158,133)),(720,(55,48,94))])
    disc(d,938,164,93,'#fff2ba')
    rng=Random(562)
    for j in range(26):
        x=j*57-36
        y=rng.randrange(158,239)
        d.rectangle((x,y,x+73,336),'#83bdca')
        d.rectangle((x+6,y-11,x+45,y),'#83bdca')
        for v in range(y+10,336,16):
            d.line((x+6,v,x+50,v),'#b2ddd9',7)
    for j in range(10):
        x=j*136-31
        y=rng.randrange(190,261)
        c,shadow=[('#ff947a','#bb5270'),('#ffca8b','#da7958'),
                  ('#9edfc6','#348f9b'),('#d2aff0','#78578f')][j%4]
        d.rectangle((x,y,x+133,357),c)
        d.rectangle((x+100,y,x+133,357),shadow)
        d.rectangle((x-2,y-8,x+135,y+3),shadow)
        d.rectangle((x+13,y-22,x+31,y-8),c)
        for k in range(3):
            u=x+11+k*30
            for v in range(y+15,306,41):
                d.rounded_rectangle((u,v,u+18,v+30),4,'#4a5787')
                d.line((u,v+11,u+18,v+11),c,2)
                d.line((u,v+30,u+19,v+30),PAPER,3)
        d.rectangle((x+10,312,x+81,354),'#295885')
        for k in range(7):
            d.polygon([(x+8+k*12,303),(x+19+k*12,303),(x+15+k*12,317),
                       (x+4+k*12,317)],PAPER if k%2 else '#e85764')
    d.rectangle((0,358,W,374),'#fff2c8')
    d.rectangle((0,374,W,389),'#ab90ac')
    d.rectangle((0,389,W,720),'#4e5174')
    d.line((0,452,W,452),'#8882a4',4)
    for j in range(-2,16):
        d.polygon([(107*j,458),(107*j+64,458),(107*j+60,464),(107*j-4,464)],PAPER)
    for j in range(-1,12):
        x=j*136+45
        h=46+22*sin(j*4)
        d.rectangle((x-4,357-h,x+4,361),'#69425a')
        for dx,dy,r in [(-15,0,20),(8,-14,27),(20,1,17),(0,8,22)]:
            disc(d,x+dx,357-h+dy,r,'#15897b')
            disc(d,x+dx-3,352-h+dy,r*.72,'#6ac792')
    return im


@lru_cache(6)
def vehicle(kind):
    im=Image.new('RGBA',(336,159))
    d=ImageDraw.Draw(im)
    yellow,blue=kind=='school',kind=='bus'
    main,shadow,light=('#ffbc27','#ec781f','#ffe273') if yellow else ('#38b3ee','#2766c3','#c4f7ff')
    if yellow or blue:
        d.rounded_rectangle((10,15,278,127),15,main,outline=DARK,width=5)
        d.rounded_rectangle((14,19,270,39),12,light)
        d.rounded_rectangle((164,73,321,123),11,main,outline=DARK,width=4)
        d.rectangle((137,71,274,123),main)
        d.line((17,88,279,88),DARK,5)
        for j in range(7):
            x=21+j*36
            d.rounded_rectangle((x,36,x+32,76),4,'#225578',outline=DARK,width=3)
            d.polygon([(x+2,38),(x+21,38),(x+4,59)],'#63aed1')
            d.line((x+1,56,x+30,56),DARK,2)
        d.rounded_rectangle((207,38,235,117),5,DARK)
        d.line((221,46,221,105),'#4a819a',8)
        d.rectangle((21,100,200,115),shadow)
        d.rectangle((240,100,312,116),shadow)
        d.rounded_rectangle((306,91,318,105),3,PAPER)
        d.line((18,120,315,120),DARK,8)
        d.rounded_rectangle((7,110,22,126),4,'#ff615e',DARK,2)
        if yellow:
            disc(d,163,92,16,'#ee4544',line='#fff2c5',w=3)
            d.line((154,92,172,92),PAPER,4)
        else:
            d.rectangle((33,86,138,96),'#c6fcff')
        for x in (56,265):
            disc(d,x,123,25,DARK)
            disc(d,x,123,14,'#afc4e3')
            disc(d,x,123,7,'#526787')
    else:
        main='#ffca31' if kind=='car' else '#f25666'
        d.polygon([(11,123),(11,80),(65,68),(111,24),(207,24),(251,68),
                   (310,77),(321,120),(316,126),(16,126)],main,DARK,6)
        d.polygon([(79,66),(115,32),(157,32),(157,67)],'#255178')
        d.polygon([(165,67),(165,32),(202,32),(235,67)],'#255178')
        d.rounded_rectangle((134,13,180,28),4,PAPER,DARK,3)
        d.line((21,91,281,91),DARK,5)
        d.line((144,81,164,81),DARK,5)
        d.line((308,90,315,106),PAPER,10)
        for x in (56,265):
            disc(d,x,123,25,DARK)
            disc(d,x,123,13,'#afc4e3')
    return im


@lru_cache(2)
def segment(num):
    # Mask precisely follows the visible silhouette, including the tires.
    mask=vehicle('school').getchannel('A')
    color=(25,250,190) if num==1 else (247,77,201)
    dilated=mask.filter(ImageFilter.MaxFilter(13))
    rim=Image.new('RGBA',mask.size,color)
    rim.putalpha(dilated)
    inner=Image.new('RGBA',mask.size,(255,255,233))
    inner.putalpha(mask.filter(ImageFilter.MaxFilter(7)))
    rim.paste(inner,(0,0),inner)
    rim.paste((*color,145),(0,0,*mask.size),mask)
    return rim


def van(im,x,y,kind,t,zoom=1,mark=0,amount=0):
    x,y=round(x),round(y+sin(5*t+x*.02)*1.2)
    sprite=vehicle(kind)
    if zoom!=1:
        sprite=ImageOps.mirror(sprite).resize((int(336*zoom),int(159*zoom)),Image.Resampling.BILINEAR)
    d=ImageDraw.Draw(im)
    disc(d,x+165*zoom,y+143*zoom,161*zoom,'#262b4f',13*zoom)
    im.paste(sprite,(x,y),sprite)
    for u in (56,265):
        a=x+(u if zoom==1 else 335-u)*zoom
        b=y+123*zoom
        for k in range(3):
            r=2*pi*k/3+(t*7 if zoom<1 or amount==1 else t*.83)
            disc(d,a+9*zoom*cos(r),b+9*zoom*sin(r),1.9,DARK)
    if mark and amount>0:
        width=round(336*amount)
        mask=segment(mark).crop((0,0,width,159))
        im.paste(mask,(x,y),mask)
        if amount<1:
            d.line((x+width,y-20,x+width,y+160),PAPER,4)
        if amount>.45:
            c=JADE if mark==1 else '#ff96ee'
            d.line((x+165,y+25,x+165,y-19),DARK,6)
            disc(d,x+165,y-17,27,c,line=DARK,w=4)
            text(d,x+165,y-19,str(mark),34,DARK,0)


def vision(im, i, p, t):
    im.paste(street())
    d=ImageDraw.Draw(im)
    for k in range(4):
        cx=(k*435+33+t*17)%1650-140
        cy=130+sin(k*4)*39
        for u,v,r in ((-41,0,34),(0,-13,41),(43,0,38),(4,5,84)):
            disc(d,cx+u,cy+v,r,'#fffbda',24 if r<50 else 12)
    # Small vehicles travel towards the left in the back lane.
    offset=174*(1-ease(p)) if i==0 else -620*max(0,i-3+p)
    xa,xb=102+offset,878+offset
    s=.74
    van(im,xa,314,'bus',t,s)
    van(im,xb,314,'car',t,s)
    van(im,482+offset,314,'red',t,s)
    if i>=3:
        van(im,1300+offset,314,'bus',t,s)
        van(im,1734+offset,314,'red',t,s)
        van(im,2159+offset,314,'car',t,s)
    if i<=2:
        lead=117-200*(1-ease(p)) if i==0 else 117
        other=756-225*(1-ease(p)) if i==0 else 756
    elif i==3:
        lead=117+189*p
        other=756+164*p
    else:
        lead=306+393*p
        other=920+483*p
    for j,x in enumerate((lead,other)):
        progress=0 if i<=1 else ease(2.25*p-.86*j) if i==2 else 1
        van(im,x,428,'school',t,1,j+1,progress)
    if i==1:
        for j,x in enumerate((xa,xb)):
            if p>.39+j*.25:
                cx=x+113
                disc(d,cx,288,24,'#ef535b',line=PAPER,w=3)
                d.line((cx-10,278,cx+10,298),PAPER,5)
                d.line((cx-10,298,cx+10,278),PAPER,5)
    if i==4:
        # Foreground plane with a thick trunk that screens a passing bus.
        x=1160-944*ease(p)
        d.polygon([(x-104,720),(x-58,306),(x-158,157),(x-112,120),(x-15,243),
                   (x+139,104),(x+174,137),(x+63,324),(x+109,720)],'#64375a')
        d.polygon([(x-31,720),(x+36,311),(x+59,309),(x+95,720)],'#3a274d')
        for k in range(13):
            u=x+176*cos(k*2.4)
            v=125+97*sin(k*2.4)
            disc(d,u,v,122,'#075660')
            disc(d,u-11,v-27,105,'#168779')
            disc(d,u-21,v-40,80,'#4ab584')
        if .38<p<.83:
            text(d,x,439,'?',85,PAPER,5)
    if i in (1,2,3):
        d.rounded_rectangle((480,103,800,178),34,DARK)
        disc(d,533,136,14,None,line=GOLD,w=4)
        d.line((543,147,558,162),GOLD,5)
        count=min(4,1+int(p*8)) if i==1 else 4
        text(d,663,137,'黄色校车'[:count],42,PAPER,0)


def draw(im, key, i, p, t):
    if key != 'vision':
        raise ValueError(key)
    vision(im, i, p, t)

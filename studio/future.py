"""TurboQuant animation. Toy vectors and ruler values are illustrative."""
from math import cos, sin, pi, atan2, degrees
from PIL import ImageDraw

if __package__:
    from .science import AQUA, GOLD, ICE, PINK, VIOLET, ease, environment, label, rgb, text
else:
    from science import AQUA, GOLD, ICE, PINK, VIOLET, ease, environment, label, rgb, text


def plant(d, x, y, t, reveal):
    """Raise the key from the soil when the hidden clue is recovered."""
    for j in range(6):
        a = -2.9+j*.52 + .06*cos(t*2+j)
        r = 80+24*sin(j*2)
        u,v = x+r*cos(a), y+r*sin(a)
        d.line((x,y+4,u,v),'#4aa77b',6)
        col = [AQUA, '#81df97', '#39bda1'][j%3]
        d.polygon([(x,y), (u-16*cos(a)+17*sin(a),v-16*sin(a)-17*cos(a)),
                   (u+21*cos(a),v+21*sin(a)),(u-16*cos(a)-15*sin(a),v-16*sin(a)+15*cos(a))], col)
        d.line((u-24*cos(a),v-24*sin(a),u+8*cos(a),v+8*sin(a)),'#187473',3)
    d.ellipse((x-90,y-9,x+90,y+28),'#74383c','#ffb486',6)
    if reveal>0:
        a,b = x-47,y+65-245*reveal+4*sin(3.7*t)
        for color,w in [('#a96b28',20),(GOLD,14)]:
            d.ellipse((a-30,b-30,a+30,b+30),outline=color,width=w)
            d.line((a+22,b,a+104,b),color,w)
            for dx in (72,98):
                d.line((a+dx,b-4,a+dx,b+24),color,w)
        d.arc((a-25,b-25,a+25,b+25),162,273,'#fff0be',4)
        d.line((a+34,b-4,a+104,b-4),'#fff0be',4)
        if reveal>.95:
            for j in range(3):
                u, v = x-110+110*j,b-37+20*cos(t+j)
                r = 10+5*sin(3*t+j)
                d.polygon([(u,v-r*1.4),(u+3,v-3),(u+r,v),(u+3,v+3),
                           (u,v+r*1.4),(u-3,v+3),(u-r,v),(u-3,v-3)],GOLD)
    d.polygon([(x-77,y+20),(x+77,y+20),(x+56,y+116),(x-56,y+116)],'#bc5346')
    d.polygon([(x-77,y+20),(x+47,y+20),(x+33,y+116),(x-56,y+116)],'#e97550')
    d.rounded_rectangle((x-90,y+7,x+90,y+42),10,'#fda06a','#ffbf7b',3)
    d.line((x-56,y+53,x-47,y+98),'#ffb279',8)


def clue(d,p,t):
    # Open book with layered pages on the left, temporary vector notes on the right.
    for j in range(5):
        x = 90+3*j
        y = 177-8*j
        for k in range(2):
            u = x+k*292
            d.rounded_rectangle((u,y,u+296,y+317),19,
                                '#ecb66c' if j==0 else '#ffefca','#bb915c',3)
    for j in range(11):
        y = 176+j*24
        if j in [4,5]:
            continue
        d.rounded_rectangle((125,y,359+12*sin(j),y+9),4,'#c6a777')
    d.rounded_rectangle((118,258,379,327),12,'#ffcf55')
    text(d,248,291,'钥匙在花盆里','#533836',37)
    d.line((395,161,395,448),'#c8a875',4)
    plant(d,539,290,t,0)
    for j in range(10):
        a = ease(p*14-j*.91)
        if a<=0:
            continue
        x,y = 500+396*a,377-26*j*a-72*sin(pi*a)
        r = int(220*a)
        d.rounded_rectangle((x,y,x+224,y+120),14,(41,81,113,255),AQUA,3)
        for k in range(3):
            for m in range(7):
                u,v = x+17+m*28,y+22+k*29
                color = [AQUA,VIOLET,GOLD,ICE][(k*3+m+j)%4]
                d.rounded_rectangle((u,v,u+20,v+16),4,(*rgb(color),r))
    label(d,399,539,'长文里藏着一条线索')
    label(d,1000,539,'临时笔记',AQUA)


def arrow(d,x,y,u,v,c,w=6):
    a = atan2(v-y,u-x)
    x1,y1 = u-20*cos(a),v-20*sin(a)
    d.line((x,y,x1,y1),c,w)
    d.polygon([(u,v),(x1+10*sin(a),y1-10*cos(a)),
               (x1-10*sin(a),y1+10*cos(a))],c)


def rotation(d,p,t):
    angle = 2.29*ease((p-.19)*1.6)
    for side,x in enumerate((345,935)):
        y = 334
        for j in range(1,5):
            r = j*48
            d.ellipse((x-r,y-r,x+r,y+r),(19,40,68,80), '#426081',2)
        for j in range(12):
            a = j*pi/6
            d.line((x,y,x+192*cos(a),y+192*sin(a)),(84,127,159,97),2)
        a = .81*t
        d.arc((x-192,y-192,x+192,y+192),degrees(a),degrees(a)+54,'#6b91b0',3)
        a = -.97+angle*side
        arc = [(x+73*cos(a+j/60), y+73*sin(a+j/60)) for j in range(48)]
        d.polygon([(x,y)]+arc,(253,207,64,65))
        d.line(arc,GOLD,4)
        for k,b,c in [(164,a,AQUA),(185,a+.78,GOLD),(124,a+3.42,PINK)]:
            arrow(d,x,y,x+k*cos(b),y+k*sin(b),c,8)
        d.ellipse((x-8,y-8,x+8,y+8),ICE)
        label(d,x,108,'原来的方向' if not side else '一起转个角度',ICE,35)
    label(d,640,545,'相对夹角不变',GOLD,36)


def ruler(d,p,t):
    label(d,640,121,'用更少的刻度，记个大概',ICE,39)
    left = 172
    step = 156
    d.rounded_rectangle((142,307,1138,413),18,'#f9ca61','#ffe4a1',4)
    for j in range(7):
        x = left+step*j
        d.line((x,309,x,343),'#55382b',4)
        text(d,x,374,str(j),'#55382b',38)
    for j,(val,col) in enumerate([(1.27,AQUA),(2.63,PINK),(5.34,VIOLET)]):
        a = ease((p-.12-j*.11)*2.9)
        x0 = left+val*step
        x1 = left+round(val)*step
        x = x0+(x1-x0)*a
        y = 254+5*cos(t*2+j)
        d.line((x0,228,x0,456),(*rgb(col),97),3)
        d.line((x0,451,x,451),col,7)
        d.ellipse((x0-6,445,x0+6,457),col)
        d.ellipse((x-6,445,x+6,457),col)
        d.ellipse((x-15,y-15,x+15,y+15),col)
        d.polygon([(x-9,y+8),(x+9,y+8),(x,302)],col)
        text(d,x0,198,f'{val:.2f}',col,37)
    if p>.42:
        label(d,640,536,'短线就是舍入误差',PINK,34)


def signs(d,p,t):
    label(d,340,118,'把误差投向不同方向',ICE,35)
    label(d,946,118,'每个投影只记正负',ICE,35)
    x,y = 350,333
    for r in [72,144,197]:
        d.ellipse((x-r,y-r,x+r,y+r),outline='#385477',width=2)
    vector = (114,-98)
    for j,a in enumerate([.1,1.39,-1.26,2.94]):
        f = ease((p-.024-j*.123)*5)
        ux,uy = cos(a),sin(a)
        col = [AQUA,VIOLET,GOLD,PINK][j]
        val = vector[0]*ux+vector[1]*uy
        u,v = x+ux*val*f, y+uy*val*f
        d.line((x-198*ux,y-198*uy,x+198*ux,y+198*uy), (*rgb(col),72),2)
        arrow(d,x+153*ux,y+153*uy,x+198*ux,y+198*uy,col,3)
        if f<=0:
            continue
        d.line((x,y,u,v),col,5)
        d.line((x+vector[0],y+vector[1],u,v),(*rgb(col),134),2)
        d.ellipse((u-7,v-7,u+7,v+7),col)
        xx = 774+j*114
        yy = 311+26*(1-f)
        d.rounded_rectangle((xx-46,yy-55,xx+46,yy+55),18,col)
        text(d,xx,yy-5,'+' if val>0 else '−','#172847',63)
    arrow(d,x,y,x+vector[0],y+vector[1],ICE,8)
    d.ellipse((x-7,y-7,x+7,y+7),ICE)
    label(d,943,458,'帮模型估计相关性',GOLD,33)


def result(d,p,t):
    label(d,643,121,'长文找线索测试',ICE,40)
    for j,word in enumerate(['原缓存','压缩后']):
        y = 249+j*116
        label(d,187,y,word,ICE,33)
        for k in range(6):
            x = 279+k*83
            d.rounded_rectangle((x,y-35,x+72,y+35),11,'#263956','#38557e',2)
            m = 1 if j==0 else 1-ease((p-.02)*2.8)
            if m>0 or k==0:
                u=x if j==0 else 279+(x-279)*m
                col = AQUA if j else '#8d9bce'
                d.rounded_rectangle((u,y-35,u+72,y+35),11,col)
                for b in range(3):
                    d.line((u+15,y-14+b*14,u+56-b*7,y-14+b*14),'#1b3760',4)
    label(d,436,483,'键值缓存缩到至多六分之一',AQUA,35)
    plant(d,998,369,t,ease((p-.28)*2.9))
    if p>.59:
        label(d,997,547,'钥匙在花盆里',GOLD,36)


def draw(im,key,i,p,t):
    if key!='infra':
        raise ValueError(key)
    environment(im,False,t)
    d = ImageDraw.Draw(im,'RGBA')
    (clue,rotation,ruler,signs,result)[i](d,p,t)

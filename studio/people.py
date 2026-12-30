"""Two opinion pieces. Original drawings illustrate the creators' descriptions,
not captures of their apps. The brass automaton is a schematic, not a replica.
"""
from functools import lru_cache
from math import sin,cos,tau,pi
from random import Random
from PIL import Image, ImageDraw, ImageFont

INK,WHITE,GOLD,BRONZE,AQUA,RED='#171425','#fff3d4','#fdbd52','#ad5c28','#64e4c5','#fd6a55'


@lru_cache(20)
def font(n):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',n,index=2)


def label(d,x,y,s,n=38,col=WHITE,w=0):
    d.text((x,y),s,col,font(n),anchor='mm',stroke_width=w,stroke_fill=INK)


def circle(d,x,y,r,c,h=None,line=None,w=2):
    h=h or r
    d.ellipse((x-r,y-h,x+r,y+h),c,line,w)


def ease(x):
    x=min(1,max(0,x))
    return x*x*(3-2*x)


def panel(d,x,y,w,h,c=INK,r=19,stroke=None):
    d.rounded_rectangle((x-w/2,y-h/2,x+w/2,y+h/2),r,c,stroke,4)


@lru_cache(3)
def background(k):
    img=Image.new('RGB',(1280,720))
    d=ImageDraw.Draw(img)
    colors=[((15,14,44),(55,50,102)),((29,16,33),(131,62,42)),((13,32,56),(46,99,121))]
    a,b=colors[k]
    for y in range(720):
        v=sin(y*pi/720)
        d.line((0,y,1280,y),tuple(round(u+(w-u)*v) for u,w in zip(a,b)))
    rand=Random(721)
    if k==2:
        for x in range(-550,1350,47):
            d.line((x,720,x+550,0),'#255777',1)
        for y in range(0,730,46):
            d.line((0,y,1280,y),'#255777',1)
    if k==1:
        for x in range(0,1280,168):
            d.line((x,0,x,720),'#412037',4)
            for y in (43,160,547):
                circle(d,x+12,y,5,'#a9674c')
        for x in (47,1233):
            for dx,c in ((-23,INK),(-20,BRONZE),(-13,GOLD),(-6,'#ce7934'),(14,'#643424')):
                d.rectangle((x+dx,0,x+23,721),c)
            for y in (104,196,487,514):
                panel(d,x,y,71,21,GOLD,6,INK)
        for y,c in ((550,'#4a2330'),(563,BRONZE),(581,'#31182a')):
            d.rectangle((0,y,1280,720),c)
    for _ in range(129):
        circle(d,rand.randrange(1280),rand.randrange(525),rand.choice((1,1,2)),rand.choice((GOLD,'#925b77','#d5ceab')))
    return img


def wheel(d,x,y,r,a,n):
    # Matched tooth pitch. Parent and satellite rotate at inverse tooth ratios.
    def outline(dy,clr):
        pts=[]
        for k in range(n):
            for off,s in ((-.49,-5),(-.26,-5),(-.19,5),(.19,5),(.26,-5),(.49,-5)):
                z=(k+off)*tau/n+a
                pts.append((x+(r+s)*cos(z),y+dy+(r+s)*sin(z)))
        d.polygon(pts,clr)
    outline(9,INK)
    outline(5,BRONZE)
    outline(0,GOLD)
    circle(d,x,y,r*.79,'#552c30',line='#fff09d',w=3)
    for k in range(6):
        z=a+k*pi/3
        u,v=x+r*.75*cos(z),y+r*.75*sin(z)
        d.line((x,y,u,v),BRONZE,round(r*.148)+3)
        d.line((x,y-2,u,v-2),'#ec9937',round(r*.148))
        circle(d,u,v,r*.042,WHITE)
    circle(d,x,y,r*.26,GOLD,line=BRONZE,w=4)
    circle(d,x,y,r*.13,INK)
    d.line((x,y,x+r*.11*cos(a),y+r*.11*sin(a)),WHITE,3)


def machine(d,x,y,a):
    for u in (-153,147):
        panel(d,x+u,y,26,370,'#c7722c',8,INK)
        panel(d,x+u,y+180,86,26,GOLD,7,INK)
    panel(d,x,y+165,470,38,BRONZE,11,INK)
    panel(d,x,y+149,475,13,GOLD,5)
    for k in range(3):
        u=x-73+k*67
        v=y-93+35*sin(a+k*2)
        d.line((u,y-167,u,v),WHITE,5)
        circle(d,u,v,26,GOLD,line=INK,w=4)
        circle(d,u,v,15,BRONZE,line=WHITE)
        d.line((u,v,u+13*cos(a*3),v+13*sin(a*3)),INK,5)
        d.line((u-24,v,u-24,y+54),GOLD,4)
    panel(d,x,y-165,380,21,GOLD,6,INK)
    for u in (-151,151):
        wheel(d,x+u,y+22,51,pi/12-2*a,12)
    wheel(d,x,y+22,100,a,24)


def tea(d,x,y,t):
    circle(d,x,y+67,147,INK,25)
    circle(d,x,y+56,140,'#ecc688',24)
    circle(d,x+98,y-1,44,None,42,GOLD,15)
    d.pieslice((x-100,y-100,x+100,y+57),0,180,WHITE)
    d.polygon([(x-100,y-23),(x+100,y-23),(x+84,y+22),(x-84,y+22)],WHITE)
    circle(d,x,y-24,101,WHITE,28)
    circle(d,x,y-22,90,'#a84620',19)
    d.arc((x-72,y-33,x+76,y-9),174,300,GOLD,4)
    for j in range(3):
        pts=[(x-36+j*36+10*sin(u*.07+t*4+j),y-57-u) for u in range(0,80,3)]
        d.line(pts,'#ffdcaa',5)


def brass(im,i,p,t):
    im.paste(background(0 if i==0 else 1))
    d=ImageDraw.Draw(im)
    if i==0:
        circle(d,232,225,93,GOLD)
        circle(d,271,190,87,'#292753')
        for j in range(14):
            x=102*j
            d.rectangle((x,486+59*sin(j),x+99,720),INK)
            for n in range(4):
                panel(d,x+18+n*20,560,10,21,'#af6f69' if (n+j)%3 else GOLD,1)
        panel(d,706,352,658,335,INK,32,'#877bac')
        panel(d,706,347,601,280,'#273763')
        panel(d,706,521,798,32,'#afa7d0',15,INK)
        label(d,706,295,'做台特别复杂的机器',47)
        if p>.33:
            label(d,706,394,'只干一件小事',50,GOLD)
        for j in range(3):
            label(d,1051+j*46,217-42*j+8*sin(t*3+j),'Z',43-5*j,WHITE)
    elif i==1:
        machine(d,414,345,t*1.4)
        for k in range(3):
            x=800+k*122
            v=258+15*sin(t*2+k)
            panel(d,x,v,104,138,GOLD,13,INK)
            label(d,x,v,'茶热吗'[k],63,INK)
            for j in range(6):
                d.line((x-35+j*14,v+37,x-35+j*14,v+56-(j*k)%10),BRONZE,5)
        label(d,923,430,'机械语言模型',46,WHITE,3)
    elif i==2:
        label(d,336,142,'24 个词',48,GOLD,2)
        label(d,913,142,'732 个可调值',48,GOLD,2)
        for j in range(24):
            a=t*.56+j*tau/24
            x,y=336+201*cos(a),361+152*sin(a)
            if j==0:
                circle(d,336,361,88,INK)
            panel(d,x,y,42,50,GOLD if j%2 else '#d88a39',6,INK)
            for k in range(3):
                d.line((x-10+k*10,y+13,x-10+k*10,y+3-((j+3*k)%4)*4),INK,4)
        wheel(d,336,361,82,t*1.12,20)
        for j in range(8):
            x=682+64*j
            panel(d,x,356,42,299,INK,14,BRONZE)
            v=353+98*sin(1.8*t+2.2*j)
            d.line((x,218,x,487),GOLD,4)
            circle(d,x,v,26,'#e28737',line=INK,w=4)
            circle(d,x,v,18,BRONZE,line=GOLD,w=3)
            d.line((x,v,x+15*sin(t*4),v+15*cos(t*4)),WHITE,4)
    elif i==3:
        turns=4.04*ease(p*1.12)
        machine(d,388,342,turns*tau)
        label(d,905,143,'茶热吗？',49,WHITE,3)
        tea(d,903,335,t)
        panel(d,903,485,541,87,'#f4d591',12,INK)
        label(d,903,483,' '.join(['THE','TEA','IS','HOT'][:int(turns)]),43,INK)
    else:
        left=background(2).crop((0,0,640,720))
        im.paste(left)
        # A drawing, then its animated counterpart.
        for k in range(3):
            x=172+147*k
            r=(48,96,48)[k]
            a=t*.5*(-2 if k!=1 else 1)
            for v in (1,.78,.28):
                circle(d,x,324,r*v,None,line='#92eaff',w=3)
            for j in range(6):
                z=j*pi/3+a
                d.line((x,324,x+.78*r*cos(z),324+.78*r*sin(z)),'#92eaff',4)
            d.line((x,166,x,480),'#4e98bc',2)
        d.line((109,325,541,325),'#4e98bc',2)
        label(d,320,507,'虚拟设计',43,WHITE)
        machine(d,918,303,t*1.46)
        label(d,919,525,'谁选的方案？',43,GOLD,3)


def thumbnail(d,x,y,k,t=0):
    """Little hand-painted film frames covering different interests."""
    panel(d,x+2,y+8,257,158,INK,16)
    panel(d,x,y,252,152,['#784bc5','#60d3db','#fb9765','#fb5365'][k],15,INK)
    if k==0:
        for j in range(12):
            circle(d,x+103*sin(j*17),y+59*cos(j*4),2,WHITE)
        circle(d,x,y,51,'#ff9860')
        circle(d,x-6,y-6,44,GOLD)
        d.arc((x-96,y-21,x+96,y+21),0,180,WHITE,7)
        circle(d,x+96*cos(t*2),y+22*sin(t*2),8,AQUA)
    elif k==1:
        circle(d,x+58,y-28,26,WHITE)
        for j in range(3):
            u=x-67+64*j
            v=y-52+22*cos(j*3)
            d.polygon([(u-48,y+63),(u,v),(u+54,y+64)],('#17538c','#1d7d7f','#4685a6')[j])
            d.polygon([(u-15,v+34),(u,v),(u+15,v+34),(u,v+23)],WHITE)
        panel(d,x,y+58,236,24,'#165174',6)
    elif k==2:
        panel(d,x,y+6,159,99,INK,17)
        panel(d,x,y+5,137,78,'#243e54',15)
        for j in range(2):
            circle(d,x-32+j*64,y+3,9,AQUA,16)
        d.line((x,y-39,x,y-59),INK,6)
        circle(d,x,y-59,8,GOLD,line=INK)
    else:
        for j in range(14):
            a=t*.31+j*tau/14
            d.polygon([(x,y),(x+105*cos(a),y+62*sin(a)),
                       (x+105*cos(a+.18),y+62*sin(a+.18))],'#ffb442')
        label(d,x,y-5,'?!',83,WHITE,6)


def filmstrip(d,t):
    for row in (0,1):
        y=42 if not row else 672
        panel(d,640,y,1300,104,INK,0)
        for k in range(31):
            x=(k*47+60*t)%1380-45
            for delta in (-36,36):
                panel(d,x,y+delta,22,12,'#315976',4)


def globe(d,x,y,t):
    circle(d,x,y,78,'#16517b',line=AQUA,w=6)
    circle(d,x,y,14+47*abs(sin(t)),None,76,AQUA,3)
    for j in (-1,0,1):
        d.line((x-66,y+j*36,x+66,y+j*36),AQUA,3)


def tube(im,i,p,t):
    im.paste(background(2))
    d=ImageDraw.Draw(im)
    filmstrip(d,t)
    if i==0:
        for j in range(3):
            for k in range(6):
                x=(330*k+95*t*(-1 if j==1 else 1))%1870-269
                y=183+j*180
                thumbnail(d,x,y,3,t+j)
        panel(d,640,353,457,112,INK,29,GOLD)
        label(d,640,348,'又是这些？',58,GOLD)
    elif i==1:
        for j in range(6):
            y=150+j*75
            x=285+12*sin(j+t*2)
            c=(GOLD,AQUA,'#e5a8ff')[j%3]
            panel(d,x,y,360,60,'#f0efd8',12,INK)
            circle(d,x-139,y,19,c,line=INK)
            d.line((x-98,y-8,x+115,y-8),'#536082',6)
            d.line((x-98,y+10,x+54,y+10),'#8792a7',6)
            q=(.5*t+j*.61)%1
            y2=335+(y-335)*(1-q)
            u=x+179+(783-x-179)*q
            d.line((x+179,y,783,335),'#74c3ba',2)
            circle(d,u,y2,11,c,line=INK)
        panel(d,863,334,165,149,INK,29,GOLD)
        label(d,863,332,'筛选',42,GOLD)
        for j in range(2):
            thumbnail(d,1088,224+j*217,j,t)
        label(d,833,511,'多人推荐',41,WHITE,2)
    elif i==2:
        for j in range(4):
            thumbnail(d,215+281*j,205+8*sin(t*2+j),j%3,t)
        panel(d,640,423,1066,193,INK,37)
        label(d,401,417,f'{round(6454*ease(p*2.6)):,} 条视频',59,GOLD)
        d.line((638,363,638,489),'#477c93',4)
        label(d,877,417,f'{round(150*ease(p*2.4))} 个主题',59,AQUA)
    elif i==3:
        for j in range(3):
            x=365+j*275
            thumbnail(d,x,218,j,t)
        panel(d,640,321,796,13,INK,6)
        x=249+391*ease(p*2.9)
        d.line((249,321,x,321),GOLD,8)
        circle(d,x,321,12,WHITE)
        if p>.26:
            d.line((640,333,640,393),GOLD,7)
            thumbnail(d,640,464,1,t)
            label(d,338,457,'中间一帧',38,WHITE,2)
            label(d,931,457,'换成封面',38,GOLD,2)
        else:
            thumbnail(d,640,467,3,t)
    else:
        panel(d,640,179,656,117,INK,37,GOLD)
        label(d,640,176,'约 2 小时',64,GOLD)
        for j,word in enumerate(('服务器','凭据','域名')):
            x=293+348*j
            y=370+7*sin(t*2+j)
            if j==0:
                for k in range(3):
                    panel(d,x,y-55+56*k,204,49,'#ccdee3',10,INK)
                    circle(d,x-68,y-55+56*k,10,AQUA if sin(t*6+k)>.15 else '#288aa5',line=INK)
                    d.line((x-25,y-55+56*k,x+65,y-55+56*k),INK,9)
            elif j==1:
                panel(d,x,y+15,204,130,GOLD,19,INK)
                panel(d,x,y-54,27,68,INK,10)
                circle(d,x-48,y+3,17,INK)
                d.pieslice((x-78,y+23,x-17,y+72),180,360,INK)
                for k in range(3):
                    d.line((x,y-3+k*20,x+68,y-3+k*20),BRONZE,6)
            else:
                globe(d,x,y,t)
            label(d,x,512,word,39,WHITE,2)


def draw(im,key,i,p,t):
    {'brass':brass,'tube':tube}[key](im,i,p,t)

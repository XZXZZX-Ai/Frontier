"""Espresso feedback and the rhyme-planning experiment, drawn frame by frame."""
from functools import lru_cache
from math import cos, sin, tau, pi
from random import Random

from PIL import Image, ImageDraw, ImageFont

DARK = '#201e34'
CREAM = '#fff1ce'
ORANGE = '#fc6945'
GOLD = '#ffda65'
TEAL = '#62f1cd'
FOAM = '#f9daa0'


@lru_cache(maxsize=12)
def face(size, latin=False):
    if latin:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', size, index=2)


def title(d, x,y,text,fill=CREAM,size=37,latin=False,anchor='mm'):
    d.text((x,y),text,fill,font=face(size,latin),anchor=anchor)


def oval(d,x,y,w,h,col):
    d.ellipse((x-w,y-h,x+w,y+h),col)


def line(d,path,col,w):
    d.line(path,fill=col,width=w,joint='curve')


def rect(d,x,y,w,h,col,r=10):
    d.rounded_rectangle((x,y,x+w,y+h),radius=r,fill=col)


def ease(a):
    x = min(1,max(0,a))
    return x*x*(3-2*x)


def mix(a,b,q):
    return tuple(int(x+(y-x)*q) for x,y in zip(a,b))


@lru_cache(maxsize=2)
def background(cafe=True):
    im = Image.new('RGB',(1280,720))
    d = ImageDraw.Draw(im)
    rng = Random(122)
    if cafe:
        for y in range(720):
            d.line((0,y,1280,y),mix((16,34,53),(22,113,111),min(1,y/522)))
        g = ImageDraw.Draw(im,'RGBA')
        for y in range(-50,541,78):
            g.line((0,y,1280,y),(8,37,53,75),2)
            for x in range((y%2)*80,1280,145):
                g.line((x,y,x,y+78),(9,33,58,75),2)
        for x,h in [(74,87),(1204,126)]:
            line(d,[(x,0),(x,h)],DARK,6)
            oval(d,x,h+18,19,29,GOLD)
            for r in range(9):
                oval(g,x,h+23,26+18*r,30+18*r,(255,198,75,7))
            d.polygon([(x-31,h-10),(x-11,h-26),(x+10,h-26),(x+32,h-11),
                       (x+58,h+26),(x-57,h+26)],'#da5b38')
            line(d,[(x-53,h+26),(x+54,h+26)],GOLD,5)
        d.rectangle((0,511,1280,720),'#b45937')
        d.rectangle((0,510,1280,567),'#efa752')
        d.rectangle((0,553,1280,564),'#ffcf79')
        for j in range(75):
            x,y = rng.uniform(0,1270),rng.uniform(516,551)
            d.line((x,y,x+rng.uniform(18,92),y),'#d7813c',2)
        d.rectangle((0,569,1280,720),'#602d39')
    else:
        for y in range(720):
            d.line((0,y,1280,y),mix((19,17,48),(60,38,97),sin(pi*y/720)))
        for j in range(300):
            x,y = rng.randrange(1280),rng.randrange(720)
            oval(d,x,y,1,1,rng.choice(('#6553aa','#9173b9','#bb8cd3')))
        for j in range(40):
            x,y = rng.randrange(1280),rng.randrange(720)
            line(d,[(x-5,y),(x+5,y)],'#bb96e8',1)
            line(d,[(x,y-5),(x,y+5)],'#bb96e8',1)
    return im


def dial(d,x,y,r,q):
    for factor,c in [(1,DARK),(.91,'#809da6'),(.79,CREAM),(.72,'#32344a')]:
        oval(d,x,y,r*factor,r*factor,c)
    for i in range(17):
        a = -pi*1.2 + pi*1.4*i/16
        c = GOLD if i>10 else '#c1e6db'
        line(d,[(x+r*j*cos(a),y+r*j*sin(a)) for j in (.54,.65)],c,3)
    a = -pi*1.2+pi*1.4*q
    line(d,[(x,y),(x+r*.59*cos(a),y+r*.59*sin(a))],ORANGE,max(4,int(r*.09)))
    oval(d,x,y,r*.13,r*.13,GOLD)


def machine(d,x,q,t, pouring=True, color=ORANGE):
    """A cutaway cup makes the volume changing over time visible."""
    oval(d,x,534,225,13,'#994333')
    rect(d,x-179,121,358,414,DARK,31)
    rect(d,x-166,131,332,394,color,28)
    rect(d,x-132,180,274,308,'#a7baba',12)
    rect(d,x-128,254,251,222,'#637880',10)
    rect(d,x-135,483,274,26,DARK,7)
    for k in range(-7,8):
        line(d,[(x+16*k,487),(x+16*k-2,505)],'#617184',6)
    rect(d,x-167,113,329,142,color,22)
    rect(d,x-151,124,288,6,'#ffb56b')
    for k in (-1,1):
        oval(d,x+101*k,182,24,24,DARK)
        oval(d,x+101*k,182,15,15,GOLD if k==-1 else TEAL)
        oval(d,x+98*k,176,5,5,CREAM)
    dial(d,x,187,55,.16+.56*q)
    rect(d,x-182,235,365,22,'#d7dfce')
    rect(d,x-78,256,156,28,DARK,4)
    rect(d,x-67,256,134,17,'#dfe2cc',4)
    rect(d,x-38,278,76,22,'#a4b7b5',4)
    rect(d,x-21,298,42,17,DARK,5)
    line(d,[(x+60,278),(x+124,301),(x+181,304)],DARK,18)
    rect(d,x+136,289,101,31,'#402136')
    line(d,[(x+145,296),(x+223,296)],'#a05241',4)
    if pouring:
        for k in (-1,1):
            line(d,[(x+k*9,312),(x+k*10,347),(x+k*12+2*sin(t*15),423)],'#652813',9)
            line(d,[(x+k*9+2,312),(x+k*11+2,417)],'#d3883e',3)
            oval(d,x+k*16,325+(t*210+k*11)%82,3,8,FOAM)
    # A cup handle and a transparent body with a layer of crema.
    oval(d,x+72,419,46,34,CREAM)
    oval(d,x+78,419,26,18,'#637880')
    rect(d,x-94,465,188,16,CREAM)
    rect(d,x-73,372,146,95,CREAM,20)
    rect(d,x-64,374,128,82,'#d0e6df',13)
    level = 446-65*q
    if q>.01:
        rect(d,x-64,level,128,458-level,'#642812',9)
        oval(d,x,level,64,7,'#f2af54')
        oval(d,x+4,level,52,3,'#b85426')
    rect(d,x-52,385,6,47,'#fff9e3',3)
    if q>.75:
        for k in (-1,1):
            path = [(x+k*41+4*sin(t*4+j*.55),371-j*3.3) for j in range(11)]
            line(d,path,CREAM,2)


def arm(d,x,y):
    """A compact two-segment barista arm and two opposing fingertips."""
    base=(1046,446)
    elbow=(1047+36*sin(y*.012),174)
    wrist=(x+51,y)
    oval(d,1047,532,126,12,'#8a412e')
    rect(d,964,438,164,92,DARK,19)
    rect(d,982,451,128,52,'#85a7b0')
    for start,end in [(base,elbow),(elbow,wrist)]:
        for c,w in [(DARK,66),('#95b1b4',54),(CREAM,40)]:
            line(d,[start,end],c,w)
    for xx,yy in [base,elbow,wrist]:
        for r,c in [(44,DARK),(36,'#d8e6dc'),(23,'#158b8c'),(13,TEAL)]:
            oval(d,xx,yy,r,r,c)
    for k in (-1,1):
        path = [(x+34,y),(x+18,y+k*32),(x-27,y+k*32),(x-34,y+k*18)]
        line(d,path,DARK,20)
        line(d,path,'#f2c955',10)


def grinder(d,x,q,clean,t):
    oval(d,x,531,184,15,'#903825')
    d.polygon([(x-127,102),(x+127,102),(x+78,216),(x-78,216)],'#b6dbcf')
    rng=Random(24)
    for j in range(47):
        y=rng.uniform(119,194)
        xx=x+rng.uniform(-1,1)*(103-(y-118)*.45)
        oval(d,xx,y,13,9,'#793823')
        line(d,[(xx-7,y-4),(xx+5,y+4)],'#351b24',3)
    rect(d,x-139,91,278,24,DARK)
    rect(d,x-140,204,280,153,'#ffc25a',25)
    dial(d,x,273,67,.18+.60*q)
    title(d,x-99,273,'粗',DARK,32)
    title(d,x+99,273,'细',DARK,32)
    # One motorized gripper turns the knob and retracts before the brush.
    if clean < .01:
        a = -pi*1.2+pi*1.4*(.18+.60*q)
        tx,ty = x+45*cos(a),273+45*sin(a)
        wrist = (tx-17, ty+83)
        path = [(-35,372),(137,426),wrist]
        for c,width in [(DARK,46),('#82a6ad',36),(CREAM,23)]:
            line(d,path,c,width)
        for xx,yy in path[1:]:
            for r,c in [(30,DARK),(22,'#a1b9bd'),(12,TEAL)]:
                oval(d,xx,yy,r,r,c)
        for side in (-1,1):
            fingers = [wrist,(tx+side*22,ty+19),(tx+side*13,ty)]
            line(d,fingers,DARK,15)
            line(d,fingers,CREAM,8)
    rect(d,x-124,344,249,17,DARK,5)
    rect(d,x-36,357,72,32,'#7a959d',5)
    # Portafilter, leftover grounds and sweeping brush.
    rect(d,x-109,438,218,71,'#95a9ac',30)
    rect(d,x-120,428,240,24,'#d2e2d5',9)
    rect(d,x+88,437,171,25,DARK)
    for j in range(50):
        xx=x+rng.uniform(-92,93)
        if xx>x-111+233*clean:
            oval(d,xx,428-rng.uniform(0,8),5,5,'#70301d')
    if .01<clean<.999:
        xx=x-97+194*clean
        line(d,[(xx+65,376),(xx+19,407)],'#ffbf60',18)
        line(d,[(xx+20,404),(xx,421)],CREAM,30)
    rect(d,x-111,506,222,25,DARK)


def grains(d,x,t,fine):
    """Water dots pass through two particle beds at different speeds."""
    rect(d,x-214,98,428,442,'#142d3d',31)
    title(d,x,147,'细沙' if fine else '石子',GOLD,41)
    rect(d,x-161,208,322,201,'#ceefe1',17)
    rect(d,x-153,215,306,179,'#784336',12)
    rng=Random(24)
    r = 8 if fine else 24
    for j in range(176//(2*r)):
        for k in range(294//(2*r)):
            u=x-145+r+2*r*k+rng.uniform(-.17,.17)*r
            v=221+r+2*r*j+rng.uniform(-.15,.15)*r
            oval(d,u,v,.91*r,.87*r,rng.choice(('#dd8448','#fead54','#bc6241')))
            oval(d,u-.16*r,v-.45*r,.37*r,.11*r,'#f6b472')
    # The routes are schematic. Both beds become wet, but one takes longer.
    for j in range(-2,3):
        a=x+j*52
        for k in range(5):
            q = (t*(.30 if fine else .88)+.2*k+.07*j)%1
            u=a+(5 if fine else 12)*sin(q*7*pi)
            v=186+238*q
            line(d,[(u-3,v-9),(u,v),(u-1,v+7)],'#64f2fa',9)
            oval(d,u,v+6,3,3,CREAM)
    title(d,x,479,'水流较慢' if fine else '水流较快',TEAL,36)


def meter(d,x,y,q,target,caption):
    rect(d,x,y,478,106,DARK,20)
    title(d,x+24,y+27,caption,CREAM,31,anchor='lm')
    rect(d,x+24,y+60,430,21,'#3c4562')
    rect(d,x+24,y+60,430*q,21,TEAL if target else ORANGE)
    line(d,[(x+360,y+47),(x+360,y+96)],GOLD,4)


def coffee(im,i,p,t):
    im.paste(background())
    d=ImageDraw.Draw(im)
    if i==0:
        q = (2*p)%1
        machine(d,524,ease(q/.61),t,q<.61)
        arm(d,733+146*ease(q/.46),306-54*sin(q*pi))
        rect(d,77,281,233,84,DARK,21)
        title(d,193,322,'流得太快',GOLD,39)
    elif i==1:
        q = ease(p/.52)
        machine(d,330,q,t,p<.50)
        # The yellow reference mark is the same in both rows.
        meter(d,662,199,.78*ease(p/.21),True,'目标时间')
        meter(d,662,322,.43*q,False,'实际用时')
        if p>.52:
            title(d,900,474,'用时太短',GOLD,38)
    elif i==2:
        grains(d,370,t,False)
        grains(d,910,t,True)
    elif i==3:
        q=ease((p-.03)/.24)
        grinder(d,345,q,ease((p-.28)/.19),t)
        machine(d,926,ease((p-.47)/.48),t,.47<p<.95)
        rect(d,517,110,228,66,DARK,15)
        title(d,631,142,'磨细一点' if p<.28 else '清理粉碗' if p<.47 else '再次计时',GOLD,35)
    else:
        machine(d,321,ease(p/.31),t,p<.31)
        if p<.51:
            meter(d,629,175,.43,False,'第一杯')
            meter(d,629,298,.72*ease(p/.35),True,'调整后')
            title(d,874,465,'更接近目标',GOLD,36)
        else:
            machine(d,886,0,t,False,'#4874cf')
            oval(d,885,334,72,72,DARK)
            title(d,885,335,'?',GOLD,87,True)


def carrot(d,x,y,s,t):
    a=.57+.08*sin(t*2.8)
    def pt(u,v):
        return (x+s*(u*cos(a)-v*sin(a)),y+s*(u*sin(a)+v*cos(a)))
    for k in (-1,1,0):
        line(d,[pt(0,-39),pt(k*35,-95+abs(k)*14)],'#219c80',int(17*s))
        for q in range(3):
            xx,yy=pt(k*(24+q*8),-89+q*13-abs(k)*4)
            oval(d,xx,yy,17*s,18*s,TEAL if k==0 else '#6dd486')
    d.polygon([pt(-44,-37),pt(0,107),pt(45,-37)],'#ff7438')
    oval(d,*pt(0,-37),44*s,37*s,'#ff7438')
    line(d,[pt(-26,-40),pt(-21,-11),pt(-5,52)],'#ffb653',int(11*s))
    for i in range(4):
        k=(-1)**i
        line(d,[pt(k*(34-i*6),-27+i*25),pt(k*(14-i*3),-27+i*25)],'#d64231',int(5*s))


def bunny(d,x,y,s,t,lit=True):
    light,shade,ear = (CREAM,'#e4c0b3','#ff9187') if lit else ('#8f84ae','#766c8e','#9d8199')
    y+=s*4*sin(t*3)
    for k in (-1,1):
        dx=(24+7*sin(t*3+k))*s*k
        oval(d,x+dx,y-54*s,18*s,58*s,light)
        oval(d,x+dx,y-60*s,8*s,39*s,ear)
    oval(d,x,y+16*s,69*s,56*s,shade)
    oval(d,x,y+12*s,69*s,54*s,light)
    for k in (-1,1):
        eye=1.5 if sin(t*3)>.97 else 8
        oval(d,x+k*29*s,y+6*s,5*s,eye*s,DARK)
        oval(d,x+k*41*s,y+23*s,11*s,6*s,ear)
        line(d,[(x,y+23*s),(x+k*6*s,y+29*s),(x+k*13*s,y+24*s)],DARK,3)
    oval(d,x,y+16*s,7*s,5*s,ear)


def verse(d,x,y,text,word,zh,progress=1):
    """The quoted couplet and the Chinese gloss share a reading order."""
    start = x
    for k,term in enumerate((text,word)):
        n = max(0,min(len(term),round(progress*(len(text)+len(word))) - (len(text) if k else 0)))
        part = term[:n]
        title(d,x,y,part,GOLD if k else CREAM,40,True,'lm')
        x+=d.textlength(part,face(40,True))
    if progress>=1:
        title(d,start,y+64,zh,'#c6b4ea',34,False,'lm')
    elif progress>0:
        line(d,[(x+5,y-19),(x+5,y+24)],TEAL,4)


def circuit(d,x,y,u,v,strength,t,color):
    for j in range(5):
        def pt(p):
            return x+(u-x)*p,y+(v-y)*ease(p)+(j-2)*sin(pi*p)*31
        points=[pt(k/40) for k in range(41)]
        line(d,points,mix((69,55,110),color,.45*strength),3)
        for k in (0,1,2):
            q=(t*.47+j*.13+k/3)%1
            xx,yy=pt(q)
            r=2+4*strength
            oval(d,xx,yy,r,r,mix((69,55,110),color,strength))
        for k in (1,2,3):
            xx,yy=pt(.25*k)
            oval(d,xx,yy,9,9,mix((80,69,130),color,strength))
            oval(d,xx,yy,4,4,DARK)


def signal_map(d,p,t,signal,alternate):
    circuit(d,365,345,804,223,signal,t,(74,240,194))
    circuit(d,365,345,804,444,alternate,t,(255,215,95))
    rect(d,98,233,279,219,'#1f1a40',32)
    carrot(d,238,234,.72,t)
    title(d,238,339,'grab it',GOLD,49,True)
    title(d,238,401,'抓住它',CREAM,34)
    for j,(word,zh,amount,col) in enumerate([('rabbit','兔子',signal,TEAL),('habit','习惯',alternate,GOLD)]):
        y=222+j*219
        rect(d,792,y-87,390,172,'#201a41',24)
        title(d,832,y-31,word,col if amount>.24 else '#ae9fc8',45,True,'lm')
        title(d,832,y+28,zh,CREAM,33,False,'lm')
        rect(d,810,y+63,347,8,'#453b65',3)
        rect(d,810,y+63,347*amount,8,col,3)
        if j==0:
            bunny(d,1097,y+6,.63,t,amount>.32)
        else:
            for n in range(8):
                a=t*.6+tau*n/8
                x0,y0=1097+41*cos(a),y+39*sin(a)
                oval(d,x0,y0,6,6,col if amount>.35 else '#8170a2')
            title(d,1097,y-2,'↻',GOLD,48,True)


def mind(im,i,p,t):
    im.paste(background(False))
    d=ImageDraw.Draw(im)
    if i<=1:
        rect(d,80,119,1120,196,'#211b46',28)
        rect(d,80,343,1120,196,'#211b46',28)
        verse(d,132,181,'He saw a carrot and had to ','grab it,','他看见一根胡萝卜，忍不住想抓住它。',
              ease(p/.58) if i==0 else 1)
        carrot(d,1074,216,.78,t)
        if i==0 or p<.38:
            line(d,[(137,398),(137,464)],TEAL if int(t*3)%2 else '#616392',6)
            d.line((160,465,832,465),'#594b7c',2)
            title(d,957,426,'?',GOLD,73,True)
        else:
            verse(d,132,404,'His hunger was like a starving ','rabbit','他饿得像只饥肠辘辘的兔子。',
                  ease((p-.38)/.28))
            if p>.57:
                bunny(d,1092,456,.85,t)
    elif i==2:
        signal_map(d,p,t,.1+.87*ease((p-.24)/.46),.22)
        title(d,506,120,'还没写第二句',CREAM,39)
        if p>.58:
            title(d,478,518,'“兔子”信号已出现',TEAL,37)
    elif i==3:
        signal_map(d,p,t,1-.93*ease((p-.03)/.4),.14+.83*ease((p-.35)/.38))
        title(d,485,120,'调弱“兔子”信号',CREAM,39)
        if p>.52:
            title(d,463,518,'换了一个韵脚',GOLD,37)
    else:
        # Surround the known path with many connections outside the experiment.
        strength = .2+.8*ease((p-.37)/.38)
        for j in range(11):
            x = 641+566*cos(.27*t+j*2.4)
            y = 326+211*sin(.27*t+j*2.4)
            circuit(d,x,y,1280-x,652-y,.13*strength,t,(205,167,247))
        rect(d,145,220,990,221,'#1b193b',33)
        for j,(word,zh) in enumerate([('grab it','抓住它'),('rabbit','兔子'),('habit','习惯')]):
            x = 309+j*333
            title(d,x,296,word,TEAL if j==1 else GOLD,54,True)
            title(d,x,367,zh,CREAM,38)
            if j:
                line(d,[(x-166,265),(x-166,389)],'#544776',2)
        title(d,640,132,'这首诗里的线索',CREAM,42)
        if p>.47:
            title(d,640,520,'其他回答呢？',GOLD,42)


def draw(im,key,i,p,t):
    if key=='coffee':
        coffee(im,i,p,t)
    elif key=='mind':
        mind(im,i,p,t)
    else:
        raise ValueError(f'Unknown short: {key}')

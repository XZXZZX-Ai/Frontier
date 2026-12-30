"""A night of controlled coding experiments, illustrated with toy results."""
from math import cos, sin, pi
from random import Random
from PIL import ImageDraw

if __package__:
    from .science import AQUA, GOLD, ICE, PINK, VIOLET, card, label, text, lock, environment, ease, rgb, blend
else:
    from science import AQUA, GOLD, ICE, PINK, VIOLET, card, label, text, lock, environment, ease, rgb, blend


def skyline(d, t, dawn):
    # The same window advances from moonlight to sunrise across the film.
    d.rounded_rectangle((742,-49,1202,510),34,'#334275','#6874a3',7)
    for y in range(474):
        p = y/474
        night = blend(rgb('#152657'),rgb('#7a6abe'),p)
        morning = blend(rgb('#5681cc'),rgb('#ffc28e'),p)
        d.line((761,y,1183,y),blend(night,morning,dawn))
    rd = Random(926)
    for j in range(56):
        x,y = rd.randint(774,1174),rd.randint(4,299)
        d.ellipse((x-1,y-1,x+2,y+2),(*rgb(ICE),int((1-dawn)*(168+74*sin(2*t+j)))))
    y = 126+71*dawn+6*cos(t)
    x = 1067+34*dawn
    for k in range(3):
        r = 64+24*k
        d.ellipse((x-r,y-r,x+r,y+r),(255,235,161,18))
    d.ellipse((x-51,y-51,x+51,y+51),'#ffedb2')
    if dawn<1:
        d.ellipse((x-20,y-74,x+73,y+20),(32,48,101,int(251*(1-dawn))))
    for j in range(2):
        for x in range(762,1179,53):
            y = rd.randrange(222,375)+55*j
            col = '#364274' if not j else '#1f2a54'
            d.rectangle((x,y,x+49,476),col)
            if rd.random()>.65:
                d.line((x+24,y,x+24,y-42),col,4)
            for k in range(2):
                for yy in range(y+12,457,25):
                    if rd.random()<.48:
                        xx = x+10+20*k
                        d.rectangle((xx,yy,xx+9,yy+14),(255,204,114,int(207-133*dawn)))
    d.rectangle((954,0,970,478),'#253460')
    d.rectangle((750,256,1189,271),'#253460')
    d.rounded_rectangle((719,463,1222,491),8,'#586084')
    d.rectangle((0,502,1280,720),'#38283b')
    d.rectangle((0,503,1280,573),'#875044')
    d.rectangle((0,567,1280,580),'#c67152')
    for j in range(31):
        x,y=rd.randrange(1250),rd.randint(509,564)
        d.line((x,y,x+rd.randrange(36,214),y),(244,133,105,74),2)


def code(d,x,y,t,n=5):
    for j in range(n):
        u = x+(j%3)*20
        v = y+j*24
        for k in range(3):
            w = 22+9*((j*2+k*5)%7)
            if j==n-1:
                w = w*ease((t*.77)%1)
            col = [PINK,VIOLET,AQUA,GOLD,ICE][(j+k)%5]
            d.rounded_rectangle((u,v,u+w,v+10),5,col)
            u += w+8
        if j==n-1 and int(t*3)%2==0:
            d.rectangle((u,v-4,u+4,v+15),GOLD)


def cat(d,t):
    # Sleeping cat. Its breathing and the tip of the tail keep the desk alive.
    y = 466+3*cos(t*2.4)
    d.ellipse((78,509,419,551),(23,18,47,119))
    d.ellipse((144,y-50,380,536),'#d6753e')
    d.ellipse((148,y-51,372,517),'#ef9746')
    for j in range(3):
        x = 237+j*33
        d.polygon([(x,y-45),(x+19,y-44),(x+12,y-21)],'#b95730')
    for x in [105,174]:
        d.polygon([(x-16,475),(x-8,413),(x+36,469)],'#ed9147')
        d.polygon([(x-7,456),(x-4,430),(x+14,452)],'#fecca5')
    d.ellipse((83,440,216,535),'#f6a954')
    d.ellipse((114,480,185,526),'#ffdeb0')
    for x in [118,183]:
        d.arc((x-12,469,x+12,486),0,180,'#4a293a',4)
    d.polygon([(143,491),(158,491),(151,499)],'#784340')
    for x in [142,217]:
        d.ellipse((x-25,505,x+28,539),'#ffe0b6')
    pts = [(366-4*j,502+.08*j*j-1.8*j+19+sin(t*2+j*.2)*5) for j in range(26)]
    d.line(pts,'#d36331',29,joint='curve')
    x,y=pts[-1]
    d.ellipse((x-15,y-15,x+15,y+15),'#ffdc9b')
    for j in range(2):
        a = (t*.38+j/2)%1
        text(d,147+28*sin(a*pi),383-111*a,'z',(*rgb(ICE),round(220*sin(pi*a))),34+round(13*a))


def desk(d,p,t):
    skyline(d,t,ease((p-.62)*2.8))
    d.rounded_rectangle((541,385,632,517),5,'#69739b')
    d.rounded_rectangle((452,504,721,525),9,'#a4b1c4')
    card(d,300,114,578,350,'#455680','#7280a6')
    d.rounded_rectangle((314,128,864,447),14,'#0b1734')
    for j,col in enumerate((PINK,GOLD,AQUA)):
        d.ellipse((345+25*j,153,359+25*j,167),col)
    text(d,588,211,'夜间实验' if p<.73 else '实验记录',ICE,39)
    code(d,350,269,t,6)
    for k in range(4):
        y = 267+k*39
        d.rounded_rectangle((612,y,815,y+19),6,'#233762')
        n = ((t*.68+k*.28)%1)
        d.rounded_rectangle((612,y,612+202*n,y+19),6,AQUA if k%2==0 else VIOLET)
    cat(d,t)
    d.ellipse((927,512,1106,540),(40,21,41,110))
    d.ellipse((1041,442,1122,505),outline='#b68239',width=15)
    d.rounded_rectangle((947,420,1072,524),21,'#ffc960')
    d.ellipse((947,414,1072,437),'#542f38','#ffe398',4)
    for k in range(2):
        d.line([(992+k*28+6*sin(t*2+j*.25),396-j*3) for j in range(21)],(239,241,251,93),4)


def rules(d,p,t):
    card(d,134,130,496,406)
    card(d,655,130,496,406)
    text(d,382,185,'能改训练程序',AQUA,39)
    text(d,903,185,'固定考试规则',GOLD,39)
    code(d,241,245,t,4)
    text(d,382,378,'每批例子数量',ICE,34)
    pos = ease((p-.49)*3.7)
    d.rounded_rectangle((223,449,541,459),5,'#49628a')
    d.rounded_rectangle((223,449,284+183*pos,459),5,AQUA)
    u=284+183*pos
    d.ellipse((u-20,434,u+20,474),ICE)
    d.ellipse((u-11,443,u+11,465),AQUA)
    for j in range(2):
        y = 271+j*127
        d.rounded_rectangle((733,y-5,1073,y+86),13,'#263a62')
        lock(d,786,y+41,GOLD)
        text(d,946,y+37,['测试文章','评分方法'][j],ICE,34)


def robot(d,x,y,t):
    y += 5*sin(3*t)
    d.line((x,y-59,x+9,y-111),'#95adc6',8)
    d.ellipse((x-6,y-120,x+21,y-93),GOLD)
    d.rounded_rectangle((x-85,y+65,x+85,y+206),39,'#7398bc')
    d.rounded_rectangle((x-71,y+83,x+74,y+198),22,'#dceaf0')
    d.rounded_rectangle((x-145,y-20,x+145,y+42),19,GOLD)
    d.rounded_rectangle((x-124,y-79,x+124,y+94),53,'#e3eff1','#95aec5',6)
    d.rounded_rectangle((x-96,y-55,x+96,y+65),42,'#0b2038')
    for xx in [x-42,x+42]:
        h = 3+16*ease(((t*.64)%1)*12)
        d.rounded_rectangle((xx-11,y-h,xx+11,y+h),10,AQUA)
    d.arc((x-16,y+13,x+16,y+36),0,180,AQUA,4)
    for k in range(2):
        xx = x-104+207*k
        d.line((xx*.77+x*.23,y+121,xx+10,y+206),'#94b8cc',38)
        yy = 458+10*sin(t*12+k*pi)
        d.rounded_rectangle((xx-13,yy-20,xx+41,yy+16),15,'#e3eff1')


def timer(d,p,t):
    robot(d,307,255,t)
    card(d,107,474,386,54,'#31436a','#657dac',13)
    for j in range(12):
        x = 127+j*29
        d.rounded_rectangle((x,489,x+22,513),4,GOLD if j==int(t*8)%12 else '#97acbf')
    card(d,512,184,282,228)
    code(d,533,229,t,6)
    x,y,r = 989,305,150
    a = ease((p-.34)*1.52)
    d.ellipse((x-r,y-r,x+r,y+r),'#182647','#354772',16)
    if a<1:
        d.arc((x-r,y-r,x+r,y+r),-90+360*a,270,GOLD,16)
    sec = round(300*(1-a))
    text(d,x,y-3,f'{sec//60:02d}:{sec%60:02d}',ICE,66)
    text(d,x,514,'每轮五分钟',GOLD,36)


def evaluation(d,p,t):
    # A held-out text and two outcomes. Never report invented benchmark scores.
    d.rounded_rectangle((174,151,616,536),22,'#6785ac')
    d.rounded_rectangle((155,134,596,519),22,'#eaf1f5')
    text(d,375,190,'预留的文章','#193358',36)
    for j in range(6):
        y = 258+j*39
        for k in range(6):
            u = 194+k*61
            col = '#aabcce' if k!=4 else '#efab2a'
            w = 31+13*((j+k)%2)
            d.rounded_rectangle((u,y,u+w,y+17),5,col)
    y = 268+39*min(5,int(12*p))
    d.rounded_rectangle((179,y-21,579,y+20),10,outline='#359d91',width=4)
    label(d,892,151,'跟上次最佳成绩比',ICE,35)
    for k,(word,col) in enumerate([('变好，保留',AQUA),('变差，退回',PINK)]):
        x,y=679,218+k*148
        lit = p>(.39+.29*k)
        card(d,x,y,436,114,'#1b3e4c' if lit and k==0 else '#202e52',col if lit else '#49628a')
        c = col if lit else '#8498b6'
        d.ellipse((x+30,y+25,x+94,y+89),c)
        if k==0:
            d.line([(x+45,y+55),(x+58,y+70),(x+81,y+42)],'#12264b',7,joint='curve')
        else:
            for sign in (-1,1):
                d.line((x+48,y+57-15*sign,x+77,y+57+15*sign),'#12264b',7)
        text(d,x+264,y+52,word if lit else '…',c,40)


def morning(d,p,t):
    skyline(d,t,.91)
    card(d,104,115,616,414,'#0e2142','#5d7a9c')
    text(d,414,170,'同一张试卷',AQUA,37)
    for y in range(239,449,67):
        d.line((149,y,670,y),'#2d4967',2)
    best = 433
    for j in range(20):
        if p*44<j:
            break
        score = 399-8*j+30*cos(3*j+j*.02)
        x = 164+26*j
        improved = score<best
        d.ellipse((x-7,score-7,x+7,score+7),AQUA if improved else PINK)
        if j:
            d.line((x-26,best,x,best),AQUA,3)
        if improved:
            d.line((x,best,x,score),AQUA,3)
            best = score
    text(d,411,480,'多轮尝试示意',ICE,31)
    f = ease((p-.26)*4.8)
    if f>0:
        x = 969+(1-f)*520
        d.rounded_rectangle((x-160,143,x+160,506),20,'#f7efd2','#dfb670',5)
        text(d,x,202,'换一张呢？','#573a50',36)
        for j in range(3):
            y = 258+j*27
            d.rounded_rectangle((x-121,y,x+117-12*j,y+10),4,'#c9ad8a')
        text(d,x,391+5*cos(t*4),'?','#c75a42',114)


def draw(im,key,i,p,t):
    if key!='auto':
        raise ValueError(key)
    environment(im,False,t)
    d=ImageDraw.Draw(im,'RGBA')
    (desk,rules,timer,evaluation,morning)[i](d,p,t)

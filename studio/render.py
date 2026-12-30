"""Render the requested shorts. All timing comes from the finished voice cues."""
import json,sys,subprocess,importlib,wave,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'.cache'
OUT=ROOT/'dist/media'
OUT.mkdir(parents=True, exist_ok=True)
FPS=20
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
font=lambda n:ImageFont.truetype(FONT,n,index=2)
label=font(23)
GROUPS={'worlds':'genie predict weather','science':'fold dolphin','learning':'vision','story':'coffee mind','labs':'auto','people':'brass tube','future':'infra'}
modules={k:m for m,items in GROUPS.items() for k in items.split()}
def overlay(text,name):
    canvas=Image.new('RGBA',(1280,720))
    d=ImageDraw.Draw(canvas)
    for y in range(574,720):
        d.line((0,y,1280,y),fill=(4,8,21,int(216*min((y-574)/80,1)**1.4)))
    d.rounded_rectangle((32,21,204+label.getlength(name),69),radius=14,fill=(5,13,28,202))
    d.polygon([(51,35),(51,55),(68,45)],fill='#ffdf53')
    d.text((79,43),'Frontier',font=label,fill='#ffda55',anchor='lm')
    d.text((180,43),name,font=label,fill='white',anchor='lm')
    f=font(43)
    while f.getlength(text)>1180: f=font(f.size-1)
    d.text((640,646),text,font=f,fill='white',anchor='mm',stroke_width=2,stroke_fill='#080f1d')
    return canvas.crop((0,0,1280,78)),canvas.crop((0,574,1280,720))
def render(key):
    draw=importlib.import_module(modules[key]).draw
    cues=json.loads((CACHE/(key+'.json')).read_text())
    name=json.loads((ROOT/'studio/titles.json').read_text())[key]
    with wave.open(str(CACHE/(key+'.wav'))) as voice:
        count=math.ceil(voice.getnframes()/voice.getframerate()*FPS)
    layers=[overlay(c['text'],name) for c in cues]
    args=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(FPS),'-i','pipe:0','-i',str(CACHE/(key+'.wav')),
        '-pix_fmt','yuv420p','-c:v','libx264','-threads','2','-preset','veryfast','-crf','26','-g',str(2*FPS),
        '-af','loudnorm=I=-16:TP=-1.5:LRA=10','-c:a','aac','-ar','44100','-b:a','80k','-movflags','+faststart',str(CACHE/(key+'.mp4'))]
    proc=subprocess.Popen(args,stdin=subprocess.PIPE)
    idx=0
    try:
        for n in range(count):
            t=n/FPS
            while idx<len(cues)-1 and t>=cues[idx]['end']: idx+=1
            i=cues[idx]['scene']
            a=0 if i==0 else cues[2*i]['start']
            b=cues[2*i+1]['end']
            im=Image.new('RGB',(1280,720),'#0b162b')
            draw(im,key,i,min(1,(t-a)/(b-a)),t)
            top,bot=layers[idx]
            im.paste(top,(0,0),top)
            im.paste(bot,(0,574),bot)
            proc.stdin.write(im.tobytes())
    finally:
        proc.stdin.close()
        result=proc.wait()
    if result: raise RuntimeError(key)
    out=OUT/(key+'.mp4')
    (CACHE/out.name).replace(out)
    print(key,round(count/FPS,1),'s',out.stat().st_size,flush=True)
if __name__=='__main__':
    for key in sys.argv[1:] or modules: render(key)

"""Generate speech a cue at a time. Cached by exact input, for inexpensive edits."""
from pathlib import Path
from hashlib import sha256
import sys, os, json, wave
import numpy as np
import sherpa_onnx as s

root=Path(__file__).resolve().parents[1]
cache=root/'.cache'
cache.mkdir(exist_ok=True)
path=Path(os.environ.get('MELO',cache/'vits-melo-tts-zh_en'))
model=s.OfflineTtsVitsModelConfig(model=str(path/'model.onnx'),lexicon=str(path/'lexicon.txt'),tokens=str(path/'tokens.txt'),dict_dir=str(path/'dict'))
engine=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(vits=model,num_threads=2)))
rate=engine.sample_rate
speed=1.02
def speech(cue):
    file=cache/(sha256(f'{speed}:{rate}:{cue}'.encode()).hexdigest()+'.npy')
    if not file.exists():
        a=np.asarray(engine.generate(cue,speed=speed).samples)
        loud=np.flatnonzero(np.abs(a)>.002)
        if not len(loud): raise ValueError('empty '+cue)
        a=a[max(0,loud[0]-int(rate*.05)):loud[-1]+int(rate*.08)]
        a=a/max(.001,abs(a).max())*.87
        np.save(file,a)
    return np.load(file)
for script in sorted((root/'studio/scripts').glob('*.txt')):
    key=script.stem
    if sys.argv[1:] and key not in sys.argv[1:]: continue
    samples=[np.zeros(round(rate*.32))]
    cues=[]
    for i,line in enumerate(script.read_text().strip().splitlines()):
        for f,cue in enumerate(line.split('|')):
            start=sum(map(len,samples))/rate
            caption,_,spoken=cue.partition('~')
            samples.extend([speech(spoken or caption),np.zeros(round(rate*(.26 if not f else .47)))])
            cues.append(dict(text=caption,scene=i,start=round(start,3),end=round(sum(map(len,samples))/rate,3)))
    samples.append(np.zeros(round(rate*.33)))
    with wave.open(str(cache/(key+'.wav')),'wb') as w:
        w.setparams((1,2,rate,0,'NONE',''))
        w.writeframes((np.concatenate(samples)*32767).astype('<i2').tobytes())
    (cache/(key+'.json')).write_text(json.dumps(cues,ensure_ascii=False))
    print(key,cues[-1]['end'],flush=True)

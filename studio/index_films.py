"""Refresh clip times in the human-edited catalogue after rendering."""
import json, subprocess, math
from pathlib import Path
dist = Path(__file__).resolve().parents[1]/'dist'
catalog = dist/'films.json'
films = json.loads(catalog.read_text())
for film in films:
    clip = dist/'media'/(film['id']+'.mp4')
    seconds = float(subprocess.check_output(['ffprobe','-v','error','-show_entries',
        'format=duration','-of','csv=p=0',clip],text=True))
    film['seconds'] = math.floor(seconds+.5)
catalog.write_text(json.dumps(films,ensure_ascii=False,indent=2)+'\n')

"""片单和成片检查。选题提示、链接可达性都不作为发布门槛。"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from http.client import HTTPException
import json
import math
from pathlib import Path
import random
import re
import subprocess
import sys
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

STUDIO = Path(__file__).resolve().parent
ROOT = STUDIO.parent
MEDIA = ROOT / 'dist/media'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def topics(films):
    recent = films[:12]
    print(f'片单前 {len(recent)} 部，供选题参考')
    for name, values in (
        ('内容类型', [f.get('kind') for f in recent]),
        ('主要方向', [(f.get('tags') or [None])[0] for f in recent]),
        ('原始出处', [f.get('source') for f in recent]),
    ):
        counts = Counter(str(x or '未填') for x in values)
        print(name, '  '.join(f'{k} × {n}' for k, n in counts.most_common()))
    tags = Counter(tag for f in recent for tag in sorted(set(f.get('tags') or [])))
    print('跨片重复标签', '  '.join(f'{k} × {n}' for k, n in tags.most_common() if n > 1) or '无')
    for f in films:
        try:
            days = (date.today() - date.fromisoformat(str(f.get('date')))).days
            if 0 <= days <= 365:
                continue
            prompt = '看看有没有新进展' if days > 365 else '核对日期'
        except ValueError:
            prompt = '补查原始出处日期'
        print('提示', f.get('title'), f.get('date', ''), prompt)
    path = ROOT / 'docs/questions.txt'
    if path.exists():
        lines = [q.strip() for q in path.read_text(encoding='utf-8').splitlines() if q.strip()]
        if lines:
            print('换个角度想想', random.choice(lines))


def valid_url(s):
    if not isinstance(s, str) or re.search(r'\s', s):
        return False
    try:
        u = urlsplit(s)
        return u.scheme in ('http', 'https') and bool(u.hostname) and u.port != 0
    except ValueError:
        return False


def check_link(url):
    try:
        with urlopen(Request(url, headers={'User-Agent': 'Frontier/1.0'}), timeout=9) as r:
            print('链接', r.status, url)
    except (OSError, ValueError, HTTPException) as exc:
        print('提示，请手动查看', url, exc)


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def nonempty(s):
    return isinstance(s, str) and bool(s.strip())


def metadata(film, titles):
    for key in ('title', 'kind', 'source', 'change', 'limit', 'question'):
        require(nonempty(film.get(key)), f'{key} 不能为空')
    require(nonempty(titles.get(film['id'])), '缺少片头标题 studio/titles.json')
    tags = film.get('tags')
    require(isinstance(tags, list) and tags and all(map(nonempty, tags)), '方向标签无效')
    seconds = film.get('seconds')
    require(type(seconds) is int and seconds > 0, '秒数须为正整数')
    require(valid_url(film.get('url')), '原始出处网址无效')
    if 'further' in film:
        require(valid_url(film['further']), '延伸网址无效')
    if film.get('date'):
        require(date.fromisoformat(film['date']).isoformat() == film['date'], '日期请写成年-月-日')
    else:
        print('提示，请核对原出处日期', film['id'])


def captions(key):
    script = (STUDIO/'scripts'/f'{key}.txt').read_text(encoding='utf-8').strip()
    # voice.py 支持“屏幕文字~朗读文字”，只核对前半段。
    lines = [part.partition('~')[0] for row in script.splitlines() for part in row.split('|')]
    require(lines and all(map(nonempty, lines)), '脚本或字幕为空')
    cache = ROOT/'.cache'/f'{key}.json'
    if cache.exists():
        require(lines == [cue['text'] for cue in read(cache)], '脚本和本地字幕缓存不一致')
    return cache.exists()


def run(*args):
    proc = subprocess.run(args, text=True, capture_output=True)
    require(proc.returncode == 0, proc.stderr.strip()[-380:] or f'{args[0]} 执行失败')
    return proc


def probe(path, seconds):
    streams = json.loads(run('ffprobe', '-v', 'error', '-of', 'json', '-show_entries',
                             'stream=codec_type,duration', path).stdout)['streams']
    for kind, name in [('audio', '音频'), ('video', '视频')]:
        stream = next((s for s in streams if s['codec_type'] == kind), None)
        require(stream, f'缺少{name}轨')
        duration = float(stream.get('duration', 0))
        require(duration > 0 and abs(duration - seconds) <= 1.1,
                f'{name}时长 {duration:.2f} 秒，与片单 {seconds} 秒不符')


def decode(path):
    # 完整解码后用缩略帧看亮度和帧间变化，不对动画流畅程度打分。
    filters = ('scale=160:90:flags=area,format=yuv420p,signalstats,'
               'metadata=print:key=lavfi.signalstats.YMAX,metadata=print:key=lavfi.signalstats.YDIF')
    log = run('ffmpeg', '-hide_banner', '-nostats', '-xerror', '-threads', '2', '-i', path,
              '-map', '0:v:0', '-map', '0:a:0', '-filter_threads', '1', '-vf', filters,
              '-af', 'volumedetect', '-f', 'null', '-').stderr
    volume = re.search(r'max_volume: ([-.\d]+) dB', log)
    require(volume and float(volume[1]) > -90, '全片静音或未检测到有效音量')
    for stat, floor, msg in [('YMAX', 18, '全片近黑'), ('YDIF', 0, '未检测到画面变化')]:
        values = re.findall(r'lavfi\.signalstats\.' + stat + r'=([\d.e+-]+)', log)
        require(values and max(map(float, values)) > floor, msg)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['topics'], nargs='?', help='查看近期方向和选题提示')
    parser.add_argument('--deep', action='store_true', help='完整解码，检查静音、黑屏、静止画面')
    parser.add_argument('--links', action='store_true', help='联网检查原始出处和延伸网址，仅提示')
    args = parser.parse_args()
    films = read(ROOT/'dist/films.json')
    require(isinstance(films, list) and films and all(isinstance(f, dict) for f in films),
            'films.json 需要非空短片数组')
    if args.mode == 'topics':
        return topics(films)
    titles = read(STUDIO/'titles.json')
    require(isinstance(titles, dict), '片头标题索引应为对象')
    ids, links = set(), set()
    errors = cached = 0
    for index, film in enumerate(films, 1):
        key = film.get('id')
        try:
            require(nonempty(key) and key not in ('.', '..') and not re.search(r'[/\\\0]', key),
                    '编号无效')
            require(key not in ids, '片单编号重复')
            ids.add(key)
            metadata(film, titles)
            links.add(film['url'])
            if film.get('further'):
                links.add(film['further'])
            cached += captions(key)
            cover = MEDIA/f'{key}.webp'
            with cover.open('rb') as src:
                header = src.read(16)
            require(header[:4] == b'RIFF' and header[8:12] == b'WEBP' and cover.stat().st_size > 16,
                    '封面文件无效')
            path = MEDIA/f'{key}.mp4'
            probe(path, film['seconds'])
            if args.deep:
                decode(path)
        except (KeyError, OSError, TypeError, ValueError) as exc:
            errors += 1
            print(f'第 {index} 部 {key} 检查失败，{exc}', file=sys.stderr)
    if args.links:
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(check_link, sorted(links)))
    print(f'共检查 {len(films)} 部，{errors} 部失败。已对照 {cached} 份本地字幕缓存。')
    print('字幕缓存只核对文字。烧录效果、同步、内容与出处仍需实看。')
    return int(bool(errors))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError) as error:
        sys.exit(f'检查失败，{error}')

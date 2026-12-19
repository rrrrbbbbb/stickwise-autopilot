"""ONE CLICK: pick (or write) the next episode -> narration -> film the 3D engine -> score -> post to YouTube Shorts + Instagram Reels.
python run.py [--episode ID] [--dry-run] [--offline] [--size 1080x1920]"""
import argparse, datetime, glob, json, os, shutil, subprocess, sys, traceback
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
import voice, film, score, writer, youtube, instagram, music

log = lambda *a: print(*a, flush=True)
MIN_DUR = {'COLD_OPEN': 2.2, 'CHAPTER_CARD': 6.0}


def load_episodes():
    eps = []
    for f in sorted(glob.glob(f'{ROOT}/episodes/*.json')) + sorted(glob.glob(f'{ROOT}/episodes/auto/*.json')):
        e = json.load(open(f, encoding='utf-8')); e['_file'] = f; eps.append(e)
    return eps


def time_beats(ep, clips):
    """Each beat lasts as long as its line plus breathing room (never shorter than its min_dur)."""
    t = 0.0; offs = []
    for i, (b, c) in enumerate(zip(ep['beats'], clips)):
        cold = b.get('mode') == 'COLD_OPEN'; lead = 0.12 if cold else 0.3; tail = 0.35 if cold else 0.9
        floor = MIN_DUR.get(b.get('mode'), 5.0)
        if ep.get('format') == 'v2': lead, tail, floor = 0.06, 0.14, 1.3   # fast cuts: the next shot starts as the line ends
        if i == len(ep['beats']) - 1: tail = 1.1 if ep.get('format') == 'v2' else 1.8
        b['vo_at'], b['vo_len'] = lead, round(len(c) / voice.SR, 3)
        b['dur'] = round(max(b.get('min_dur', 0), floor, len(c) / voice.SR + lead + tail), 2)
        offs.append(t + lead); t += b['dur']
    return offs, t


def make_video(ep, work, size, offline, log):
    os.makedirs(work, exist_ok=True)
    vname = ep.get('voice') or CFG['voice']; speed = ep.get('speed') or CFG['voice_speed']
    log(f'1/4 narration ({vname})')
    clips = [voice.silent(b['vo']) if offline else voice.say(b.get('say') or b['vo'], vname, speed) for b in ep['beats']]
    offs, total = time_beats(ep, clips)
    rel = os.path.relpath(f'{work}/episode.json', ROOT)
    json.dump({k: v for k, v in ep.items() if not k.startswith('_')}, open(f'{ROOT}/{rel}', 'w'), ensure_ascii=False, indent=1)
    log(f'   {len(ep["beats"])} beats, {total:.1f} s')
    log(f'2/4 filming {size} (about 1 minute of rendering per 3 seconds of video on GitHub)')
    raw, beats = film.render(ROOT, rel, f'{work}/picture.mp4', size, log)
    log('3/4 score')
    style = music.pick(ep.get('music') or CFG.get('music_style', 'rotate'), ep['id'])
    log(f'   music: {style}')
    wav = score.make(beats, clips, offs, f'{work}/score.wav', style=style)
    final = f'{work}/{ep["id"]}-{size}.mp4'
    # one clean final encode in Instagram's Reels spec (H.264 High, 30 fps, closed GOP every 2 s, AAC 128k 48 kHz, faststart);
    # the joined scene files alone are fine for YouTube but Instagram's processor can reject them
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-i', wav, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-profile:v', 'high', '-level', '4.1', '-pix_fmt', 'yuv420p',
                    '-r', '30', '-g', '60', '-keyint_min', '60', '-sc_threshold', '0', '-maxrate', '12M', '-bufsize', '24M',
                    '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '2', '-shortest', '-movflags', '+faststart', final], check=True)
    log(f'   video ready: {final} ({os.path.getsize(final) / 1e6:.1f} MB)')
    return final, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--episode', default='')
    ap.add_argument('--dry-run', action='store_true', help='make the video but do not post')
    ap.add_argument('--offline', action='store_true', help='test mode: silent narration, no posting')
    ap.add_argument('--size', default='')
    ap.add_argument('--check', action='store_true', help='only test the YouTube/Instagram connections')
    ap.add_argument('--test', default='', help='make a test episode file (skips the length checks)')
    a = ap.parse_args()
    global CFG; CFG = json.load(open(f'{ROOT}/config.json'))
    if a.check:
        log(f'YouTube secrets set: {youtube.configured()}')
        if youtube.configured():
            try: log(f'  YouTube connection: {youtube.check()}')
            except Exception as e: log(f'  YouTube connection FAILED: {str(e)[:300]}')
        log(f'Instagram secrets set: {instagram.configured()}')
        if instagram.configured():
            try: log(f'  Instagram: would post to @{instagram.check(CFG.get("instagram_api_version", "v25.0"))}')
            except Exception as e: log(f'  Instagram connection FAILED: {str(e)[:300]}')
        log(f'Gemini key set: {bool(os.environ.get("GEMINI_API_KEY"))}')
        return
    state_path = f'{ROOT}/posted.json'; state = json.load(open(state_path))
    eps = load_episodes(); done = {p['id'] for p in state['posted'] if p.get('youtube') or p.get('instagram')}
    retry = [p['id'] for p in state['posted'] if p.get('youtube') and not p.get('instagram') and p.get('instagram_error') and p.get('ig_attempts', 1) < 2]  # retry Instagram once, then move on
    if a.test:
        ep = json.load(open(a.test, encoding='utf-8')); ep['_file'] = a.test
    elif a.episode:
        ep = next(e for e in eps if e['id'] == a.episode)
    elif retry and any(e['id'] == retry[0] for e in eps):
        ep = next(e for e in eps if e['id'] == retry[0]); log(f'Retrying Instagram for {ep["id"]}')
    else:
        left = [e for e in eps if e['id'] not in done and not e['id'].startswith('9')]
        if left: ep = left[0]
        elif CFG.get('auto_write', True):
            log('Episode bank empty: writing a new episode automatically')
            ep = writer.new_episode(ROOT, [e['id'] for e in eps], json.load(open(f'{ROOT}/episodes/001-rain-riddle.json')), CFG.get('writer_models'), log)
            os.makedirs(f'{ROOT}/episodes/auto', exist_ok=True)
            path = f'{ROOT}/episodes/auto/{ep["id"]}.json'; json.dump(ep, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); ep['_file'] = path
        else:
            sys.exit('No episodes left. Add one to episodes/ (ask Claude for a new batch).')
    problems = [] if a.test else writer.validate(ep)
    if problems: sys.exit(f'{ep["id"]} has problems: {problems}')
    log(f'== {ep["id"]}: {ep["title"]}')
    if not (a.dry_run or a.offline or a.test) and not (youtube.configured() or instagram.configured()):
        log('No YouTube or Instagram secrets yet: nothing to post, so not filming. Add the secrets (SETUP.md) or use the dry-run box.'); return
    work = f'{ROOT}/out/{ep["id"]}'; os.makedirs(work, exist_ok=True)
    size = a.size or CFG.get('vertical_size', '1080x1920')
    video, total = make_video(ep, work, size, a.offline, log)
    try:  # contact sheet saved in the repository, to check an episode without downloading it
        os.makedirs(f'{ROOT}/previews', exist_ok=True)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-vf', f'fps=12/{total:.2f},scale=180:-1,tile=6x2', '-frames:v', '1', '-q:v', '4',
                        f'{ROOT}/previews/{ep["id"]}.jpg'], check=True)
    except Exception as e:
        log(f'   preview skipped: {e}')

    lines = [b.get('subtitle') or b['vo'] for b in ep['beats']]
    plain = lambda s: s.replace('**', '')
    tags = ep.get('tags') or CFG['default_tags']
    yt_title = ep.get('yt_title') or ep['title']
    desc = (f"{ep['title']}\n\n{plain(' '.join(lines))}\n\n{CFG['footer']}\n\n"
            + ('Sources: ' + ' · '.join(ep.get('sources', [])) + '\n\n' if ep.get('sources') else '') + tags)
    caption = f"{ep.get('caption') or ep['title']}\n\n{CFG['footer']}\n\n{tags}"
    rec = {'id': ep['id'], 'date': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='minutes')}
    if a.dry_run or a.offline:
        if os.environ.get('GITHUB_ACTIONS'):
            try: shutil.copy(video, f'{ROOT}/previews/{ep["id"]}.mp4')
            except Exception as e: log(f'   review copy skipped: {e}')
        if youtube.configured():
            try: log(f'  youtube check: {youtube.check()}')
            except Exception as e: log(f'  youtube check failed: {str(e)[:200]}')
        if instagram.configured():
            try: log(f'  instagram check: would post to @{instagram.check(CFG.get("instagram_api_version", "v25.0"))}')
            except Exception as e: log(f'  instagram check failed: {str(e)[:200]}')
        log('4/4 dry run: not posting'); return
    log('4/4 posting')
    prev = next((p for p in reversed(state['posted']) if p['id'] == ep['id']), {})
    ok = False
    if prev.get('youtube'):
        rec['youtube'] = prev['youtube']; ok = True
    elif CFG.get('post_youtube') and youtube.configured():
        try:
            t = yt_title if '#shorts' in yt_title.lower() else f'{yt_title} #Shorts'
            rec['youtube'] = youtube.upload(video, t, desc, [x.lstrip('#') for x in tags.split()], CFG.get('youtube_privacy', 'public'),
                                            CFG.get('youtube_category', '27'), CFG.get('ai_disclosure', True), log); ok = True
        except Exception as e:
            rec['youtube_error'] = str(e)[:300]; traceback.print_exc()
    else:
        log('   youtube: skipped (off in config or secrets not set)')
    if prev.get('instagram_error'): rec['ig_attempts'] = prev.get('ig_attempts', 1) + 1
    if prev.get('instagram'):
        rec['instagram'] = prev['instagram']
    elif CFG.get('post_instagram') and instagram.configured():
        try:
            rec['instagram'] = instagram.upload(video, caption, CFG.get('instagram_api_version', 'v25.0'), CFG.get('ai_disclosure', True), log); ok = True
        except Exception as e:
            rec['instagram_error'] = str(e)[:300]; traceback.print_exc()
    if rec.get('instagram') and not prev.get('instagram_story') and CFG.get('post_instagram_story', True):
        try:  # a short teaser Story pointing to the new Reel; a failure here never blocks anything else
            import story
            teaser = story.make(video, video.replace('.mp4', '-story.mp4'), CFG.get('handle', '@stickwissee'), CFG.get('channel_name', 'Stickwise'))
            rec['instagram_story'] = instagram.upload(teaser, '', CFG.get('instagram_api_version', 'v25.0'), CFG.get('ai_disclosure', True), log, kind='STORIES')
        except Exception as e:
            rec['instagram_story_error'] = str(e)[:300]; traceback.print_exc()
    else:
        log('   instagram: skipped (off in config or secrets not set)')
    if CFG.get('also_landscape') and CFG.get('post_youtube') and youtube.configured() and not prev.get('youtube_long'):
        try:
            wide, _ = make_video(json.load(open(ep['_file'], encoding='utf-8')), work + '-wide', '1920x1080', False, log)
            rec['youtube_long'] = youtube.upload(wide, yt_title.replace('#Shorts', '').strip(), desc, [x.lstrip('#') for x in tags.split() if x != '#shorts'],
                                                 CFG.get('youtube_privacy', 'public'), CFG.get('youtube_category', '27'), CFG.get('ai_disclosure', True), log)
        except Exception as e:
            rec['youtube_long_error'] = str(e)[:300]; traceback.print_exc()
    if ok or not (youtube.configured() or instagram.configured()):
        state['posted'] = [p for p in state['posted'] if p is not prev] + [rec]
        json.dump(state, open(state_path, 'w'), indent=1, ensure_ascii=False)
    log(json.dumps(rec, ensure_ascii=False))
    if not ok and (youtube.configured() or instagram.configured()):
        sys.exit('Posting failed on every platform (see errors above). It will be retried next run.')


if __name__ == '__main__':
    main()

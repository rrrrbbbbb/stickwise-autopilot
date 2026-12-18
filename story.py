"""Instagram Story teaser: the first seconds of the episode (the hook), then a 3-second card that sends viewers
to the new Reel. Stories made through the API can't carry link stickers, so the card says where to look."""
import os, subprocess

FONT = next((f for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
                         '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf'] if os.path.exists(f)), None)


def make(video, out, handle='@stickwissee', name='Stickwise', hook_seconds=14.0, card_seconds=3.0):
    T = hook_seconds + card_seconds
    on = f"enable='gte(t,{hook_seconds})'"
    esc = lambda s: s.replace(':', r'\:').replace("'", r"\'")
    text = []
    if FONT:
        for line, y, size, col in ((name.upper(), 0.30, 120, '0xF2C14E'), ('THE ANSWER IS IN', 0.43, 70, 'white'), ('OUR NEW REEL', 0.49, 88, 'white'), (handle, 0.59, 62, 'white')):
            text.append(f"drawtext=fontfile={FONT}:text='{esc(line)}':fontcolor={col}:fontsize={size}:x=(w-text_w)/2:y=h*{y}:"
                        f"shadowcolor=black@0.8:shadowx=3:shadowy=3:{on}")
    vf = ','.join([f'trim=0:{hook_seconds}', 'setpts=PTS-STARTPTS', f'tpad=stop_mode=clone:stop_duration={card_seconds}',
                   f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.86:t=fill:{on}", *text, f'fade=t=out:st={T - 0.4}:d=0.4', 'format=yuv420p'])
    af = f'atrim=0:{hook_seconds},asetpts=PTS-STARTPTS,afade=t=out:st={hook_seconds - 1.2}:d=1.2,apad=whole_dur={T}'
    tmp = out + '.part.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-vf', vf, '-af', af, '-t', str(T),
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-profile:v', 'high', '-r', '30',
                    '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '2', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out)
    return out

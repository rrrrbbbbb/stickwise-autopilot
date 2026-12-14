"""Writes a NEW episode automatically when the episode bank is empty, so the channel never runs out.
Uses Google Gemini (free tier; secret GEMINI_API_KEY). It takes the next unused topic from topics.json (facts checked
by hand) and must use only those facts. validate() checks every episode (hand-written ones too) before filming."""
import json, os, re, time
import requests

SETS = {
    'street': {'cameras': ['wide', 'cold', 'climax', 'macro'], 'actions': ['walk_across', 'run_across', 'stand', 'stand_front', 'walk_in_place', 'run_in_place'],
               'about': 'rainy night city street with lamp post, shops, puddles, a "HOME 100 m" sign. Rain possible.'},
    'study': {'cameras': ['ots', 'wide'], 'actions': ['desk', 'stand'],
              'about': 'cosy study at night: desk, monitor that can show a 2-bar chart (monitor field), bookshelf, rainy window.'},
    'pier': {'cameras': ['track', 'cold', 'wide'], 'actions': ['walk_across', 'run_across', 'stand'],
             'about': 'wooden pier over dark water at night, lamps, a flag blowing in the wind, moon. Rain possible (rain.vx = wind).'},
    'rooftop': {'cameras': ['wide', 'sky', 'ots'], 'actions': ['stand', 'stand_front', 'walk_across'],
                'about': 'city rooftop with water tank, telescope, string lights, skyline and a big painted sky. sky: night | sunset | day | storm (storm + flashes draws lightning bolts). Rain possible.'},
    'home': {'cameras': ['wide', 'shower', 'kitchen'], 'actions': ['shower', 'kitchen', 'stand', 'walk_across'],
             'about': 'home interior: shower corner (rain: {"zone": "shower"} makes the shower run), kitchen counter with kettle and sink, window, wall clock, hanging lamp.'},
    'void': {'cameras': ['void', 'push'], 'actions': ['stand', 'walk_in_place', 'run_in_place'],
             'about': 'black void stage: the stickman stands left, a chalk-and-gold diagram writes itself on the right (diagram field).'},
}
MODES = ['COLD_OPEN', 'DIORAMA_3D', 'VOID_DIAGRAM', 'MACRO_PROP', 'CLIMAX', 'CHAPTER_CARD']
POSES = ['idle', 'walk', 'run', 'point', 'type_at_desk', 'shock_recoil', 'inspect_prop', 'present_diagram']
FX = ['?', '!', '(((', 'dots']
TEMPLATES = {
    'title': ['title'], 'number': ['value'], 'rain_still': ['label'], 'triangle': ['vertical', 'horizontal', 'ratio'],
    'equation': ['parts'], 'bars': ['bars'], 'compare': ['left', 'right'], 'steps': ['steps'], 'formula': ['formula'], 'list': ['items'],
}
TEMPLATE_DOC = """diagram templates (void set only):
 title {title, subtitle}                                  big title card (use in the cold open's last beat)
 number {value, caption, icons:[{pose,label,gold}], mark} one big number/year + up to 2 stick icons
 rain_still {label, note, angle_deg}                       chalk rain falling + arrow + label
 triangle {vertical, horizontal, ratio, angle_text, formula, pose, left:"rain"|"stick"}  right-angle speed/size triangle; ratio = horizontal/vertical
 equation {parts:[{text, note, gold}], footer}             a formula built from parts, braces + notes under parts with a note (max 4 parts)
 bars {title, subtitle, bars:[{label, value, unit, display, pose, gold}], result}  2-3 horizontal bars (case files, comparisons)
 compare {title, left:{label,value,note,pose,gold}, right:{...}, verdict}  two big numbers side by side
 steps {title, steps:["..",".."], result}                  2-4 numbered boxes with arrows (a method or a process)
 formula {formula, lines:[".."], note}                     one boxed formula + up to 3 worked lines
 list {title, items:[".."], next}                          ending card: RIDDLE SOLVED + 2-3 takeaways + next-episode teaser"""

RULES = """You write episodes of "Stickwise": 80-110 second vertical documentary shorts that solve an everyday riddle with real maths,
real physics and real experiments, told by a stick-figure character in hand-painted 3D miniature sets and chalk diagrams.
Output ONLY one JSON object shaped exactly like the EXAMPLE episode (same keys), but about the new TOPIC.
STRUCTURE (14-17 beats):
 - beats 1-4: mode COLD_OPEN, very short punchy lines (2-10 words each), 3D sets with camera "cold"/"sky"/"macro"/"track", cutFlash true,
   hooks = 1-3 giant words each [{"at":0.05,"text":"..."}]. The 4th or 5th beat is on the void set with diagram template "title" naming the riddle.
   The cold open must make people need the answer: a surprising number, a contradiction or a real experiment.
 - then 4-6 chapters (chapter "Chapter I".."Chapter V", a 2-4 word title, a short UPPERCASE stamp like "STANDING STILL" or "22:49 · HEAVY RAIN").
   Alternate 3D set beats and void diagram beats. Every void beat has a diagram. Put key numbers as stat hooks: {"at":0.5,"text":"29°","stat":true,"gold":true}.
 - one beat with mode CLIMAX (big 3D moment, camera "climax" on street or "wide"/"sky" elsewhere), one hook word, optional flashes (seconds) for lightning.
 - a twist beat (sting: true) if the topic has one.
 - last beat: set void, mode CHAPTER_CARD, chapter "Epilogue", diagram template "list" with 2-3 takeaways and a "next" teaser question.
TEXT:
 - vo = the narrator's spoken line (British documentary voice). 1-2 sentences, max 32 words. Spell numbers as words when they must be read
   precisely ("nineteen ninety-seven", "three hundred and forty-three metres per second"). Calm, vivid, no hype words like "insane".
 - subtitle (optional) = the on-screen version of vo with digits and **bold** for the key phrase. If omitted, vo is shown.
 - Only use facts from FACTS. Never invent studies, names, dates or numbers. If you simplify, say "about".
 - Diagram text is short (max ~40 characters per text field).
 - yt_title max 70 characters with one emoji; caption 1-2 sentences; tags 6-8 hashtags ending with #shorts; sources = the sources given.
SHOTS: each beat has "set", "camera" (a camera name from the set list) and "actor" {"action": one of the set's actions, optional "poses":[[seconds,"pose"]],
 optional "fx":[{"t":seconds,"type":"?"|"!"|"((("|"dots","gold":true}], optional "prop":"umbrella","tilt_deg":n}. Rooftop beats also have "sky".
 Do NOT give coordinates. Do NOT add keys that are not in the EXAMPLE or this list (monitor, callout, rain, flashes, hooks, cutFlash, sting, sky, transition, min_dur are allowed).
 callout = {"at":0.2,"title":"..","lines":["..",".."]} (a small info card on 3D beats). monitor (study set) = {"title":"..","bars":[{"label":"..","value":n,"gold":true}],"badge":".."}."""


def catalog():
    lines = ['SETS (name: cameras | actor actions | what it looks like):']
    for k, v in SETS.items(): lines.append(f" {k}: cameras {v['cameras']} | actions {v['actions']} | {v['about']}")
    lines.append(f'poses: {POSES}\nfx: {FX}\nmodes: {MODES}')
    lines.append(TEMPLATE_DOC)
    return '\n'.join(lines)


def validate(ep):
    """Returns a list of problems ([] = good)."""
    p = []
    try:
        for k in ('id', 'title', 'beats'):
            if not ep.get(k): p.append(f'missing {k}')
        beats = ep.get('beats') or []
        if not 8 <= len(beats) <= 20: p.append(f'{len(beats)} beats (need 8-20)')
        if beats and beats[0].get('mode') != 'COLD_OPEN': p.append('first beat must be COLD_OPEN')
        words = 0
        for i, b in enumerate(beats):
            s = b.get('set', 'void'); n = f'beat {i + 1}'
            if s not in SETS: p.append(f'{n}: unknown set {s}'); continue
            if b.get('mode', 'DIORAMA_3D') not in MODES: p.append(f'{n}: unknown mode')
            vo = (b.get('vo') or '').strip(); words += len(vo.split())
            if not vo: p.append(f'{n}: no vo')
            if len(vo.split()) > 45: p.append(f'{n}: vo too long')
            cam = b.get('camera')
            if isinstance(cam, str) and cam not in SETS[s]['cameras']: p.append(f'{n}: camera {cam} not on set {s}')
            if isinstance(cam, dict) and 'from' not in cam: p.append(f'{n}: bad camera')
            a = b.get('actor') or {}
            if a.get('action') and a['action'] not in SETS[s]['actions']: p.append(f'{n}: action {a["action"]} not on set {s}')
            for q in a.get('poses') or []:
                if not (isinstance(q, list) and len(q) == 2 and q[1] in POSES): p.append(f'{n}: bad pose {q}')
            for f in a.get('fx') or []:
                if f.get('type') not in FX: p.append(f'{n}: bad fx {f}')
            d = b.get('diagram')
            if s == 'void':
                if isinstance(d, dict):
                    t = d.get('template')
                    if t not in TEMPLATES: p.append(f'{n}: unknown template {t}')
                    else:
                        for req in TEMPLATES[t]:
                            if d.get(req) in (None, '', []): p.append(f'{n}: template {t} needs {req}')
                elif not isinstance(d, list): p.append(f'{n}: void beat without diagram')
            elif d: p.append(f'{n}: diagram only works on the void set')
            for h in b.get('hooks') or []:
                if not h.get('text') or len(str(h['text'])) > 22: p.append(f'{n}: hook text missing or too long')
        if not 150 <= words <= 360: p.append(f'{words} spoken words (need 150-360 for 70-130 s)')
    except Exception as e:
        p.append(f'could not check: {e}')
    return p


def _gemini(prompt, model):
    key = os.environ.get('GEMINI_API_KEY', '').strip()
    if not key: return None
    url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}'
    r = requests.post(url, json={'contents': [{'parts': [{'text': prompt}]}],
                                 'generationConfig': {'responseMimeType': 'application/json', 'temperature': 0.8}}, timeout=240)
    r.raise_for_status()
    return r.json()['candidates'][0]['content']['parts'][0]['text']


def _json(text):
    m = re.search(r'\{.*\}', text or '', re.S)
    return json.loads(m.group(0)) if m else None


def new_episode(root, used_ids, example, models=None, log=print):
    models = models or ['gemini-3.6-flash', 'gemini-2.5-flash']
    topics = json.load(open(f'{root}/topics.json', encoding='utf-8'))
    up = f'{root}/topics_used.json'; used = json.load(open(up)) if os.path.exists(up) else []
    used_t = {u['topic'] for u in used}
    seed = next((t for t in topics if t['topic'] not in used_t), None)
    if not seed: raise RuntimeError('topics.json has no unused topics left. Ask Claude for a new batch of researched topics.')
    ex = {k: v for k, v in example.items() if not k.startswith('_')}
    brief = f"TOPIC: {seed['topic']}\nFACTS (use only these): {seed['facts']}\nSOURCES: {seed.get('sources', [])}"
    if seed.get('twist'): brief += f"\nTWIST: {seed['twist']}"
    prompt = f"{RULES}\n\n{catalog()}\n\nEXAMPLE:\n{json.dumps(ex, ensure_ascii=False)}\n\n{brief}"
    last = []
    for attempt in range(3):
        for m in models:
            try:
                ep = _json(_gemini(prompt if not last else prompt + f"\n\nYOUR LAST ANSWER HAD THESE PROBLEMS, FIX THEM: {last}", m))
                if not ep: continue
                ep['sources'] = seed.get('sources', ep.get('sources', []))
                n = len(used_ids) + 1
                slug = re.sub(r'[^a-z0-9]+', '-', (ep.get('title') or seed['topic']).lower()).strip('-')[:40] or 'riddle'
                ep['id'] = f'{n:03d}-{slug}'
                ep.setdefault('voice', 'bm_george'); ep.setdefault('speed', 0.92)
                probs = validate(ep)
                if not probs:
                    used.append({'topic': seed['topic'], 'id': ep['id']}); json.dump(used, open(up, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
                    log(f'   new episode written by {m}: {ep["title"]}')
                    return ep
                last = probs[:8]; log(f'   {m}: {len(probs)} problems ({"; ".join(probs[:3])}), retrying')
            except Exception as e:
                log(f'   {m}: {str(e)[:160]}')
        time.sleep(15)
    raise RuntimeError('Could not write a new episode. Add one to episodes/ by hand or ask Claude for a batch.')

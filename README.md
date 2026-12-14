# Stickwise Autopilot · Stickwise

A free, fully automatic science channel. Every day it makes a ~100-second vertical documentary that solves an everyday riddle with real maths and real experiments. A stickman acts it out in hand-painted 3D miniature sets and self-drawing chalk diagrams, with British narration and a cinematic score. Each episode is posted to **YouTube Shorts** and **Instagram Reels**.

Start with **SETUP.md**.

- `episodes/`: ready-made episodes (001 rain, 002 lightning, 003 sky colour, 004 shower, 005 lift paradox); new ones go in `episodes/auto/`
- `topics.json`: fact-checked topic bank for the automatic writer
- `config.json`: channel name, voice, posting time, what to post
- `engine/`: the Three.js documentary engine (painterly shader, stickman rig, sets, chalk diagrams, camera director)
- `run.py`: the daily pipeline (`voice.py` → `film.py` → `score.py` → `youtube.py` / `instagram.py`)
- `writer.py`: Gemini episode writer and the episode checker
- `.github/workflows/autopilot.yml`: the schedule and the Run button
- `posted.json`: what has been posted

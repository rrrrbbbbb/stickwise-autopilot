"""Hand-written episodes 006-015 (built with small helpers so every beat follows the house structure)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cold(set_, cam, vo, hooks=(), **kw):
    b = {'mode': 'COLD_OPEN', 'set': set_, 'camera': cam, 'cutFlash': True, 'vo': vo, 'actor': kw.pop('actor', {'action': 'stand'})}
    if hooks: b['hooks'] = [dict(at=a, text=t, **({'gold': True} if g else {})) for a, t, g in hooks]
    b.update(kw); return b


def vcold(diagram, vo, **kw):
    b = {'mode': 'COLD_OPEN', 'set': 'void', 'cutFlash': True, 'vo': vo, 'diagram': diagram,
         'actor': kw.pop('actor', {'action': 'stand', 'poses': [[0, 'idle'], [1.2, 'point']]})}
    b.update(kw); return b


def title(t, n, vo):
    return {'mode': 'COLD_OPEN', 'set': 'void', 'cutFlash': True, 'min_dur': 4.6, 'flashes': [0.05], 'vo': vo, 'actor': {'action': 'stand'},
            'diagram': {'template': 'title', 'title': t, 'subtitle': f'a documentary in {n} chapters'}}


def v(ch, ttl, stamp, diagram, vo, pose='present_diagram', stat=None, **kw):
    b = {'set': 'void', 'chapter': ch, 'title': ttl, 'stamp': stamp, 'vo': vo, 'diagram': diagram,
         'actor': kw.pop('actor', {'action': 'stand', 'poses': [[0, pose]]})}
    if stat: b['hooks'] = [{'at': 0.72, 'text': stat, 'stat': True, 'gold': True}]
    b.update(kw); return b


def s3(set_, cam, ch, ttl, stamp, vo, action='stand', **kw):
    b = {'set': set_, 'camera': cam, 'chapter': ch, 'title': ttl, 'stamp': stamp, 'vo': vo, 'actor': kw.pop('actor', {'action': action})}
    b.update(kw); return b


def climax(set_, cam, ch, ttl, stamp, vo, hook, action='run_across', **kw):
    b = {'mode': 'CLIMAX', 'set': set_, 'camera': cam, 'chapter': ch, 'title': ttl, 'stamp': stamp, 'cutFlash': True, 'vo': vo,
         'actor': {'action': action}, 'hooks': [{'at': 0.45, 'text': hook, 'gold': True}]}
    b.update(kw); return b


def end(items, nxt, vo_next):
    return {'mode': 'CHAPTER_CARD', 'set': 'void', 'chapter': 'Epilogue', 'title': 'Riddle Solved', 'stamp': 'NEXT EPISODE ▸',
            'vo': f'Riddle solved. Next time: {vo_next}', 'actor': {'action': 'stand', 'poses': [[0, 'present_diagram'], [4.0, 'idle']]},
            'diagram': {'template': 'list', 'items': items, 'next': nxt}}


def steps(t, st, r): return {'template': 'steps', 'title': t, 'steps': st, 'result': r}
def formula(f, lines, note): return {'template': 'formula', 'formula': f, 'lines': lines, 'note': note}
def number(val, cap, icons=None, mark=None):
    d = {'template': 'number', 'value': val, 'caption': cap}
    if icons: d['icons'] = icons
    if mark: d['mark'] = mark
    return d
def compare(t, l, r, verdict): return {'template': 'compare', 'title': t, 'left': l, 'right': r, 'verdict': verdict}
def bars(t, sub, bs, res): return {'template': 'bars', 'title': t, 'subtitle': sub, 'bars': bs, 'result': res}


EPS = []
def ep(id_, title_, yt, cap, tags, sources, beats):
    EPS.append({'id': id_, 'title': title_, 'voice': 'bm_george', 'speed': 0.92, 'yt_title': yt, 'caption': cap,
                'tags': '#stickwise ' + tags, 'sources': sources, 'beats': beats})

# ---------------------------------------------------------------- 006 raindrop speed limit
C = ['Chapter I', 'Chapter II', 'Chapter III', 'Chapter IV']
ep('006-raindrop-speed-limit', 'The Raindrop Speed Limit', 'Why don\'t raindrops hit you at 700 km/h? 🌧️',
   'A raindrop falls 2 km… so why doesn\'t it hit like a bullet? 🌧️ The answer is a speed limit.',
   '#science #physics #rain #weather #didyouknow #shorts',
   ['Gunn & Kinzer (1949), The terminal velocity of fall for water droplets in stagnant air, Journal of Meteorology', 'NASA Global Precipitation Measurement: raindrop shapes'], [
    cold('rooftop', 'sky', 'A raindrop falls two kilometres.', [(0.08, '2 km.', 0)], sky='storm', rain=True, flashes=[0.2]),
    cold('street', 'cold', 'Without air, it would hit you at about seven hundred kilometres an hour.', [(0.4, '700 km/h', 1)], rain=True, actor={'action': 'walk_across'}),
    cold('street', 'macro', 'Yet it lands gently, at about nine metres per second.', [(0.3, '9 m/s', 0)], rain=True,
         actor={'action': 'stand', 'prop': 'umbrella', 'tilt_deg': 0}),
    vcold(number('9.2 m/s', 'the fastest raindrops ever measured'), 'In nineteen forty-nine, two scientists measured how fast raindrops can fall. They found a speed limit.'),
    title('THE RAINDROP SPEED LIMIT', 'four', 'So what stops a raindrop from going faster?'),
    v(C[0], 'The Fall', 'NO AIR', formula('v = √(2 × g × h)', ['g = 9.81 m/s²', 'h = 2,000 m', 'v ≈ 198 m/s ≈ 713 km/h'], 'faster than a racing car'),
      'Drop something two kilometres with no air in the way, and gravity alone would speed it up to almost two hundred metres per second.', stat='198 m/s'),
    s3('rooftop', 'ots', C[0], 'The Fall', '22:10 · STORM', 'That would hurt. A lot. So something must be slowing every raindrop down.', sky='storm', rain=True, flashes=[1.0]),
    v(C[1], 'The Drag', 'AIR PUSHES BACK', steps('HOW A DROP FINDS ITS SPEED', ['gravity pulls down', 'air pushes back harder', 'the forces balance'], 'terminal velocity'),
      'Air pushes back on a falling drop, and the faster it falls, the harder the air pushes. Soon that push equals the drop\'s weight, and it stops speeding up.'),
    v(C[1], 'The Drag', 'GUNN & KINZER · 1949', bars('HOW FAST RAIN FALLS', 'Gunn & Kinzer, 1949', [
        {'label': 'drizzle · 0.5 mm', 'value': 2, 'display': '≈ 2', 'unit': 'm/s', 'pose': 'stand'},
        {'label': 'raindrop · 2 mm', 'value': 6.5, 'display': '≈ 6.5', 'unit': 'm/s', 'pose': 'walk'},
        {'label': 'big drop · 5 mm', 'value': 9, 'display': '≈ 9', 'unit': 'm/s', 'pose': 'run', 'gold': True}], 'bigger drops fall faster'),
      'Tiny drizzle drifts down at about two metres per second. Big drops reach about nine. That top speed is called terminal velocity.'),
    climax('street', 'climax', C[2], 'The Limit', 'WHY NOT FASTER?', 'So why can\'t drops just grow bigger, and fall even faster?', 'Why not faster?', rain=True, flashes=[1.4]),
    v(C[2], 'The Limit', '5–6 MM', compare('WHY THERE IS A LIMIT', {'label': 'drop under ~5 mm', 'value': 'holds', 'pose': 'stand'},
        {'label': 'drop over ~5–6 mm', 'value': 'bursts', 'note': 'torn apart by the air', 'gold': True, 'pose': 'run'}, 'big drops shatter into smaller ones'),
      'Because big drops don\'t survive. Past about five or six millimetres, the rushing air tears them apart into smaller drops, which fall more slowly.'),
    v(C[3], 'The Twist', 'NOT A TEARDROP', number('NOT A TEAR', 'big raindrops look like hamburger buns'),
      'And the twist: raindrops aren\'t tear-shaped at all. NASA scientists describe big ones as flattened, like hamburger buns, just before they burst.',
      pose='idle', stat='Hamburger buns', sting=True, actor={'action': 'stand', 'poses': [[0, 'idle'], [1.0, 'shock_recoil']], 'fx': [{'t': 1.1, 'type': '!', 'gold': True}]}),
    end(['air drag sets the speed limit', 'big drops: about 9 m/s', 'too big? they burst'], 'why does toast land butter-side down?', 'why does toast always land butter-side down?'),
])

# ---------------------------------------------------------------- 007 toast
ep('007-butter-side-down', 'The Toast Conspiracy: why it lands butter-side down', 'Why toast ALWAYS lands butter-side down (it\'s physics) 🍞',
   'It\'s not bad luck. 🍞 A physicist worked it out in 1995, and the culprit is your table.',
   '#science #physics #toast #murphyslaw #didyouknow #shorts',
   ['R. A. J. Matthews (1995), Tumbling toast, Murphy\'s Law and the fundamental constants, European Journal of Physics 16, 172', 'Ig Nobel Prize in Physics 1996'], [
    cold('home', 'kitchen', 'Breakfast. The toast slides off the table.', [(0.1, 'Slide…', 0)], actor={'action': 'kitchen'}),
    cold('home', 'wide', 'Butter-side down. Again.', [(0.2, 'Splat.', 1)], actor={'action': 'stand', 'poses': [[0, 'idle'], [0.4, 'shock_recoil']]}),
    vcold(number('1995', 'a physicist investigates'), 'In nineteen ninety-five, a physicist decided to find out whether it\'s just bad luck.'),
    title('THE TOAST CONSPIRACY', 'four', 'The answer is hidden in the height of your table.'),
    v(C[0], 'The Spin', 'TABLE EDGE', steps('WHAT HAPPENS AT THE EDGE', ['toast hangs over the edge', 'gravity tips it over', 'it starts to spin'], 'it falls while rotating'),
      'When toast slides over the edge of a table, gravity tips it forward, and it starts to spin as it falls.'),
    s3('home', 'kitchen', C[0], 'The Spin', '07:45 · KITCHEN', 'Physicist Robert Matthews worked out exactly how fast it spins, and how long it has before it hits the floor.',
       action='kitchen', callout={'at': 0.2, 'title': 'Robert Matthews, 1995', 'lines': ['European Journal of Physics', '"Tumbling toast, Murphy\'s Law…"']}),
    v(C[1], 'The Half Turn', '75 CM', compare('HOW FAR IT TURNS', {'label': 'time to fall 75 cm', 'value': '≈ 0.4 s', 'pose': 'stand'},
        {'label': 'turn in that time', 'value': '≈ ½ turn', 'gold': True, 'pose': 'run'}, 'butter starts up… ends down'),
      'From a typical table, about seventy-five centimetres high, toast falls for about four tenths of a second. That\'s only enough time for about half a turn.', stat='½ turn'),
    v(C[1], 'The Half Turn', 'THE MATHS', formula('t = √(2h ÷ g)', ['h = 0.75 m, g = 9.81 m/s²', 't ≈ 0.39 s'], 'half a turn: butter-side down'),
      'Half a turn means the buttered side, which started on top, ends up underneath.'),
    climax('home', 'wide', C[2], 'The Real Culprit', 'IT\'S THE TABLE', 'So it isn\'t the butter. The butter barely weighs anything. It\'s the height of the table.', 'It\'s the table.', action='walk_across'),
    v(C[2], 'The Real Culprit', '≈ 3 METRES', bars('TABLE HEIGHT vs LANDING', 'Matthews, 1995', [
        {'label': 'normal table', 'value': 0.75, 'display': '0.75', 'unit': 'm', 'pose': 'stand'},
        {'label': 'butter-up table', 'value': 3, 'display': '≈ 3', 'unit': 'm', 'pose': 'run', 'gold': True}], 'you\'d need a 3-metre table'),
      'To give toast time for a full turn and a butter-up landing, Matthews calculated you\'d need a table about three metres high.'),
    v(C[3], 'The Twist', 'IG NOBEL · 1996', number('1996', 'Ig Nobel Prize in Physics'),
      'The twist: this work won Matthews the Ig Nobel Prize in Physics, awarded for research that first makes people laugh, and then makes them think.',
      pose='idle', sting=True, actor={'action': 'stand', 'poses': [[0, 'idle'], [1.0, 'shock_recoil'], [3.0, 'present_diagram']]}),
    v(C[3], 'The Twist', 'SAVE YOUR TOAST', steps('HOW TO SAVE YOUR TOAST', ['see it sliding', 'push it off fast', 'it spins less'], 'more chance: butter-up'),
      'If it starts to slide, give it a quick push. Leaving the table faster, it has less time to tip and spin, and a better chance of landing butter-side up.'),
    end(['toast turns about half a turn', 'table height decides the landing', 'push it fast to save it'], 'milk in your coffee: now, or later?', 'should you add the milk to your coffee now, or later?'),
])

# ---------------------------------------------------------------- 008 coffee
ep('008-coffee-clock', 'The Coffee Clock: milk now or later?', 'Milk now or later? Newton has the answer ☕',
   'You have to wait 5 minutes before drinking. ☕ Milk now or later? Isaac Newton settled it in 1701.',
   '#science #physics #coffee #lifehack #didyouknow #shorts',
   ['Isaac Newton (1701), law of cooling', 'Rate of cooling ∝ temperature difference to the room'], [
    cold('home', 'kitchen', 'Hot coffee. But you have to wait five minutes.', [(0.15, '5 minutes.', 0)], actor={'action': 'kitchen'}),
    cold('study', 'ots', 'Milk now, or milk later?', [(0.05, 'Now?', 0), (0.5, 'Or later?', 1)], actor={'action': 'desk'}),
    vcold(number('1701', 'Isaac Newton\'s law of cooling'), 'The answer comes from a law Isaac Newton published in seventeen-oh-one.'),
    title('THE COFFEE CLOCK', 'four', 'And it changes how warm your coffee will be.'),
    v(C[0], 'Newton\'s Rule', 'HOT COOLS FASTER', formula('cooling rate ∝ (T − T room)', ['T = coffee temperature', 'bigger gap → faster cooling'], 'hot coffee cools fastest'),
      'Newton\'s law of cooling says a drink loses heat faster when it\'s much hotter than the room. The bigger the gap, the faster it cools.'),
    s3('home', 'kitchen', C[0], 'Newton\'s Rule', '08:05 · KITCHEN', 'So imagine coffee at ninety degrees, in a twenty-degree room, and a splash of cold milk.',
       action='kitchen', callout={'at': 0.2, 'title': 'The setup', 'lines': ['coffee 90 °C', 'room 20 °C', 'cold milk from the fridge']}),
    v(C[1], 'Two Choices', 'THE GAP', compare('THE TEMPERATURE GAP', {'label': 'black coffee', 'value': '70 °C gap', 'note': '90 °C in a 20 °C room', 'pose': 'stand'},
        {'label': 'milk added first', 'value': '≈ 55 °C gap', 'note': 'now about 75 °C', 'gold': True, 'pose': 'walk'}, 'smaller gap → slower cooling'),
      'Add the milk now, and the coffee drops to about seventy-five degrees. Its gap to the room shrinks from seventy degrees to fifty-five.'),
    v(C[1], 'Two Choices', 'WAITING', steps('WHY MILK FIRST WINS', ['milk lowers the temperature', 'the gap to the room shrinks', 'heat escapes more slowly'], 'warmer when you drink it'),
      'With a smaller gap, it loses heat more slowly while you wait. Add the milk at the end instead, and the black coffee has been losing heat at full speed.'),
    climax('home', 'kitchen', C[2], 'The Verdict', 'MILK FIRST', 'The verdict: if you have to wait, add the milk straight away.', 'Milk first.', action='kitchen'),
    v(C[3], 'The Twist', 'DRINK IT NOW?', number('0 minutes', 'drinking straight away?'),
      'The twist: if you drink it straight away, it makes no difference at all. Only the waiting matters.', pose='idle', stat='No difference', sting=True),
    end(['hot drinks cool fastest', 'waiting? milk first', 'drinking now? it doesn\'t matter'], 'how far away is the horizon?', 'how far away is the horizon?'),
])

# ---------------------------------------------------------------- 009 horizon
ep('009-edge-of-the-world', 'The Edge of the World: how far is the horizon?', 'How far away is the horizon? Closer than you think 🌊',
   'That line where the sky meets the sea? 🌊 From a beach it\'s only about 4.7 km away. Here\'s the maths.',
   '#science #maths #earth #horizon #didyouknow #shorts', ['Horizon distance d = √(2Rh), Earth radius R ≈ 6,371 km'], [
    cold('pier', 'cold', 'You stand at the edge of the sea and look out.', [(0.1, 'The edge.', 0)], actor={'action': 'walk_across'}),
    cold('rooftop', 'sky', 'How far away is that line where the sky meets the water?', [(0.35, 'How far?', 1)], sky='day'),
    vcold(number('4.7 km', 'the horizon, seen from a beach'), 'From a beach, it\'s only about four point seven kilometres away. Closer than most people think.'),
    title('THE EDGE OF THE WORLD', 'four', 'And the higher you climb, the less you gain.'),
    v(C[0], 'The Curve', 'R = 6,371 KM', steps('WHY THERE IS A HORIZON', ['Earth is a ball', 'its surface curves away', 'your view skims over it'], 'the horizon'),
      'Earth is a ball about six thousand three hundred and seventy kilometres in radius. Its surface curves away from you, and your line of sight skims over it.'),
    v(C[0], 'The Curve', 'THE RULE', formula('distance ≈ 3.57 × √height', ['height in metres → distance in km', 'from d = √(2 × R × h)'], 'R = Earth\'s radius'),
      'Geometry gives a neat rule. The distance in kilometres is about three point five seven times the square root of your eye height in metres.', stat='3.57 × √h'),
    v(C[1], 'Higher Up', 'CLIFF · PLANE', bars('HOW FAR YOU CAN SEE', 'ignoring the bending of light', [
        {'label': 'beach · 1.7 m', 'value': 4.7, 'unit': 'km', 'pose': 'stand'},
        {'label': 'cliff · 100 m', 'value': 36, 'display': '≈ 36', 'unit': 'km', 'pose': 'walk'},
        {'label': 'plane · 10,000 m', 'value': 357, 'display': '≈ 357', 'unit': 'km', 'pose': 'run', 'gold': True}], 'climb high, see far'),
      'From a hundred-metre cliff, you can see about thirty-six kilometres. From a plane at ten thousand metres, about three hundred and fifty-seven.'),
    s3('rooftop', 'wide', C[1], 'Higher Up', '18:20 · SUNSET', 'Every step higher widens your view. But there\'s a catch.', sky='sunset', action='stand_front'),
    climax('rooftop', 'sky', C[2], 'The Square Root', 'DOUBLE THE HEIGHT', 'Double your height, and you do not see twice as far.', 'Twice as far?', action='stand', sky='sunset'),
    v(C[2], 'The Square Root', '√2 ≈ 1.41', compare('THE SQUARE-ROOT CATCH', {'label': 'double your height', 'value': '× 2', 'pose': 'walk'},
        {'label': 'your view grows', 'value': '× 1.4', 'note': '√2 ≈ 1.41', 'gold': True, 'pose': 'stand'}, 'the square root slows you down'),
      'Because of the square root, doubling your height only stretches your view about one point four times.'),
    s3('pier', 'track', C[3], 'The Twist', 'BENDING LIGHT', 'The twist: the air bends light slightly around the curve of the Earth, so the real horizon is usually a few percent farther than the maths says.',
       action='walk_across', sting=True, hooks=[{'at': 0.7, 'text': 'A bit farther', 'stat': True, 'gold': True}]),
    end(['horizon ≈ 3.57 × √height km', 'beach: about 4.7 km', 'double height → view × 1.4'], 'which supermarket queue is really fastest?', 'which supermarket queue is really the fastest?'),
])

# ---------------------------------------------------------------- 010 queue
ep('010-queue-trap', 'The Queue Trap: why the other line is always faster', 'Why the OTHER queue is always faster (maths) 🛒',
   'You pick the shortest queue… and it stalls. 🛒 With 3 queues, your odds are only 1 in 3. Here\'s the fix.',
   '#maths #probability #queue #lifehack #didyouknow #shorts', ['J. D. C. Little (1961), A proof for the queuing formula L = λW, Operations Research'], [
    cold('street', 'cold', 'Three tills. Three queues.', [(0.15, 'Pick one.', 0)], actor={'action': 'walk_across'}),
    cold('street', 'macro', 'You pick the shortest one.', [(0.15, 'Shortest?', 1)], actor={'action': 'stand'}),
    vcold(number('1 in 3', 'chance your queue is the fastest'), 'But with three queues, your chance of being in the fastest one is just one in three.'),
    title('THE QUEUE TRAP', 'four', 'Here\'s why the other queue always seems faster.'),
    v(C[0], 'Bad Luck?', 'THREE LINES', steps('WHY YOUR LINE STALLS', ['one slow payment', 'everyone behind waits', 'other lines keep moving'], 'your line falls behind'),
      'In separate queues, one slow customer, a price check or a card that won\'t work, stops everyone behind them.'),
    s3('street', 'wide', C[0], 'Bad Luck?', '17:40 · RUSH HOUR', 'And with three lines, the odds are two in three that another line beats yours.',
       callout={'at': 0.2, 'title': 'Three queues', 'lines': ['yours fastest: 1 in 3', 'another faster: 2 in 3']}),
    v(C[1], 'One Line', 'THE SNAKE QUEUE', compare('THE BETTER SYSTEM', {'label': 'three separate queues', 'value': 'luck', 'note': 'stuck behind slow payments', 'pose': 'stand'},
        {'label': 'one shared queue', 'value': 'fair', 'note': 'next free till', 'gold': True, 'pose': 'walk'}, 'banks and airports use one line'),
      'Many banks and airports use one snaking queue that feeds every counter. Whoever is next goes to the next free till.'),
    v(C[1], 'One Line', 'LITTLE\'S LAW', formula('L = λ × W', ['L = people waiting', 'λ = arrivals per minute', 'W = average wait'], 'Little\'s Law · John Little, 1961'),
      'Queue scientists use Little\'s Law: the number of people waiting equals the arrival rate times the average wait.', stat='L = λW'),
    climax('street', 'climax', C[2], 'The Verdict', 'NO MORE STUCK', 'With one shared line, nobody gets stuck behind a single slow payment.', 'No more stuck.'),
    v(C[3], 'The Twist', 'FAIR, NOT FASTER', number('same average', 'but no unlucky line'),
      'The twist: a single queue doesn\'t make the average wait shorter. It makes it fair and predictable. Nobody gets the unlucky line.', pose='idle', stat='Fair, not faster', sting=True),
    end(['3 queues: 1 in 3 to be fastest', 'one shared line is fairest', 'Little\'s Law: L = λW'], 'why do traffic jams appear out of nowhere?', 'why do traffic jams appear out of nowhere?'),
])

# ---------------------------------------------------------------- 011 phantom jam
ep('011-phantom-jam', 'The Phantom Jam: traffic jams from nowhere', 'Traffic jams with NO cause? Scientists filmed one 🚗',
   'No accident. No roadworks. Still a jam. 🚗 In 2008, 22 cars on a circle showed why, and why jams move backwards.',
   '#science #physics #traffic #driving #didyouknow #shorts', ['Sugiyama et al. (2008), Traffic jams without bottlenecks, New Journal of Physics 10, 033001'], [
    cold('street', 'cold', 'No accident. No roadworks.', [(0.1, 'No accident.', 0)], actor={'action': 'walk_across'}),
    cold('street', 'wide', 'And yet, the traffic stops.', [(0.2, 'Stop.', 1)], actor={'action': 'stand_front', 'poses': [[0, 'idle'], [0.5, 'shock_recoil']]}),
    vcold(number('22 cars', 'one circle, about 230 metres around'), 'In two thousand and eight, Japanese scientists put twenty-two cars on a circular track to find out why.'),
    title('THE PHANTOM JAM', 'four', 'What they filmed was a traffic jam born from nothing.'),
    v(C[0], 'The Experiment', 'SUGIYAMA · 2008', steps('THE EXPERIMENT', ['22 drivers', 'a steady speed', 'a 230 m circle'], 'within minutes: a jam'),
      'The drivers were told to drive at a steady speed around a circle about two hundred and thirty metres long. Within minutes, a jam appeared on its own.'),
    s3('study', 'ots', C[0], 'The Experiment', '2008 · THE PAPER', 'Their study was titled: traffic jams without bottlenecks. The title says it all.', action='desk',
       callout={'at': 0.2, 'title': 'Sugiyama et al., 2008', 'lines': ['New Journal of Physics', '"Traffic jams without bottlenecks"']}),
    v(C[1], 'The Wave', 'ONE BRAKE', steps('HOW A PHANTOM JAM GROWS', ['one driver brakes a little', 'the next brakes harder', 'someone has to stop'], 'a stop-and-go wave'),
      'One driver brakes slightly. The driver behind reacts a moment later and brakes a little harder. A few cars back, someone has to stop.'),
    v(C[1], 'The Wave', 'AGAINST THE FLOW', compare('WHICH WAY IT MOVES', {'label': 'the cars', 'value': 'forward →', 'pose': 'run'},
        {'label': 'the jam wave', 'value': '← backward', 'gold': True, 'pose': 'stand'}, 'the jam travels against the traffic'),
      'Here\'s the strange part: the cars move forward, but the jam itself travels backwards, against the traffic.', stat='Backwards'),
    climax('street', 'climax', C[2], 'The Ghost', 'CAUSE LONG GONE', 'That\'s why you can hit a jam whose cause disappeared long before you arrived.', 'Cause long gone.'),
    v(C[3], 'The Twist', 'YOU CAN HELP', steps('HOW TO FIGHT IT', ['keep a steady gap', 'avoid hard braking', 'let the wave fade'], 'smooth drivers dissolve jams'),
      'The twist: you can help. Keeping a steady gap and avoiding sudden braking lets the wave fade, instead of grow.', sting=True),
    end(['tiny brakes grow into jams', 'jams travel backwards', 'steady gaps fade them'], 'why do you feel lighter in a lift going down?', 'why do you feel lighter in a lift that starts going down?'),
])

# ---------------------------------------------------------------- 012 lift scale
ep('012-lighter-in-the-lift', 'The Lift Scale: why you weigh less going down', 'You weigh LESS in a lift going down. Here\'s why 🛗',
   'Stand on a scale in a lift and watch the number change. 🛗 It\'s the same physics that makes astronauts float.',
   '#science #physics #gravity #space #didyouknow #shorts', ['Newton\'s second law: apparent weight N = m(g ± a)'], [
    cold('rooftop', 'wide', 'Stand on a scale in a lift.', [(0.15, 'Scale.', 0)], sky='night', actor={'action': 'stand_front'}),
    cold('home', 'wide', 'The lift starts going down, and suddenly you weigh less.', [(0.45, 'Lighter?', 1)], actor={'action': 'stand', 'poses': [[0, 'idle'], [1.0, 'shock_recoil']]}),
    vcold(number('−7 kg', 'on the scale, for a moment'), 'For a seventy-kilogram person, the scale can drop by about seven kilograms.'),
    title('THE LIFT SCALE', 'four', 'You haven\'t lost weight. The scale is telling you something else.'),
    v(C[0], 'The Push', 'WHAT IT MEASURES', steps('WHAT A SCALE MEASURES', ['gravity pulls you down', 'the floor pushes you up', 'the scale reads the push'], 'not your mass'),
      'A scale doesn\'t measure your mass directly. It measures how hard the floor pushes up on you.'),
    v(C[0], 'The Push', 'g ± a', formula('reading = m × (g ± a)', ['g = 9.81 m/s²', 'a = the lift\'s acceleration', 'speeding up: + going up, − going down'], 'steady speed: normal weight'),
      'When the lift speeds up downwards, the floor pushes less, so you read lighter. Speeding up upwards, you read heavier.'),
    v(C[1], 'The Numbers', '1 m/s²', bars('A 70 KG PERSON IN A LIFT', 'lift speeding up at 1 m/s²', [
        {'label': 'starting up', 'value': 77, 'display': '≈ 77', 'unit': 'kg', 'pose': 'stand'},
        {'label': 'steady speed', 'value': 70, 'unit': 'kg', 'pose': 'stand'},
        {'label': 'starting down', 'value': 63, 'display': '≈ 63', 'unit': 'kg', 'pose': 'walk', 'gold': True}], 'only while it speeds up or slows'),
      'With the lift accelerating at one metre per second squared, the scale shows about seventy-seven kilograms going up, and sixty-three going down.', stat='63 kg'),
    s3('rooftop', 'ots', C[1], 'The Numbers', 'STEADY SPEED', 'At a steady speed, in either direction, the scale reads exactly your normal weight.', sky='night'),
    climax('rooftop', 'sky', C[2], 'Free Fall', 'THE CABLE SNAPS', 'Now imagine the cable snaps, and the lift falls freely. The scale would read zero.', 'Zero.', action='stand', sky='storm', flashes=[0.5]),
    v(C[3], 'The Twist', 'ALWAYS FALLING', compare('WEIGHTLESS', {'label': 'a falling lift', 'value': '0 kg', 'note': 'the scale reads nothing', 'pose': 'run'},
        {'label': 'an astronaut in orbit', 'value': '0 kg', 'note': 'falling around Earth', 'gold': True, 'pose': 'stand'}, 'weightless means falling'),
      'The twist: that\'s exactly why astronauts feel weightless. They are not beyond gravity. They\'re falling around the Earth all the time.', stat='Always falling', sting=True),
    end(['scales measure the floor\'s push', 'speeding down → lighter', 'free fall → weightless'], 'why do frozen pipes burst?', 'why do frozen pipes burst?'),
])

# ---------------------------------------------------------------- 013 frozen pipes
ep('013-burst-pipe', 'The Burst Pipe: why frozen pipes split', 'Why frozen pipes burst where there\'s NO ice ❄️',
   'Water does something almost no other liquid does. ❄️ And the pipe usually splits where you\'d never guess.',
   '#science #physics #water #winter #lifehack #shorts', ['Ice is about 9% less dense than liquid water', 'Water is densest at about 4 °C'], [
    cold('rooftop', 'wide', 'A freezing winter night.', [(0.15, '−10 °C', 0)], sky='night', actor={'action': 'stand_front'}),
    cold('home', 'shower', 'By morning, a pipe has split open.', [(0.4, 'Crack.', 1)], actor={'action': 'shower', 'poses': [[0, 'idle'], [0.5, 'shock_recoil']]}),
    vcold(number('9%', 'how much water grows when it freezes'), 'The cause: water grows by about nine percent when it freezes.'),
    title('THE BURST PIPE', 'four', 'But the pipe usually splits somewhere surprising.'),
    v(C[0], 'Strange Water', 'ICE FLOATS', compare('FREEZING', {'label': 'most liquids', 'value': 'shrink', 'note': 'when they freeze', 'pose': 'stand'},
        {'label': 'water', 'value': '+ 9%', 'note': 'expands when it freezes', 'gold': True, 'pose': 'walk'}, 'that\'s why ice floats'),
      'Most liquids shrink when they freeze. Water does the opposite. Ice takes up about nine percent more space, which is why ice floats.', stat='+9%'),
    v(C[0], 'Strange Water', '4 °C', formula('densest water: 4 °C', ['colder than 4 °C → water expands', 'freezing → about 9% bigger'], 'lakes freeze from the top down'),
      'Water is actually densest at about four degrees Celsius. Colder than that, it starts to expand.'),
    s3('home', 'kitchen', C[1], 'The Trap', 'CLOSED PIPE', 'Inside a pipe, the growing ice has nowhere to go.', action='kitchen',
       callout={'at': 0.2, 'title': 'In a closed pipe', 'lines': ['ice forms in the coldest spot', 'water trapped behind it', 'nowhere to escape']}),
    v(C[1], 'The Trap', 'PRESSURE', steps('HOW THE PIPE BURSTS', ['ice plugs the pipe', 'water trapped by the tap', 'pressure builds'], 'the pipe splits'),
      'The ice forms a plug. Water is trapped between the ice and the closed tap, and as more ice grows, the pressure on that water climbs.'),
    climax('street', 'climax', C[2], 'The Break', 'PRESSURE', 'Until finally, the pipe gives way.', 'Pressure.', flashes=[2.0]),
    v(C[3], 'The Twist', 'NO ICE THERE', number('no ice here', 'where the pipe usually splits'),
      'The twist: the pipe usually bursts where there is no ice at all, in the trapped water between the ice and the tap.', pose='idle', stat='No ice there', sting=True),
    s3('home', 'kitchen', C[3], 'The Twist', 'DRIP, DRIP', 'That\'s why letting a tap drip on very cold nights helps. It gives the pressure somewhere to escape.', action='kitchen'),
    end(['water grows ~9% as ice', 'trapped water builds pressure', 'a dripping tap relieves it'], 'why does a straw look broken in water?', 'why does a straw look broken in a glass of water?'),
])

# ---------------------------------------------------------------- 014 broken straw
ep('014-broken-straw', 'The Broken Straw: why water bends light', 'Why a straw looks BROKEN in water (and pools lie) 🥤',
   'Put a straw in water and it snaps in two. 🥤 Same reason a pool is deeper than it looks.',
   '#science #physics #light #optics #didyouknow #shorts', ['Snell\'s law of refraction', 'Refractive index of water ≈ 1.33'], [
    cold('home', 'kitchen', 'Put a straw in a glass of water.', [(0.15, 'Look.', 0)], actor={'action': 'kitchen'}),
    cold('home', 'wide', 'It looks snapped in two.', [(0.2, 'Broken?', 1)], actor={'action': 'stand', 'poses': [[0, 'inspect_prop']], 'fx': [{'t': 0.4, 'type': '?'}]}),
    vcold(number('1.33', 'the number that bends light'), 'The trick is hidden in one number: one point three three.'),
    title('THE BROKEN STRAW', 'four', 'And the same trick makes swimming pools lie to you.'),
    v(C[0], 'Slow Light', 'n = 1.33', compare('LIGHT SLOWS DOWN', {'label': 'light in air', 'value': '300,000 km/s', 'pose': 'run'},
        {'label': 'light in water', 'value': '≈ 225,000 km/s', 'note': '1.33 times slower', 'gold': True, 'pose': 'walk'}, 'water slows light down'),
      'Light travels about a third more slowly in water than in air. Water\'s refractive index is about one point three three.'),
    v(C[0], 'Slow Light', 'REFRACTION', steps('WHY IT BENDS', ['light leaves the water', 'it changes speed', 'so it changes direction'], 'refraction'),
      'When light crosses from water into air, it speeds up and changes direction. That bend is called refraction.'),
    v(C[1], 'The Brain\'s Mistake', 'SNELL\'S LAW', formula('n₁ sin θ₁ = n₂ sin θ₂', ['Snell\'s law', 'water n = 1.33 · air n = 1.00'], 'light bends at the surface'),
      'Snell\'s law describes exactly how much it bends.'),
    s3('home', 'wide', C[1], 'The Brain\'s Mistake', 'STRAIGHT LINES', 'But your brain assumes light always travels in straight lines, so it places the underwater part of the straw in the wrong spot.'),
    climax('pier', 'track', C[2], 'The Illusion', 'WATER LIES', 'The straw isn\'t broken. Your brain has been fooled.', 'Water lies.'),
    v(C[3], 'The Twist', 'POOL DEPTH', bars('HOW DEEP IS THE POOL?', 'looking straight down', [
        {'label': 'how deep it looks', 'value': 1.5, 'unit': 'm', 'pose': 'stand'},
        {'label': 'how deep it really is', 'value': 2.0, 'display': '≈ 2', 'unit': 'm', 'pose': 'run', 'gold': True}], 'real depth ≈ looks × 1.33'),
      'The twist: the same effect makes pools look shallower than they are. A pool that looks one and a half metres deep is really about two metres.', stat='Deeper than it looks', sting=True),
    end(['light slows down in water', 'it bends at the surface', 'pools look about ¾ as deep'], 'are you breathing Julius Caesar\'s last breath?', 'are you breathing Julius Caesar\'s last breath?'),
])

# ---------------------------------------------------------------- 015 caesar
ep('015-caesars-last-breath', 'Caesar\'s Last Breath', 'You just breathed in part of Caesar\'s last breath 🏛️',
   'Breathe in. 🏛️ The maths says one molecule from Julius Caesar\'s final breath is probably in your lungs right now.',
   '#science #maths #history #chemistry #didyouknow #shorts', ['Sam Kean (2017), Caesar\'s Last Breath', 'Avogadro\'s number; mass of the atmosphere ≈ 5 × 10¹⁸ kg'], [
    cold('rooftop', 'sky', 'Breathe in.', [(0.15, 'Breathe in.', 0)], sky='day'),
    vcold(number('44 BC', 'Julius Caesar\'s final breath'), 'In forty-four BC, Julius Caesar took his final breath.'),
    cold('rooftop', 'wide', 'Is some of that same air inside your lungs right now?', [(0.45, 'Right now?', 1)], sky='sunset', actor={'action': 'stand_front'}),
    title('CAESAR\'S LAST BREATH', 'four', 'The maths says: almost certainly.'),
    v(C[0], 'One Breath', '½ LITRE', compare('COUNTING MOLECULES', {'label': 'one breath', 'value': '≈ 10²²', 'note': 'about half a litre of air', 'pose': 'stand'},
        {'label': 'the whole atmosphere', 'value': '≈ 10⁴⁴', 'gold': True, 'pose': 'walk'}, 'both numbers are gigantic'),
      'One breath holds about half a litre of air: roughly ten to the power of twenty-two molecules.'),
    s3('rooftop', 'sky', C[0], 'One Breath', 'THE WHOLE SKY', 'The whole atmosphere holds about ten to the power of forty-four molecules. A one, followed by forty-four zeros.', sky='day'),
    v(C[1], 'The Mixing', '2,000 YEARS', steps('WHERE HIS BREATH WENT', ['he breathes out', 'winds mix it for centuries', 'spread through all the air'], 'everywhere'),
      'Over two thousand years, the winds have mixed the molecules of that final breath evenly through the entire atmosphere.'),
    v(C[1], 'The Mixing', 'THE ESTIMATE', formula('10²² × (10²² ÷ 10⁴⁴) ≈ 1', ['his breath × your share of the air', '= about 1 molecule'], 'an estimate, not a measurement'),
      'Each breath you take is a tiny share of the atmosphere. Multiply that share by the molecules in his breath, and you get about one.', stat='≈ 1'),
    climax('rooftop', 'wide', C[2], 'The Answer', 'ABOUT ONE', 'So, on average, every breath you take contains about one molecule from Caesar\'s last.', 'About one.', action='stand_front', sky='sunset'),
    v(C[3], 'The Twist', 'HUGE × TINY', number('≈ 1', 'huge × tiny = almost exactly one'),
      'The twist: the numbers are so enormous and so tiny that they cancel out to almost exactly one, and the same is true for almost any breath from long ago.', pose='idle', sting=True),
    end(['one breath ≈ 10²² molecules', 'the atmosphere ≈ 10⁴⁴', 'each breath: ~1 of Caesar\'s'], 'how many times can you fold a piece of paper?', 'how many times can you fold a piece of paper?'),
])

if __name__ == '__main__':
    import sys; sys.path.insert(0, ROOT); import writer
    for e in EPS:
        p = writer.validate(e); w = sum(len(b['vo'].split()) for b in e['beats'])
        print(e['id'], len(e['beats']), 'beats', w, 'words', p or 'OK')
        json.dump(e, open(f"{ROOT}/episodes/{e['id']}.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

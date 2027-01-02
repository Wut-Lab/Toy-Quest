# The music and sound effects: original 8-bit style tunes, written here as notes.
# blender -b --factory-startup --python music.py
#   -> assets\music.json                         the notes and sounds; the web page plays these itself (sound.js), so there is nothing big to load
#   -> assets\audio\*.ogg (tunes) and *.wav      the same, recorded for Godot (copied to game_versions\v2\godot\audio)
# A tune is made of eight-bar parts. A bar has 16 steps; in a melody "D5:6" is a D that lasts 6 steps and r is a rest.
import sys, os, json, math, wave
import numpy as np
OUT = r'C:\BlenderAndAI'; SR = 32000; NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def midi(n): return 12*(int(n[-1])+1)+NOTE[n[0]]+n.count('#')-n[1:].count('b')
def mel(text):                                       # -> one list of (step, length, note) for each bar
    out = []
    for bar in text.split('|'):
        t, ev = 0, []
        for tok in bar.split():
            n, l = tok.split(':'); l = int(l); n != 'r' and ev.append((t, l, midi(n))); t += l
        assert t == 16, (bar, t); out.append(ev)
    assert len(out) == 8, len(out); return out
QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'maj7': (0, 4, 7, 11)}
def chord(c):                                        # -> pitch class of the root, intervals
    n = 2 if c[1:2] in ('#', 'b') else 1; return (NOTE[c[0]]+(c[1:2] == '#')-(c[1:2] == 'b' and n == 2)) % 12, QUAL[c[n:]]
def near(pc, at): return at+((pc-at+6) % 12)-6      # that note, as close as possible to "at"
def tones(c, at): r, q = chord(c); return sorted(near((r+i) % 12, at) for i in q)
def under(bar, chords, low=3):                       # a second voice: the next chord tone below, on the longer notes
    out = []
    for s, l, n in bar:
        if l >= 4:
            r, q = chord(chords[min(len(chords)-1, s*len(chords)//16)]); m = n-low
            while (m-r) % 12 not in q: m -= 1
            out.append((s, l, m))
    return out

# ------------------------------------------------ the tunes
T = {}
T['town'] = dict(bpm=80, swing=.6, form='A A2 B A C', parts={
 'A': ('Fmaj7 Dm7 Gm7 C7 Am7 Dm7 Gm7,C7 F', 'C5:6 A4:2 C5:4 F5:4 | E5:4 D5:4 A4:8 | Bb4:6 A4:2 Bb4:4 D5:4 | C5:12 r:4 | C5:6 A4:2 C5:4 G5:4 | F5:4 E5:2 D5:2 A4:8 | Bb4:4 D5:4 C5:4 E5:4 | F5:12 r:4'),
 'A2': ('Fmaj7 Dm7 Gm7 C7 Am7 Dm7 Gm7,C7 F', 'C5:4 D5:2 C5:2 A4:4 F5:4 | E5:2 F5:6 D5:8 | D5:4 Bb4:4 G4:4 Bb4:4 | C5:8 E5:4 C5:4 | A4:4 C5:4 G5:6 E5:2 | F5:8 D5:4 A4:4 | Bb4:4 A4:2 G4:2 E4:4 G4:4 | F4:12 r:4'),
 'B': ('Bb C Am Dm Bb C F C7', 'D5:8 F5:8 | E5:4 D5:4 C5:8 | C5:8 E5:8 | D5:4 C5:4 A4:8 | Bb4:4 D5:4 F5:4 D5:4 | E5:6 F5:2 G5:8 | A5:8 F5:4 C5:4 | E5:4 D5:4 C5:4 Bb4:4'),
 'C': ('Dm7 Am7 Bb F Gm7 Am7 Bb C7', 'r:4 A4:4 D5:4 F5:4 | E5:12 C5:4 | r:4 F4:4 Bb4:4 D5:4 | C5:12 A4:4 | r:4 G4:4 Bb4:4 D5:4 | C5:8 E5:8 | D5:6 C5:2 Bb4:4 G4:4 | C5:12 r:4')})
T['station'] = dict(bpm=112, swing=.5, form='A A2 B A C B A2', parts={
 'A': ('G G C G Em Am D G', 'D5:2 D5:2 B4:4 D5:4 G5:4 | B5:6 A5:2 G5:8 | E5:2 E5:2 C5:4 E5:4 A5:4 | G5:6 F#5:2 D5:8 | E5:4 G5:4 B5:4 G5:4 | A5:6 G5:2 E5:8 | F#5:2 F#5:2 A5:4 F#5:4 D5:4 | G5:8 r:8'),
 'A2': ('G G C G Em Am D G', 'D5:2 D5:2 B4:4 D5:4 G5:4 | B5:6 A5:2 G5:8 | E5:2 E5:2 C5:4 E5:4 A5:4 | D5:6 E5:2 D5:8 | E5:2 F#5:2 G5:4 E5:4 B4:4 | C5:4 E5:4 A5:4 G5:4 | F#5:4 E5:4 D5:4 F#5:4 | G5:12 r:4'),
 'B': ('C D Bm Em C D G G7', 'E5:4 E5:2 F#5:2 G5:8 | F#5:4 F#5:2 G5:2 A5:8 | D5:4 F#5:4 B5:6 A5:2 | G5:12 r:4 | C5:2 D5:2 E5:4 G5:4 E5:4 | A5:4 F#5:4 D5:8 | B4:2 D5:2 G5:4 B5:4 D6:4 | B5:8 r:8'),
 'C': ('Em D C G Am Em Am D7', 'B5:3 r:1 B5:12 | A5:3 r:1 A5:12 | G5:3 r:1 G5:8 E5:4 | D5:12 r:4 | C5:4 E5:4 A5:8 | B5:4 G5:4 E5:8 | A5:4 G5:4 E5:4 C5:4 | D5:8 F#5:8')})
T['path'] = dict(bpm=132, swing=.5, form='A A2 B A C C2 B A2', parts={
 'A': ('D G C D Bm G A D', 'D5:6 E5:2 F#5:4 A5:4 | G5:6 F#5:2 D5:8 | C5:6 D5:2 E5:4 G5:4 | F#5:12 r:4 | B4:6 C#5:2 D5:4 F#5:4 | G5:4 B5:6 A5:2 G5:4 | A5:6 G5:2 E5:4 C#5:4 | D5:12 r:4'),
 'A2': ('D G C D Bm G A D', 'D5:6 E5:2 F#5:4 A5:4 | G5:6 F#5:2 D5:8 | C5:6 D5:2 E5:4 G5:4 | F#5:8 D5:4 A5:4 | B5:6 A5:2 F#5:8 | G5:6 F#5:2 D5:4 B4:4 | C#5:4 E5:4 A5:4 C#6:4 | D6:12 r:4'),
 'B': ('Bb C D D Bb C A A7', 'F5:6 D5:2 Bb4:4 D5:4 | E5:6 C5:2 G4:4 C5:4 | F#5:3 G5:3 F#5:2 D5:8 | A4:4 D5:4 F#5:8 | D5:4 F5:4 Bb5:6 A5:2 | G5:8 E5:4 C5:4 | A5:3 G5:3 E5:2 C#5:8 | E5:4 C#5:4 A4:4 C#5:4'),
 'C': ('G D Em Bm G D Em A', 'B4:8 D5:4 G5:4 | F#5:6 E5:2 D5:8 | G5:4 F#5:4 E5:4 B4:4 | D5:12 r:4 | B4:4 C#5:2 D5:2 G5:8 | A5:6 F#5:2 D5:8 | E5:4 G5:4 B5:4 G5:4 | A5:12 r:4')})
T['path']['parts']['C2'] = T['path']['parts']['C']
# the path's tune again, but in minor, faster and driven on: the same first notes, the same rhythm, the same way home
T['battle'] = dict(bpm=168, swing=.5, form='I A A2 B A2 C B A A2 C', parts={
 'I': ('Dm Dm Bb A Dm F C A7', 'r:16 | r:16 | r:16 | r:16 | D5:12 r:4 | F5:12 r:4 | E5:12 r:4 | A4:2 C#5:2 E5:2 A5:2 C#6:8'),
 'A': ('Dm Gm C Dm Bb Gm A Dm', 'D5:6 E5:2 F5:4 A5:4 | G5:6 F5:2 D5:8 | C5:6 D5:2 E5:4 G5:4 | F5:8 E5:2 F5:2 E5:2 D5:2 | Bb4:6 C5:2 D5:4 F5:4 | G5:4 Bb5:6 A5:2 G5:4 | A5:6 G5:2 E5:4 C#5:4 | D5:8 A4:2 C5:2 D5:2 E5:2'),
 'A2': ('Dm Gm C Dm Bb Gm A Dm', 'D5:6 E5:2 F5:4 A5:4 | G5:6 F5:2 D5:8 | C5:6 D5:2 E5:4 G5:4 | F5:4 D5:4 A5:8 | Bb5:6 A5:2 F5:8 | G5:6 F5:2 D5:4 Bb4:4 | C#5:4 E5:4 A5:4 C#6:4 | D6:8 r:8'),
 'B': ('Bb C Dm Dm Bb C A A7', 'F5:2 D5:2 F5:2 Bb5:6 A5:2 F5:2 | G5:2 E5:2 G5:2 C6:6 Bb5:2 G5:2 | A5:3 F5:3 A5:2 D6:8 | A5:2 G5:2 F5:2 E5:2 D5:8 | F5:2 D5:2 F5:2 Bb5:6 A5:2 F5:2 | G5:2 E5:2 G5:2 C6:6 D6:2 C6:2 | C#6:3 A5:3 E5:2 A5:8 | E5:2 F5:2 E5:2 C#5:2 A4:4 C#5:4'),
 'C': ('Dm Dm Bb Bb Gm Gm A A7', 'D5:3 r:3 D5:2 F5:4 D5:4 | A4:3 r:3 A4:2 C5:4 A4:4 | D5:3 r:3 D5:2 F5:4 Bb5:4 | A5:8 F5:8 | G5:3 r:3 G5:2 Bb5:4 G5:4 | D5:3 r:3 D5:2 G5:4 Bb5:4 | A5:2 C#5:2 E5:2 A5:2 G5:2 E5:2 C#5:2 E5:2 | A5:4 A5:4 C#6:4 E6:4')})

# the dark forest: slow and quiet, one beat a second, like a clock; now and then you hear it tick. D is nearly empty, B is a chime, and A begins like the path's tune
T['forest'] = dict(bpm=60, swing=.5, form='D A B C A2 B', parts={
 'D': ('Dm Am7 Bbmaj7 F Gm7 Dm Bbmaj7 A7', 'r:16 | E5:8 r:8 | r:16 | C5:8 r:8 | r:16 | A4:8 F4:8 | r:16 | E4:8 C#5:8'),
 'A': ('Dm Bbmaj7 F Am7 Dm Gm7 Bbmaj7 A', 'D5:6 E5:2 F5:8 | A5:10 F5:6 | C5:12 r:4 | G5:6 E5:10 | D5:6 E5:2 F5:8 | D5:8 Bb4:8 | A4:4 D5:4 F5:8 | E5:12 r:4'),
 'A2': ('Dm Bbmaj7 F Am7 Dm Bbmaj7 Gm7 A7', 'D5:6 E5:2 F5:8 | A5:10 F5:6 | C5:12 r:4 | G5:6 E5:10 | F5:6 E5:2 D5:8 | A4:8 F5:8 | Bb4:4 D5:4 G5:8 | C#5:12 r:4'),
 'B': ('Dm Dm Bbmaj7 Bbmaj7 Gm7 Gm7 A A7', 'r:8 A5:4 D5:4 | r:8 A5:4 E5:4 | r:8 A5:4 F5:4 | r:8 D5:8 | r:8 G5:4 D5:4 | r:8 F5:4 Bb4:4 | r:8 E5:4 A4:4 | C#5:12 r:4'),
 'C': ('Fmaj7 C Dm7 Am7 Bbmaj7 F Gm7 A7', 'A4:6 C5:2 E5:8 | G5:12 E5:4 | F5:6 E5:2 D5:8 | C5:12 r:4 | D5:6 F5:2 A5:8 | G5:4 F5:4 C5:8 | Bb4:8 D5:8 | E5:8 C#5:8')})

# ------------------------------------------------ who plays what: wave (p12, p25, p50 = pulses, tri), volume, attack, decay, sustain, release, low-pass, echo, vibrato
def ch(w, v, a=.004, d=.12, s=.6, r=.05, lp=0, echo=0, vib=0): return dict(w=w, v=v, a=a, d=d, s=s, r=r, lp=lp, echo=echo, vib=vib)
BAND = {
 'town': dict(lead=ch('p50', .17, .015, .25, .55, .10, 2400, .30, 5), second=ch('tri', .16, .02, .3, .6, .12), arp=ch('p25', .055, .004, .12, .25, .08, 1800, .2), bass=ch('tri', .34, .008, .3, .6, .08), drum=ch('drum', .30)),
 'station': dict(lead=ch('p25', .16, .006, .14, .55, .05, 4200, .2, 6), second=ch('p50', .07, .01, .15, .6, .06, 2600), arp=ch('p25', .055, .003, .06, .2, .03, 3000), bass=ch('tri', .36, .004, .14, .6, .04), drum=ch('drum', .36)),
 'path': dict(lead=ch('p25', .17, .005, .15, .62, .06, 5200, .22, 7), second=ch('p50', .08, .006, .15, .6, .06, 3200), arp=ch('p12', .06, .003, .07, .3, .03, 3600), bass=ch('tri', .38, .004, .15, .65, .04), drum=ch('drum', .40)),
 'battle': dict(lead=ch('p25', .17, .003, .10, .65, .04, 6500, .16, 8), second=ch('p50', .085, .004, .10, .6, .04, 4000), arp=ch('p12', .055, .002, .05, .25, .02, 4200), bass=ch('p50', .15, .003, .08, .6, .03, 900), drum=ch('drum', .46)),
 'forest': dict(lead=ch('tri', .30, .03, .9, .55, .9, 3200, .34, 5), second=ch('tri', .12, .06, .8, .6, .9, 1800), arp=ch('tri', .11, .006, .35, .12, .8, 2600, .35), pad=ch('p50', .040, 1.1, 1.5, .8, 1.6, 620), bass=ch('tri', .32, .05, 1.5, .7, .9), drum=ch('drum', .30, echo=.22))}
GAIN = {'town': .80, 'station': .80, 'path': .68, 'battle': .85, 'forest': .58}                 # evens out how loud they are
DRUMS = 'kshcCio'                                    # kick, snare, hat, chuff and loud chuff of a steam engine, the tick and the tock of a clock; stored in place of a note
def beat(text): return [(i, 1, DRUMS.index(c)) for row in text.split('/') for i, c in enumerate(row.replace(' ', '')) if c != '.']
def backing(tune, part, bar, c, last):               # arp, bass and drums of one bar; c = its chords (one or two)
    arp, bass = [], []; at = lambda s: c[min(len(c)-1, s*len(c)//16)]
    root = lambda s, near_=40: near(chord(at(s))[0], near_); fifth = lambda s: root(s)+7 if root(s) < 41 else root(s)-5
    if tune == 'town':
        for i, k in enumerate((0, 1, 2, 3, 2, 1, 2, 1)): t = tones(at(i*2), 62); arp.append((i*2, 2, (t+[t[0]+12])[k]))
        bass = [(0, 6, root(0, 41)), (8, 4, fifth(8) if len(c) == 1 else root(8, 41)), (12, 3, root(12, 41))]
        drum = beat('k.........k..... / ....s.......s... / ..h...h...h...h.') if part != 'C' else beat('k............... / ..h...h...h...h.')
    elif tune == 'station':
        for s in (2, 6, 10, 14): arp += [(s, 2, n) for n in tones(at(s), 65)[-2:]]
        bass = [(0, 3, root(0, 43)), (4, 3, root(4, 43)), (8, 3, fifth(8)), (12, 3, fifth(12))]
        drum = beat('k.......k....... / ....s.......s... / C.ccC.ccC.ccC.cc') if not last else beat('k.......k.k.k... / ....s.......ssss / C.ccC.ccC.c.....')
    elif tune == 'path':
        soft = part == 'C'
        for s in ((0, 4, 8, 12) if soft else (0, 2, 3, 4, 6, 7, 8, 10, 11, 12, 14, 15)): t = tones(at(s), 59); arp.append((s, 3 if soft else 1, t[(s//4) % 3]))
        bass = [(0, 7, root(0)), (8, 7, fifth(8))] if soft else [(0, 5, root(0)), (6, 2, root(6)), (8, 4, fifth(8)), (12, 3, root(12))]
        drum = beat('k.......k....... / ..h...h...h...h.') if soft else beat('k.....k.k....... / ....s.......s.ss / h.h.h.h.h.h.h.h.') if not last else beat('k.....k.k...k... / ....s...s.sss.ss')
    elif tune == 'forest':
        steps = (0, 6, 12) if part in 'BD' else (0, 2, 4, 6, 8, 10, 12, 14)
        for i, s in enumerate(steps): t = tones(at(s), 64); arp.append((s, 2, (t+[t[0]+12])[(0, 2, 1, 3, 2, 1, 2, 1)[i]]))
        bass = [(0, 15, root(0, 41))]; drum = beat('i...o...i...o...') if (part == 'B' and bar in (0, 1, 4, 5)) or (part == 'D' and bar in (2, 6)) else beat('........i...o...') if part == 'A' and last else []
    else:
        for s in range(16): t = tones(at(s), 62); arp.append((s, 1, (t+[t[0]+12, t[1]+12])[(0, 1, 2, 3)[s % 4]]))
        r_ = root(0, 38); bass = [(s, 2, r_+k) for s, k in zip(range(0, 16, 2), (0, 0, 12, 0, 10, 0, 7, 10 if chord(c[0])[1][1] == 3 else 12))]
        drum = beat('k...k...k...k... / ....s.......s... / h.hhh.hhh.hhh.hh') if not last else beat('k...k...k.k.k.k. / ....s...s.s.ssss')
        if part == 'I': drum = beat('k...k...k...k... / h.h.h.h.h.h.h.h.') if not last else beat('k...k...k...k... / ....s.s.s.ssssss')
    return arp, bass, drum
b36 = lambda n: '0123456789abcdefghijklmnopqrstuvwxyz'[n]
def pack(ev): return ''.join(b36(s)+b36(l)+b36(n//36)+b36(n % 36) for s, l, n in sorted(ev))
SONG, EVENTS = {}, {}
for name, t in T.items():
    ev = {k: [] for k in BAND[name]}; form = t['form'].split(); clash = 0; strong = 0
    for i, part in enumerate(form):
        chords, m = t['parts'][part]; chords = [c.split(',') for c in chords.split()]; m = mel(m); assert len(chords) == 8
        base = part.rstrip('2')
        for b in range(8):
            a, bs, dr = backing(name, base, b, chords[b], b == 7); ev['arp'].append(a); ev['bass'].append(bs); ev['drum'].append(dr); ev['lead'].append(m[b]); 'pad' in ev and ev['pad'].append([(0, 15, n) for n in tones(chords[b][0], 55)])      # (a pad: the whole chord, swelling slowly)
            two = {'town': part in ('B', 'A2'), 'station': part in ('B', 'C'), 'path': part in ('A2', 'B', 'C2'), 'battle': part in ('A2', 'B', 'I'), 'forest': part in ('A2', 'C')}[name]
            ev['second'].append(under(m[b], chords[b]) if two else [])
            for s, l, n in m[b]:
                if s % 8 == 0 and l >= 4: r, q = chord(chords[b][min(len(chords[b])-1, s*len(chords[b])//16)]); strong += 1; clash += (n-r) % 12 not in q+(2, 9)
    bars = len(form)*8; EVENTS[name] = ev; song = {'bpm': t['bpm'], 'swing': t['swing'], 'bars': bars, 'gain': GAIN[name], 'ch': []}
    for k, inst in BAND[name].items():
        packed = [pack(e) for e in ev[k]]; uniq = list(dict.fromkeys(packed)); song['ch'].append({**inst, 'bar': uniq, 'at': [uniq.index(p) for p in packed]})
    SONG[name] = song; print('TUNE', name, bars, 'bars', round(bars*240/t['bpm'], 1), 's; long melody notes off the chord:', clash, 'of', strong)

# ------------------------------------------------ sound effects: [wave, from Hz, to Hz, start, length, volume] or [drum, start, volume]
f = lambda n: round(440*2**((midi(n)-69)/12), 1)
def run(w, notes, step, long, v, t0=0): return [[w, f(n), f(n), round(t0+i*step, 3), step*.95 if i < len(notes)-1 else long, v] for i, n in enumerate(notes)]
FX = {
 'step': [['tri', 175, 92, 0, .045, .15]], 'step2': [['tri', 150, 80, 0, .045, .15]],      # one for each foot: short and low, as you hear them all the time
 'jump': [['p25', 260, 540, 0, .14, .13]], 'land': [['tri', 150, 70, 0, .08, .30], ['t', 0, .16]], 'swing': [['w', 0, .22]],
 'bonk': [['tri', 420, 90, 0, .13, .55], ['p50', 210, 90, 0, .07, .14]], 'talk': run('p25', ['C5', 'E5', 'D5'], .065, .06, .09), 'click': [['p50', 900, 900, 0, .03, .07]],
 'gold': run('p25', ['B5', 'E6'], .08, .28, .13), 'buy': run('p25', ['E5', 'G5', 'C6'], .07, .2, .12), 'item': run('p25', ['G4', 'B4', 'D5', 'G5'], .09, .4, .14)+run('p50', ['D4', 'G4', 'B4', 'D5'], .09, .4, .07),
 'level': run('p25', ['C5', 'E5', 'G5', 'C6', 'G5', 'C6'], .09, .5, .14)+run('p50', ['G4', 'C5', 'E5', 'G5', 'E5', 'G5'], .09, .5, .07),
 'upgrade': run('p25', ['G4', 'C5', 'E5', 'G5', 'E5', 'G5', 'C6', 'E6'], .1, .16, .14)+run('p25', ['D6', 'E6'], .16, .16, .14, .92)+run('p25', ['G6'], .1, 1.0, .13, 1.26)+run('p50', ['E4', 'G4', 'C5', 'E5', 'C5', 'E5', 'G5', 'C6'], .1, .16, .08)+run('p50', ['B5', 'C6'], .16, .16, .08, .92)+run('p50', ['E6'], .1, 1.0, .07, 1.26)+run('tri', ['C3', 'G3', 'C3', 'G3'], .2, .2, .35)+run('tri', ['G3', 'G3', 'C3'], .16, 1.0, .35, .92),
 'build': [['tri', 300, 160, 0, .06, .5], ['s', 0, .2], ['tri', 300, 160, .16, .06, .5], ['s', .16, .2], ['tri', 340, 180, .32, .06, .5], ['s', .32, .2]]+run('p25', ['D5', 'A5', 'D6'], .08, .35, .12, .5),
 'door': [['tri', 210, 130, 0, .10, .45], ['tri', 120, 80, .14, .14, .5], ['t', .14, .3]], 'start': run('p25', ['D5', 'F5', 'A5', 'D5', 'F5', 'A5', 'D6'], .05, .22, .13)+[['s', 0, .3], ['s', .3, .5]],
 'hit': [['p50', 260, 80, 0, .12, .16], ['s', 0, .5]], 'big': [['p50', 380, 50, 0, .26, .20], ['tri', 160, 45, 0, .3, .6], ['s', 0, .7], ['s', .07, .4]], 'miss': [['p12', 640, 980, 0, .09, .11], ['w', 0, .2]],
 'brace': [['tri', 260, 420, 0, .16, .4], ['p12', 520, 840, 0, .16, .05]], 'heal': run('p25', ['C6', 'E6', 'G6'], .07, .25, .07), 'dizzy': [['p25', 520, 760, 0, .12, .1], ['p25', 760, 520, .12, .12, .1], ['p25', 520, 700, .24, .12, .08]],
 'win': run('p25', ['D5', 'E5', 'F#5', 'A5', 'F#5', 'A5'], .13, .15, .15)+run('p25', ['D6'], .1, .9, .15, .8)+run('p50', ['A4', 'C#5', 'D5', 'F#5', 'D5', 'F#5'], .13, .15, .08)+run('p50', ['F#5'], .1, .9, .08, .8)+run('tri', ['D3', 'A3', 'D3', 'A3', 'D3', 'A3'], .13, .15, .35)+run('tri', ['D3'], .1, .9, .35, .8),
 'lose': run('p25', ['A4', 'G4', 'F4', 'E4'], .24, .3, .13)+run('p25', ['D4'], .1, .8, .13, .98)+run('tri', ['D3', 'C3', 'Bb2', 'A2'], .24, .3, .35)+run('tri', ['D3'], .1, .8, .35, .98),
 'cannon': [['p50', 700, 120, 0, .07, .16], ['tri', 210, 38, .01, .38, .75], ['s', 0, .8], ['s', .06, .35]],
 'wind': [e for i in range(9) for e in (['p50', 1500, 1100, round(i*.17, 2), .018, .10], ['tri', 330, 200, round(i*.17+.05, 2), .05, .28])]+run('tri', ['D5', 'A4', 'B4', 'E4'], .34, 1.1, .42, 1.75)+run('p12', ['D6', 'A5', 'B5', 'E5'], .34, 1.1, .035, 1.75),      # ratchet, then a chime
 'splash': [['w', 0, .55], ['s', .02, .40], ['tri', 320, 80, 0, .16, .45], ['tri', 420, 760, .20, .07, .16], ['tri', 520, 900, .31, .06, .12]],
 'coo': [['tri', 430+14*i, 380, round(i*.045, 3), .028, .34] for i in range(6)]+[['tri', 400, 640, .30, .20, .62], ['tri', 640, 500, .50, .34, .55], ['p12', 800, 1280, .30, .20, .025], ['p12', 1280, 1000, .50, .34, .022]],      # Stamp the dove, being proud
 'toot': [['p25', 415, 466, 0, .16, .035], ['tri', 415, 466, 0, .16, .10], ['p25', 466, 622, .24, .42, .04], ['tri', 466, 622, .24, .42, .12]],      # Toot the trumpet fairy, faint and worried: it goes up at the end, like a question
 'crow': [e for w, k, v in (('p25', 1, .10), ('tri', .5, .30), ('p12', 1.005, .035)) for e in ([w, 500*k, 640*k, 0, .09, v], [w, 620*k, 790*k, .12, .09, v], [w, 760*k, 660*k, .24, .09, v*.9], [w, 740*k, 1040*k, .36, .13, v*1.1], [w, 1040*k, 980*k, .49, .26, v*1.15], [w, 980*k, 560*k, .75, .36, v])],      # the Patchwork Rooster: cock-a-doodle-doo
 'flee': [['tri', 380+40*(i % 2), 250, i*.07, .04, .35] for i in range(9)],
 'whistle': [['p50', h*.97, h, t0, l, .045] for t0, l in ((0, .22), (.34, .95)) for h in (311.1, 370, 415.3, 493.9)]+[['w', 0, .1], ['w', .34, .12]]}
json.dump({'songs': SONG, 'fx': FX}, open(OUT+r'\assets\music.json', 'w'), separators=(',', ':')); print('NOTES', os.path.getsize(OUT+r'\assets\music.json')//1024, 'KB')

# ------------------------------------------------ recording them for Godot. sound.js does the same with the browser's own oscillators
def table(w, n):                                     # one turn of the wave with n overtones
    x = np.arange(2048)/2048*2*np.pi; y = np.zeros(2048)
    for k in range(1, n+1): y += (8/np.pi**2*(k % 2)*(-1)**((k-1)//2)/k**2*np.sin(k*x)) if w == 'tri' else 2/(k*np.pi)*math.sin(k*np.pi*{'p12': .125, 'p25': .25, 'p50': .5}[w])*np.cos(k*x)
    return y
TAB = {}
def tone(w, f0, f1, dur, a, d, s, r, vib=0, sr=SR):
    n = int((dur+r)*sr); t = np.arange(n)/sr; fr = f0*(f1/f0)**np.minimum(1, t/dur); fr = fr*2**(vib/1200*np.sin(2*np.pi*5.5*t)*np.clip((t-.15)/.2, 0, 1)) if vib else fr
    k = max(1, min(32, int(sr*.47/max(f0, f1)))); tab = TAB.setdefault((w, k), table(w, k)); ph = np.cumsum(fr)/sr % 1
    e = np.minimum(t/a, 1)*(s+(1-s)*np.exp(-np.maximum(0, t-a)/d)); e *= np.where(t > dur, np.exp(-(t-dur)/(r/4)), 1); return tab[(ph*2048).astype(int) % 2048]*e
def drum(c, sr=SR):                                  # filtered noise that dies away; the kick is a falling tone
    if c == 'k': t = np.arange(int(.16*sr))/sr; return np.sin(2*np.pi*(45*t+(150-45)*.035*(1-np.exp(-t/.035))))*np.exp(-t/.05)*1.3
    lo, hi, tau, v = {'s': (900, 7000, .05, 1.1), 'h': (6000, 14000, .014, .55), 'c': (500, 2600, .022, .5), 'C': (350, 2600, .042, 1.0), 't': (150, 1100, .014, 1.6), 'w': (900, 3500, .05, .9), 'i': (2300, 4200, .010, 1.5), 'o': (1300, 2500, .014, 1.7)}[c]
    n = int(tau*6*sr); x = 7; a = b = 0; out = np.zeros(n); ka, kb = 1-math.exp(-2*math.pi*hi/sr), 1-math.exp(-2*math.pi*lo/sr)
    for i in range(n): x = (x*16807) % 2147483647; a += ka*(x/1073741823.5-1-a); b += kb*(a-b); out[i] = (a-b)*math.exp(-i/sr/tau)*v*min(1, i/(.012*sr) if c == 'w' else 1)
    return out
DR = {c: drum(c) for c in 'kshcCtwio'}
def when(song, step): q, s = divmod(step, 4); sw = song['swing']; return (q+(s/2*sw if s <= 2 else sw+(s-2)/2*(1-sw)))*60/song['bpm']
def record(name):
    song = SONG[name]; bar = 240/song['bpm']; L = round(song['bars']*bar*SR); mix = np.zeros(L)
    for c, (k, inst) in zip(song['ch'], BAND[name].items()):
        buf = np.zeros(L)
        for b, ev in enumerate(EVENTS[name][k]):
            for s, l, n in ev:
                t0 = b*bar+when(song, s)
                if inst['w'] == 'drum': y = DR[DRUMS[n]]
                else: dur = when(song, s+l)-when(song, s)-.01; fr = 440*2**((n-69)/12); y = tone(inst['w'], fr, fr, dur, inst['a'], inst['d'], inst['s'], inst['r'], inst['vib'] if l >= 6 else 0)
                i = (int(t0*SR)+np.arange(len(y))) % L; buf[i] += y                      # what rings on past the end is heard at the start: that is what makes the loop seamless
        if inst['lp']: F = np.fft.rfft(buf); fr = np.fft.rfftfreq(L, 1/SR); buf = np.fft.irfft(F/np.sqrt(1+(fr/inst['lp'])**4), L)
        if inst['echo']:
            dry = buf.copy(); g = inst['echo']
            for k_ in (1, 2, 3): buf += np.roll(dry, round(k_*3*bar/16*SR))*g*.45**(k_-1)
        mix += buf*inst['v']
    return mix*GAIN[name]
def fx(name, sr=SR):
    ev = FX[name]; out = np.zeros(int(sr*(.35+max((e[3]+e[4]) if len(e) == 6 else e[1]+.3 for e in ev))))
    for e in ev:
        y, t0, v = (DR[e[0]], e[1], e[2]) if len(e) == 3 else (tone(e[0], e[1], e[2], e[4], .003, .25, .5, .06), e[3], e[5]); i = int(t0*sr); y = y[:len(out)-i]; out[i:i+len(y)] += y*v
    n = np.nonzero(np.abs(out) > 1e-4)[0][-1]+1; return out[:n]
def save_wav(path, y):
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1)*32000).astype('<i2').tobytes())
if __name__ == '__main__' and 'notes' not in sys.argv:
    import aud
    A = OUT+r'\assets\audio'; os.makedirs(A, exist_ok=True)
    for name in SONG:
        y = record(name); rms = lambda q: 20*np.log10(np.sqrt(np.mean(q*q))+1e-9); edge = np.abs(np.diff(np.concatenate([y[-3:], y[:3]]))).max(); usual = np.percentile(np.abs(np.diff(y)), 99.9)
        print('AUDIO', name, 'peak', round(np.abs(y).max(), 2), 'level', round(rms(y), 1), 'dB; step over the loop', round(edge, 4), 'usual', round(usual, 4), 'parts', [round(rms(q), 1) for q in np.array_split(y, len(T[name]['form'].split()))])
        save_wav(A+'\\'+name+'.wav', y); aud.Sound.file(A+'\\'+name+'.wav').write(A+'\\'+name+'.ogg', SR, 1, aud.FORMAT_S16, aud.CONTAINER_OGG, aud.CODEC_VORBIS, 80000)
        if 'mp3' in sys.argv: aud.Sound.file(A+'\\'+name+'.wav').write(os.environ['TEMP']+'\\'+name+'.mp3', SR, 1, aud.FORMAT_S16, aud.CONTAINER_MP3, aud.CODEC_MP3, 128000)
        d = aud.Sound.file(A+'\\'+name+'.ogg').data()[:, 0]; k = min(len(d), len(y)); print('   ogg', os.path.getsize(A+'\\'+name+'.ogg')//1024, 'KB, samples', len(d), 'of', len(y), 'like the original', round(float(np.corrcoef(d[:k], y[:k])[0, 1]), 4)); os.remove(A+'\\'+name+'.wav')
    for name in FX: y = fx(name); print('FX', name, round(len(y)/SR, 2), 's peak', round(float(np.abs(y).max()), 2), end='; '); save_wav(A+'\\fx_'+name+'.wav', y*.8)
    print('\nALLDONE')

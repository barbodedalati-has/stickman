"""Procedural sound effects for Parkour: The Last Block (48 kHz mono float WAV)."""
import numpy as np, soundfile as sf, os
SR = 48000
rng = np.random.default_rng(7)
t_ = lambda d: np.arange(int(d*SR))/SR
def env(n, a=0.005, r=0.2):
    e = np.ones(n); A=int(a*SR); Rr=int(r*SR)
    if A: e[:A]=np.linspace(0,1,A)
    if Rr: e[-Rr:]*=np.linspace(1,0,Rr)**2
    return e
def lp(x, k):  # one-pole lowpass, k in (0,1]
    y=np.empty_like(x); acc=0.0
    for i,v in enumerate(x): acc+=k*(v-acc); y[i]=acc
    return y
def hp(x,k): return x-lp(x,k)
def norm(x,p=0.9): return x/ (np.abs(x).max()+1e-9)*p

def crack_rising(d=1.6):
    n=int(d*SR); out=np.zeros(n); t=0.0
    while t<d-0.05:
        i=int(t*SR); L=int(SR*rng.uniform(0.004,0.02)); L=min(L,n-i)
        burst=hp(rng.standard_normal(L),0.3)*np.exp(-np.arange(L)/(L/4))
        out[i:i+L]+=burst*(0.3+0.7*t/d)
        t+=rng.uniform(0.01,0.09)*(1-0.7*t/d)
    tt=t_(d); ring=sum(np.sin(2*np.pi*f*(1+0.4*tt/d)*tt) for f in (2300,3170,4410))*0.05*(tt/d)**2
    return norm(out+ring)
def crack_sharp(d=0.9):
    n=int(d*SR); x=hp(rng.standard_normal(n),0.4)*np.exp(-t_(d)*18)
    tt=t_(d); x+= (np.sin(2*np.pi*2900*tt)+np.sin(2*np.pi*4100*tt))*0.25*np.exp(-tt*9)
    x+= lp(rng.standard_normal(n),0.02)*np.exp(-tt*6)*3
    return norm(x)
def bass_hit(d=2.5):
    tt=t_(d); f=55*np.exp(-tt*0.6)+30; ph=2*np.cumsum(f)/SR*np.pi
    x=np.sin(ph)*np.exp(-tt*1.6)+0.3*np.tanh(3*np.sin(ph))*np.exp(-tt*3)
    x+=lp(rng.standard_normal(len(tt)),0.05)*np.exp(-tt*25)*2
    return norm(x)
def tick(d=0.06,f=3000):
    tt=t_(d); return norm(np.sin(2*np.pi*f*tt)*np.exp(-tt*120)+hp(rng.standard_normal(len(tt)),0.5)*np.exp(-tt*200)*0.5)
def footstep_grass(d=0.12):
    tt=t_(d); x=lp(rng.standard_normal(len(tt)),0.25)*np.exp(-tt*45)+np.sin(2*np.pi*90*tt)*np.exp(-tt*60)*0.6
    return norm(x,0.6)
def footsteps(count=8, gap=0.16, d=None):
    d=d or count*gap+0.3; out=np.zeros(int(d*SR)+SR)
    for k in range(count):
        s=footstep_grass(); i=max(0,int((k*gap+rng.uniform(-0.01,0.01))*SR)); out[i:i+len(s)]+=s*rng.uniform(0.7,1)
    return norm(out,0.7)
def thud_slide(d=1.4):
    tt=t_(d); thud=(np.sin(2*np.pi*(120*np.exp(-tt*8)+60)*tt)*np.exp(-tt*14)+lp(rng.standard_normal(len(tt)),0.08)*np.exp(-tt*20)*2)
    s0=int(0.35*SR); st=tt[:len(tt)-s0]; f=900-500*st/st[-1]
    sq=np.sin(2*np.pi*np.cumsum(f)/SR + 3*np.sin(2*np.pi*28*st))*0.35*env(len(st),0.03,0.3)
    out=thud.copy(); out[s0:]+=sq; return norm(out)
def whoosh(d=0.8):
    tt=t_(d); n=rng.standard_normal(len(tt)); shape=np.sin(np.pi*tt/d)**2
    k=0.02+0.15*shape; y=np.empty_like(n); a=0
    for i,v in enumerate(n): a+=k[i]*(v-a); y[i]=a
    return norm(y*shape,0.6)
def pitter(count=10,gap=0.11):
    d=count*gap+0.2; out=np.zeros(int(d*SR))
    for k in range(count):
        tt=t_(0.03); s=hp(rng.standard_normal(len(tt)),0.5)*np.exp(-tt*180)
        i=int(k*gap*SR); out[i:i+len(s)]+=s*rng.uniform(0.4,0.8)
    return norm(out,0.45)
def pop_in(d=0.25,f=600):
    tt=t_(d); return norm(np.sin(2*np.pi*(f+f*1.2*np.exp(-tt*40))*tt)*np.exp(-tt*22),0.6)
def rumble_grind(d=4.0):
    tt=t_(d); r=lp(rng.standard_normal(len(tt)),0.01)*6
    g=hp(rng.standard_normal(len(tt)),0.2)*(0.5+0.5*np.sin(2*np.pi*7*tt))*0.25
    return norm((r+g)*env(len(tt),0.6,1.0))
def silence(d): return np.zeros(int(d*SR))

LIB = dict(crack_rising=crack_rising, crack_sharp=crack_sharp, bass_hit=bass_hit, tick=tick,
           footsteps=footsteps, thud_slide=thud_slide, whoosh=whoosh, pitter=pitter,
           pop_in=pop_in, rumble_grind=rumble_grind)

# ---------------------------------------------------------------- chapters 2-finale
def note(f=523.25, d=0.9, bright=1.0):
    """Note-block tone: plucked marimba-ish bell."""
    tt = t_(d); e = np.exp(-tt*5.5)
    x = (np.sin(2*np.pi*f*tt) + 0.45*bright*np.sin(2*np.pi*2*f*tt)*np.exp(-tt*9) + 0.2*np.sin(2*np.pi*3.01*f*tt)*np.exp(-tt*14))*e
    x[:int(0.004*SR)] *= np.linspace(0, 1, int(0.004*SR))
    return norm(x, 0.7)
def foot_plant(f=420):
    tt = t_(0.18); x = np.sin(2*np.pi*(f*1.5*np.exp(-tt*20)+f)*tt)*np.exp(-tt*28) + lp(rng.standard_normal(len(tt)),0.3)*np.exp(-tt*50)*0.6
    return norm(x, 0.6)
def wall_triple(): 
    out = silence(0.9)
    for i, f in enumerate((380, 500, 660)):
        s = foot_plant(f); j = int(i*0.24*SR); out[j:j+len(s)] += s
    return norm(out, 0.7)
def squeak_slide(d=1.6):
    tt = t_(d); f = 1100 - 500*tt/d
    x = np.sin(2*np.pi*np.cumsum(f)/SR + 4*np.sin(2*np.pi*31*tt))*env(len(tt), 0.05, 0.25)
    x[-int(0.12*SR):] *= np.linspace(1, 0, int(0.12*SR))
    return norm(x, 0.45)
def grab():
    tt = t_(0.35); x = hp(rng.standard_normal(len(tt)), 0.4)*np.exp(-tt*30)
    w = whoosh(0.3); out = silence(0.6); out[:len(w)] += w*0.6; out[int(0.18*SR):int(0.18*SR)+len(tt)] += x
    return norm(out, 0.6)
def clap():
    tt = t_(0.12); return norm(hp(rng.standard_normal(len(tt)), 0.5)*np.exp(-tt*60), 0.7)
def creak(d=0.9):
    tt = t_(d); f = 180 + 120*np.sin(np.pi*tt/d)
    x = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*0.3*(0.6+0.4*np.sin(2*np.pi*13*tt))
    return norm(lp(x, 0.15)*env(len(tt), 0.1, 0.2), 0.45)
def hollow_drop():
    tt = t_(0.6); return norm(np.sin(2*np.pi*(150*np.exp(-tt*6)+70)*tt)*np.exp(-tt*8), 0.7)
def fall_whistle(d=1.6, f0=1500, f1=300):
    tt = t_(d); f = f0*(f1/f0)**(tt/d); x = np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(tt), 0.02, 0.5)*(1-0.7*tt/d)
    return norm(x, 0.4)
def distant_thud():
    tt = t_(0.5); return norm(lp(rng.standard_normal(len(tt)), 0.03)*np.exp(-tt*12)*3 + np.sin(2*np.pi*55*tt)*np.exp(-tt*10), 0.35)
def clunk():
    tt = t_(0.45); x = np.sin(2*np.pi*95*tt)*np.exp(-tt*14) + lp(rng.standard_normal(len(tt)), 0.06)*np.exp(-tt*30)*2
    return norm(x, 0.7)
def buzzer(d=0.5):
    tt = t_(d); x = np.sign(np.sin(2*np.pi*110*tt)) + 0.5*np.sign(np.sin(2*np.pi*116*tt))
    return norm(lp(x, 0.2)*env(len(tt), 0.01, 0.08), 0.45)
def honk(d=0.5):
    tt = t_(d); f = 233*(1 + 0.06*np.sin(2*np.pi*7*tt))
    x = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)) + np.sign(np.sin(2*np.pi*np.cumsum(f*1.414)/SR))
    return norm(lp(x, 0.25)*env(len(tt), 0.01, 0.1), 0.5)
def cascade_down(n=10):
    out = silence(n*0.16 + 1.0); fs = [784, 698, 659, 587, 523, 494, 440, 392, 349, 330, 294, 262]
    for i in range(n):
        s = note(fs[i % len(fs)], 0.8); j = int(i*0.16*SR); out[j:j+len(s)] += s*0.8
    return norm(out, 0.7)
def low_note(d=3.0):
    tt = t_(d); x = (np.sin(2*np.pi*65.4*tt) + 0.4*np.sin(2*np.pi*130.8*tt))*env(len(tt), 0.05, 1.5)
    return norm(x, 0.6)
def sizzle(d=1.2):
    tt = t_(d); x = hp(rng.standard_normal(len(tt)), 0.6)*(0.5+0.5*rng.random(len(tt)) > 0.3)*np.exp(-tt*2.5)
    return norm(x, 0.35)
def heartbeat(n=3, gap=0.75):
    out = silence(n*gap+0.4)
    for i in range(n):
        for k, a in ((0, 1.0), (0.18, 0.7)):
            tt = t_(0.2); b = np.sin(2*np.pi*(60*np.exp(-tt*8)+40)*tt)*np.exp(-tt*16)*a
            j = int((i*gap+k)*SR); out[j:j+len(b)] += b
    return norm(out, 0.8)
def gurgle(d=0.9):
    out = silence(d)
    for i in range(7):
        tt = t_(0.09); f = rng.uniform(180, 420)
        b = np.sin(2*np.pi*f*(1+2*tt)*tt)*np.exp(-tt*35); j = int(rng.uniform(0, d-0.1)*SR); out[j:j+len(b)] += b
    return norm(lp(out, 0.3), 0.45)
def stone_scrape(d=0.7):
    tt = t_(d); return norm(lp(rng.standard_normal(len(tt)), 0.08)*env(len(tt), 0.05, 0.3)*(0.6+0.4*np.sin(2*np.pi*17*tt)), 0.45)
def lava_splash():
    tt = t_(0.8); x = lp(rng.standard_normal(len(tt)), 0.12)*np.exp(-tt*6) + sizzle(0.8)[:len(tt)]*0.4
    return norm(x, 0.6)
def eruption(d=1.6):
    tt = t_(d); x = lp(rng.standard_normal(len(tt)), 0.02)*6*np.exp(-tt*1.8) + lp(rng.standard_normal(len(tt)), 0.2)*np.exp(-tt*4)
    return norm(x, 0.8)
def oink(f=300, d=0.28, shaky=0.0):
    tt = t_(d); fr = f*(1+0.25*np.sin(np.pi*tt/d)) * (1 + shaky*0.05*np.sin(2*np.pi*11*tt))
    src = np.sign(np.sin(2*np.pi*np.cumsum(fr)/SR)) + 0.4*rng.standard_normal(len(tt))
    x = lp(src, 0.12)*env(len(tt), 0.02, 0.08)
    return norm(x, 0.55)
def lick():
    tt = t_(0.25); return norm(lp(rng.standard_normal(len(tt)), 0.3)*np.sin(np.pi*tt/0.25)**2, 0.4)
def ice_crackle(d=1.0):
    out = silence(d)
    for i in range(14):
        tt = t_(0.02); b = hp(rng.standard_normal(len(tt)), 0.6)*np.exp(-tt*300); j = int(rng.uniform(0, d-0.03)*SR); out[j:j+len(b)] += b*rng.uniform(0.3, 1)
    return norm(out, 0.4)
def skate(d=2.0):
    tt = t_(d); n = hp(rng.standard_normal(len(tt)), 0.35)
    return norm(lp(n, 0.25)*env(len(tt), 0.1, 0.4)*(0.7+0.3*np.sin(2*np.pi*1.3*tt)), 0.4)
def wobble(d=0.8):
    tt = t_(d); f = 400*(1 + 0.3*np.sin(2*np.pi*9*tt)); return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(tt), 0.02, 0.2), 0.4)
def snow_thud():
    tt = t_(0.5); return norm(lp(rng.standard_normal(len(tt)), 0.05)*np.exp(-tt*14)*2 + np.sin(2*np.pi*80*tt)*np.exp(-tt*18), 0.65)
def shatter(d=1.8):
    out = crack_sharp(0.6)*0.6; out = np.concatenate([out, silence(d-0.6)])
    for i in range(30):
        tt = t_(0.08); f = rng.uniform(2500, 6500); b = np.sin(2*np.pi*f*tt)*np.exp(-tt*40)
        j = int(rng.uniform(0.02, d-0.1)*SR*(rng.random()**1.5)); out[j:j+len(b)] += b*rng.uniform(0.1, 0.4)
    return norm(out, 0.7)
def chime_up(n=7):
    out = silence(n*0.28+1.2); fs = [523, 587, 659, 784, 880, 1047, 1175, 1319]
    for i in range(n):
        s = note(fs[i], 1.0, 1.3); j = int(i*0.28*SR); out[j:j+len(s)] += s
    return norm(out, 0.7)
def orch_hit(d=2.2):
    tt = t_(d); fs = [65.4, 130.8, 196, 261.6, 329.6, 392]
    x = sum(np.sign(np.sin(2*np.pi*f*tt))*0.2 for f in fs); x = lp(x, 0.08)*np.exp(-tt*2.2)
    x += lp(rng.standard_normal(len(tt)), 0.03)*np.exp(-tt*10)*2
    return norm(x, 0.8)
def crystal_sweep(d=3.0):
    tt = t_(d); f = 600*2**(2*tt/d); sweep = np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(tt), 0.3, 1.0)*0.3
    bell = sum(np.sin(2*np.pi*f0*tt)*np.exp(-tt*(1.2+i*0.4)) for i, f0 in enumerate((1047, 1568, 2093, 2637)))*0.3
    return norm(sweep + bell, 0.75)
def clicks_cascade(d=4.0, n=120):
    out = silence(d)
    for i in range(n):
        tt = t_(0.04); b = np.sin(2*np.pi*rng.uniform(1800, 3200)*tt)*np.exp(-tt*150)
        j = int((i/n)**0.8*(d-0.1)*SR); out[j:j+len(b)] += b*rng.uniform(0.2, 0.6)
    return norm(out, 0.5)
def record_scratch():
    tt = t_(0.5); f = 900*np.sin(np.pi*tt/0.5)**0.5 + 100
    x = lp(rng.standard_normal(len(tt)), 0.3)*np.sin(2*np.pi*np.cumsum(f)/SR*0.02)
    return norm(x*np.exp(-tt*3), 0.55)
def string_hold(d=4.0):
    tt = t_(d); x = sum(np.sin(2*np.pi*f*tt + 0.3*np.sin(2*np.pi*5*tt)) for f in (440, 440.8, 880.5))*env(len(tt), 0.8, 1.2)
    return norm(x, 0.35)
def palm_slap():
    return clap()

LIB.update(note_c5=lambda: note(523.25), note_e5=lambda: note(659.25), note_g4=lambda: note(392), note_c4=lambda: note(261.6),
           note_g5=lambda: note(784), note_a4=lambda: note(440), note_bass=lambda: note(130.8, 1.0, 0.4),
           wall_triple=wall_triple, foot_plant=foot_plant, squeak_slide=squeak_slide, grab=grab, clap=clap, creak=creak,
           hollow_drop=hollow_drop, fall_whistle=fall_whistle, distant_thud=distant_thud, clunk=clunk, buzzer=buzzer,
           honk=honk, cascade_down=cascade_down, low_note=low_note, sizzle=sizzle, heartbeat=heartbeat, gurgle=gurgle,
           stone_scrape=stone_scrape, lava_splash=lava_splash, eruption=eruption, oink=oink,
           oink_small=lambda: oink(380, 0.2, 1.0), oink_proud=lambda: oink(260, 0.45), lick=lick, ice_crackle=ice_crackle,
           skate=skate, wobble=wobble, snow_thud=snow_thud, shatter=shatter, chime_up=chime_up, orch_hit=orch_hit,
           crystal_sweep=crystal_sweep, clicks_cascade=clicks_cascade, record_scratch=record_scratch, string_hold=string_hold,
           palm_slap=palm_slap)

def wind(d=10.0):
    tt = t_(d); n = rng.standard_normal(len(tt))
    k = 0.01 + 0.02*(0.5 + 0.5*np.sin(2*np.pi*0.13*tt))
    y = np.empty_like(n); a = 0.0
    for i, v in enumerate(n): a += k[i]*(v - a); y[i] = a
    return norm(y*env(len(tt), 1.0, 1.5), 0.5)
def lava_bed(d=10.0):
    tt = t_(d); r = lp(rng.standard_normal(len(tt)), 0.008)*8
    out = r*env(len(tt), 0.8, 1.2); g = gurgle(d)*0.5; out[:len(g)] += g
    return norm(out, 0.55)
def dizzy(d=1.6):
    tt = t_(d); f = 900 + 300*np.sin(2*np.pi*3*tt)
    return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(tt), 0.05, 0.4)*0.5 + 0.5*np.sin(2*np.pi*np.cumsum(f*1.5)/SR)*env(len(tt), 0.05, 0.4), 0.35)
def tiny_note(): return note(1046, 0.5, 0.6)
LIB.update(wind=wind, lava_bed=lava_bed, dizzy=dizzy, tiny_note=tiny_note)

# ---------------------------------------------------------------- The Marathon
def glitch(d=1.2):
    out = silence(d); t0 = 0.0
    while t0 < d - 0.06:
        L = rng.uniform(0.02, 0.08); tt = t_(L)
        kind = rng.integers(3)
        b = (np.sign(np.sin(2*np.pi*rng.uniform(200, 2400)*tt)) if kind == 0 else
             hp(rng.standard_normal(len(tt)), 0.5) if kind == 1 else np.sin(2*np.pi*rng.uniform(60, 120)*tt))
        i = int(t0*SR); out[i:i+len(b)] += b*rng.uniform(0.3, 1.0); t0 += L + rng.uniform(0, 0.05)
    return norm(out, 0.5)
def alarm(d=2.4):
    tt = t_(d); f = np.where((tt*2.5) % 1 < 0.5, 440, 330)
    return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(tt), 0.05, 0.3)*0.6, 0.4)
def click_place():
    tt = t_(0.09); return norm(np.sin(2*np.pi*1400*tt)*np.exp(-tt*80) + lp(rng.standard_normal(len(tt)), 0.4)*np.exp(-tt*120)*0.5, 0.5)
def win_open():
    out = silence(0.6)
    for i, f in enumerate((880, 1320)):
        s = note(f, 0.5, 0.5); j = int(i*0.07*SR); out[j:j+len(s)] += s*0.6
    return norm(out, 0.45)
def win_close():
    tt = t_(0.25); return norm(hp(rng.standard_normal(len(tt)), 0.5)*np.exp(-tt*60) + np.sin(2*np.pi*600*tt)*np.exp(-tt*50), 0.7)
def saved(d=1.6):
    out = silence(d)
    for i, f in enumerate((784, 988, 1175, 1568)):
        s = note(f, 1.1, 1.2); j = int(i*0.09*SR); out[j:j+len(s)] += s*0.6
    return norm(out, 0.6)
def suction(d=4.0):
    tt = t_(d); r = lp(rng.standard_normal(len(tt)), 0.01)*6; f = 50 + 30*tt/d
    x = r + 0.5*np.sin(2*np.pi*np.cumsum(f)/SR)
    for i in range(6):
        p = pop_in(0.2, rng.uniform(300, 900)); j = int(rng.uniform(0.3, d - 0.3)*SR); x[j:j+len(p)] += p*0.5
    return norm(x*env(len(tt), 0.5, 0.8), 0.7)
def rattle(d=4.0):
    tt = t_(d); out = lp(rng.standard_normal(len(tt)), 0.05)*0.4
    for k in range(int(d*7)):
        c = click_place()*0.4; j = max(0, int((k/7 + rng.uniform(-0.01, 0.01))*SR)); m = max(0, min(len(c), len(out)-j)); out[j:j+m] += c[:m]
    return norm(out*env(len(tt), 0.2, 0.4), 0.55)
def skitter(d=1.2):
    out = silence(d)
    for k in range(40):
        tt = t_(0.012); b = hp(rng.standard_normal(len(tt)), 0.7)*np.exp(-tt*400); j = int(rng.uniform(0, d - 0.02)*SR); out[j:j+len(b)] += b*rng.uniform(0.3, 1)
    return norm(out, 0.4)
def bow():
    tt = t_(0.35); x = np.sin(2*np.pi*(180 + 40*np.exp(-tt*20))*tt)*np.exp(-tt*16) + hp(rng.standard_normal(len(tt)), 0.4)*np.exp(-tt*50)*0.6
    return norm(x, 0.6)
def reverse_chime():
    s = note(988, 1.6, 1.2)[::-1]; s2 = note(1480, 1.6, 1.0)[::-1]
    return norm(s + 0.6*s2, 0.5)
def unison_steps(n=10, gap=0.42):
    out = silence(n*gap + 0.3)
    for k in range(n):
        s = footstep_grass(); j = int(k*gap*SR); out[j:j+len(s)] += s*1.2
        s2 = footstep_grass(); j2 = j + int(0.012*SR); out[j2:j2+len(s2)] += s2*0.8
    return norm(lp(out, 0.4), 0.6)
def boing(d=0.7):
    tt = t_(d); f = 150 + 500*(tt/d) ; x = np.sin(2*np.pi*np.cumsum(f)/SR + 6*np.sin(2*np.pi*12*tt)*np.exp(-tt*4))*np.exp(-tt*4)
    return norm(x, 0.55)
def roar(d=3.0):
    tt = t_(d); f = 55 + 25*np.sin(2*np.pi*0.6*tt)
    x = (np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)) + lp(rng.standard_normal(len(tt)), 0.02)*4)*env(len(tt), 0.4, 1.0)
    return norm(lp(x, 0.08), 0.85)
def screech(d=1.4):
    tt = t_(d); f = 1400 - 600*tt/d + 80*np.sin(2*np.pi*14*tt)
    return norm(lp(np.sin(2*np.pi*np.cumsum(f)/SR) + 0.3*rng.standard_normal(len(tt)), 0.4)*env(len(tt), 0.08, 0.6), 0.35)
def groan(d=3.0):
    tt = t_(d); f = 70 + 15*np.sin(2*np.pi*0.4*tt)
    x = sum(np.sin(2*np.pi*np.cumsum(f*m)/SR)/m for m in (1, 2.01, 3.03, 4.1))*env(len(tt), 0.5, 1.0)
    return norm(x, 0.7)
def static(d=2.0):
    tt = t_(d); n = hp(rng.standard_normal(len(tt)), 0.3)*(0.5 + 0.5*(np.sin(2*np.pi*3*tt) > 0.2))
    return norm(n*env(len(tt), 0.05, 0.2), 0.3)
def crunch():
    out = crack_sharp(0.5)
    for i in range(12):
        tt = t_(0.05); b = hp(rng.standard_normal(len(tt)), 0.4)*np.exp(-tt*80); j = int(rng.uniform(0, 0.4)*SR); out[j:j+len(b)] += b*0.7
    return norm(out, 0.8)
def tiny_chimes(d=4.0, n=90):
    out = silence(d)
    for i in range(n):
        s = note(rng.uniform(1500, 3500), 0.4, 0.4)*0.25; j = int(rng.uniform(0, d - 0.45)*SR); out[j:j+len(s)] += s
    return norm(out, 0.55)
def breath(d=1.4):
    tt = t_(d); return norm(lp(rng.standard_normal(len(tt)), 0.15)*np.sin(np.pi*tt/d)**2, 0.3)
def montage_sfx():
    parts = [wall_triple(), note(659), rattle(0.8), boing(0.5), saved(), lava_splash(), grab()]
    out = silence(4.0); t0 = 0.0
    for p in parts:
        j = int(t0*SR); k = min(len(p), len(out) - j); out[j:j+k] += p[:k]*0.6; t0 += 0.45
    return norm(out, 0.6)

LIB.update(glitch=glitch, alarm=alarm, click_place=click_place, win_open=win_open, win_close=win_close, saved=saved, suction=suction,
           rattle=rattle, skitter=skitter, bow=bow, reverse_chime=reverse_chime, unison_steps=unison_steps, boing=boing, roar=roar,
           screech=screech, groan=groan, static=static, crunch=crunch, tiny_chimes=tiny_chimes, breath=breath, montage_sfx=montage_sfx)

# ---------------------------------------------------------------- Stick Wars
def charge_hum(d=3.0):
    tt = t_(d); f = 90 + 260*(tt/d)**1.5
    x = np.sin(2*np.pi*np.cumsum(f)/SR) + 0.5*np.sin(2*np.pi*np.cumsum(f*2.01)/SR) + 0.25*np.sign(np.sin(2*np.pi*np.cumsum(f*0.5)/SR))
    x += hp(rng.standard_normal(len(tt)), 0.4)*0.25*(tt/d)
    return norm(x*env(len(tt), 0.3, 0.1)*(0.4 + 0.6*tt/d), 0.7)
def slice_sing(d=1.0):
    tt = t_(d); f = 2400 - 1400*tt/d
    w = whoosh(d); x = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*3); x[:len(w)] += w[:len(x)]*0.8
    return norm(x, 0.6)
def clang(d=1.6):
    tt = t_(d); fs = (523, 787, 1103, 1660, 2210)
    x = sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*(2 + i)) for i, f in enumerate(fs)) + hp(rng.standard_normal(len(tt)), 0.5)*np.exp(-tt*60)*2
    return norm(x, 0.75)
def bonk():
    tt = t_(0.6); x = np.sin(2*np.pi*(700*np.exp(-tt*10) + 300)*tt)*np.exp(-tt*9) + np.sin(2*np.pi*1500*tt)*np.exp(-tt*7)*0.4
    return norm(x, 0.6)
def thunder(d=4.0):
    tt = t_(d); x = lp(rng.standard_normal(len(tt)), 0.006)*10*env(len(tt), 0.05, 2.5)
    c = crack_sharp(0.5); x[:len(c)] += c*0.3
    return norm(x, 0.8)
def flame(d=1.6):
    tt = t_(d); n = lp(rng.standard_normal(len(tt)), 0.08)*(0.7 + 0.3*np.sin(2*np.pi*11*tt))
    return norm((n + hp(rng.standard_normal(len(tt)), 0.4)*0.2)*env(len(tt), 0.1, 0.5), 0.7)
def surf(d=2.4):
    tt = t_(d); n = lp(rng.standard_normal(len(tt)), 0.05)*np.sin(np.pi*tt/d)**0.6 + hp(rng.standard_normal(len(tt)), 0.3)*0.3*np.exp(-((tt - d*0.4)/0.4)**2)
    return norm(n, 0.75)
def bell(d=4.0, f=330):
    tt = t_(d); x = sum(a*np.sin(2*np.pi*f*m*tt)*np.exp(-tt*k) for a, m, k in ((1, 1, 0.8), (0.6, 2.76, 1.4), (0.4, 5.4, 2.2), (0.25, 8.93, 3)))
    return norm(x, 0.6)
def crackle(d=2.0):
    out = silence(d)
    for i in range(80):
        tt = t_(0.015); b = hp(rng.standard_normal(len(tt)), 0.7)*np.exp(-tt*300); j = int(rng.uniform(0, d - 0.02)*SR); out[j:j+len(b)] += b*rng.uniform(0.2, 1)
    tt = t_(d); out += np.sin(2*np.pi*np.cumsum(120 + 200*tt/d)/SR)*0.2*tt/d
    return norm(out, 0.6)
def laugh(d=3.0, voices=5):
    out = silence(d)
    for v in range(voices):
        f0 = rng.uniform(150, 320); t0 = rng.uniform(0, 0.5)
        for k in range(int((d - t0)/0.22)):
            L = 0.14; tt = t_(L); f = f0*(1 - 0.15*tt/L)
            src = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)); b = lp(src, 0.18)*np.sin(np.pi*tt/L)**2
            j = int((t0 + k*0.22 + rng.uniform(-0.02, 0.02))*SR)
            if j + len(b) < len(out): out[j:j+len(b)] += b*rng.uniform(0.4, 1)*(1 - k*0.05)
    return norm(out, 0.45)
def birds(d=6.0):
    out = silence(d)
    for i in range(10):
        L = 0.18; tt = t_(L); f = rng.uniform(2500, 4200)*(1 + 0.3*np.sin(2*np.pi*18*tt))
        b = np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*tt/L)**2; j = int(rng.uniform(0, d - 0.2)*SR); out[j:j+len(b)] += b*rng.uniform(0.2, 0.5)
    return norm(out, 0.3)
def whisper(d=2.4):
    tt = t_(d); out = silence(d)
    for v in range(6):
        n = hp(rng.standard_normal(len(tt)), 0.25)*(0.5 + 0.5*np.sin(2*np.pi*rng.uniform(2, 4)*tt + v))
        out += lp(n, 0.3)*env(len(tt), 0.3, 0.6)
    rc = reverse_chime(); m = min(len(out), len(rc)); out[:m] += rc[:m]*0.3
    return norm(out, 0.4)
def shimmer(d=1.8):
    x = tiny_chimes(d, 60); w = whoosh(d); m = min(len(x), len(w)); x[:m] += w[:m]*0.5
    return norm(x, 0.6)
def stone_slam():
    out = bass_hit(2.5); c = crunch(); m = min(len(out), len(c)); out[:m] += c[:m]*0.6; return norm(out, 0.9)
def whip_crack():
    tt = t_(0.3); x = hp(rng.standard_normal(len(tt)), 0.6)*np.exp(-tt*80) + np.sin(2*np.pi*(2000*np.exp(-tt*20) + 400)*tt)*np.exp(-tt*30)
    return norm(x, 0.8)
def fizzle(d=1.0):
    tt = t_(d); f = 3000*np.exp(-tt*3) + 200
    return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*4)*0.5 + hp(rng.standard_normal(len(tt)), 0.5)*np.exp(-tt*5)*0.4, 0.5)
def up_whistle(d=1.4):
    tt = t_(d); f = 400*(4)**(tt/d)
    return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(tt), 0.02, 0.4), 0.4)
def pop_hi(): return pop_in(0.2, 1100)
def pop_lo(): return pop_in(0.25, 420)
LIB.update(charge_hum=charge_hum, slice_sing=slice_sing, clang=clang, bonk=bonk, thunder=thunder, flame=flame, surf=surf, bell=bell,
           bell_lo=lambda: bell(5.0, 196), crackle=crackle, laugh=laugh, birds=birds, whisper=whisper, shimmer=shimmer, stone_slam=stone_slam,
           whip_crack=whip_crack, fizzle=fizzle, up_whistle=up_whistle, pop_hi=pop_hi, pop_lo=pop_lo)

if __name__=="__main__":
    os.makedirs("sfx",exist_ok=True)
    for k,f in LIB.items(): sf.write(f"sfx/{k}.wav", f().astype(np.float32), SR)
    print(sorted(os.listdir("sfx")))

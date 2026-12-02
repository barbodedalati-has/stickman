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
if __name__=="__main__":
    os.makedirs("sfx",exist_ok=True)
    for k,f in LIB.items(): sf.write(f"sfx/{k}.wav", f().astype(np.float32), SR)
    print(sorted(os.listdir("sfx")))

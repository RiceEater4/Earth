import json, numpy as np, soundfile as sf, subprocess
SR=44100; tl=json.load(open('timeline.json')); T=tl['total']; N=int(T*SR); rng=np.random.default_rng(1)
f=lambda m:440*2**((m-69)/12)
def env(n,a=0.004,r=0.012,dec=None):
    k=np.arange(n)/SR; e=np.minimum(1,k/a)*np.minimum(1,(n-np.arange(n))/(r*SR))
    return e*(0.55+0.45*np.exp(-k/dec)) if dec else e
def sq(fr,dur,duty=0.25):
    n=int(dur*SR); ph=(np.arange(n)/SR*fr)%1; return np.where(ph<duty,1.0,-1.0)*env(n,dec=0.09)
def tri(fr,dur):
    n=int(dur*SR); ph=(np.arange(n)/SR*fr)%1; return np.round((4*np.abs(ph-0.5)-1)*7)/7*env(n)
def nz(dur,dec,lp=1):
    n=int(dur*SR); x=np.repeat(rng.choice([-1.0,1.0],n//lp+1),lp)[:n]; return x*np.exp(-np.arange(n)/(dec*SR))
def add(buf,t0,sig,g=1.0):
    i=int(t0*SR)
    if i>=len(buf) or i<0: return
    j=min(len(buf),i+len(sig)); buf[i:j]+=sig[:j-i]*g
# ---------- melodies (midi, beats); roots per bar
E5,G5,C5,D5,F5=76,79,72,74,77
JB=[(E5,1),(E5,1),(E5,2),(E5,1),(E5,1),(E5,2),(E5,1),(G5,1),(C5,1.5),(D5,.5),(E5,4),(F5,1),(F5,1),(F5,1.5),(F5,.5),(F5,1),(E5,1),(E5,1),(E5,.5),(E5,.5),(E5,1),(D5,1),(D5,1),(E5,1),(D5,2),(G5,2)]
DECK=[(m+12,b) for m,b in [(67,1.5),(65,.5),(64,1),(62,1),(60,1),(62,1),(64,1),(60,1),(62,.5),(64,.5),(65,.5),(62,.5),(64,1.5),(62,.5),(60,1),(59,1),(60,2)]]
WISH=[(None,2),(67,1),(72,1),(72,.5),(74,.5),(72,.5),(71,.5),(69,1),(69,1),(69,1),(74,1),(74,.5),(76,.5),(74,.5),(72,.5),(71,1),(67,1),(67,1),(76,1),(76,.5),(77,.5),(76,.5),(74,.5),(72,1),(69,1),(67,.5),(67,.5),(69,1),(74,1),(71,1),(72,3)]
JOY=[(72,1.5),(71,.5),(69,1.5),(67,.5),(65,1.5),(64,.5),(62,1),(60,1),(67,.5),(69,1.5),(69,.5),(71,1.5),(71,.5),(72,3)]
SONGS={'jb':(JB,4,[48,48,48,48,41,48,50,43]),'deck':(DECK,4,[48,48,43,48]),'wish':(WISH,3,[48,48,41,50,43,40,45,43,48]),'joy':(JOY,4,[48,41,43,48])}
minor=lambda m:None if m is None else m-1 if m%12 in (4,9,11) else m
STY=[ # song, beat, lead, duty, oct, bass, drums, arp, minor
 ('jb',.16,'sq',.25,0,'oct','full',1,0),('deck',.2,'sq',.5,0,'root','light',0,0),('wish',.18,'sq',.25,0,'waltz','waltz',1,0),
 ('jb',.26,'tri',0,0,'drone','none',1,0),('joy',.2,'sq',.125,0,'oct','full',0,0),('deck',.17,'sq',.25,0,'oct','light',1,0),
 ('wish',.2,'tri',0,0,'waltz','light',1,0),('jb',.15,'sq',.5,0,'oct','heavy',1,0),('jb',.24,'sq',.5,-12,'drone','none',0,1),
 ('joy',.24,'tri',0,0,'root','light',1,1),('wish',.15,'sq',.125,12,'waltz','waltz',0,0),('jb',.16,'sq',.25,0,'oct','full',1,0)]
music=np.zeros(N)
for sc,(song,b,lead,duty,octv,bass,drums,arp,mi) in zip(tl['scenes'],STY):
    t0,t1=sc['start'],sc['end']; mel,bpb,roots=SONGS[song]; seg=np.zeros(int((t1-t0+0.05)*SR)); L=len(seg)/SR
    tt=0.0
    while tt<L:                                    # melody loops
        for m,bt in mel:
            if tt>=L: break
            if m is not None:
                m=minor(m) if mi else m; m+=octv
                sig=sq(f(m),bt*b*0.95,duty)*0.5 if lead=='sq' else tri(f(m),bt*b*0.95)*0.75
                add(seg,tt,sig); add(seg,tt,sq(f(m-12),bt*b*0.9,0.5)*0.12)
            tt+=bt*b
    total_beats=int(L/b)+1; songlen=sum(x for _,x in mel)
    for k in range(total_beats):                    # bass + drums per beat
        bar=int((k%songlen)//bpb); r=roots[bar%len(roots)]; pos=k%bpb; st=k*b
        if bass=='oct':  add(seg,st,tri(f(r),b*.45)*.6); add(seg,st+b/2,tri(f(r+12),b*.45)*.6)
        elif bass=='root': add(seg,st,tri(f(r),b*.85)*.6)
        elif bass=='waltz': add(seg,st,tri(f(r if pos==0 else r+7),b*.6)*.6)
        elif bass=='drone' and pos==0: add(seg,st,tri(f(r),b*bpb*.95)*.55)
        if arp:
            for q in range(4): add(seg,st+q*b/4,sq(f([72,76,79,84][q]+(3 if mi and q==1 else 0)-(1 if mi and q==1 else 0)),b/4*.8,.125)*.06)
        if drums!='none':
            hats=4 if drums=='heavy' else 2
            for h in range(hats): add(seg,st+h*b/hats,nz(.04,.01),.12 if drums!='light' else .07)
            kick=(pos==0) or (drums in('full',) and pos==2) or drums=='heavy'
            if kick:
                kk=np.arange(int(.12*SR))/SR; add(seg,st,np.sin(2*np.pi*np.cumsum(55+120*np.exp(-kk/.02))/SR)*np.exp(-kk/.06),.5)
            if (drums in('full','heavy') and pos in(1,3)) or (drums=='waltz' and pos in(1,2)): add(seg,st,nz(.14,.045,3),.3)
    fade=np.minimum(1,(len(seg)-np.arange(len(seg)))/(0.04*SR)); add(music,t0,seg*fade)
# ---------- narration (processed) and ducking
subprocess.run(['ffmpeg','-loglevel','error','-y','-i','narration_raw.wav','-af','highpass=f=70,equalizer=f=3000:t=q:w=1.2:g=3,acompressor=threshold=-24dB:ratio=5:attack=2:release=60:makeup=2','-ar',str(SR),'-ac','1','narr_proc.wav'],check=True)
nar,_=sf.read('narr_proc.wav'); nar=np.pad(nar,(0,max(0,N-len(nar))))[:N]
w=int(.02*SR); r=np.sqrt(np.convolve(nar**2,np.ones(w)/w,'same')); act=r>0.02
nar*=10**(-14/20)/np.sqrt(np.mean(nar[act]**2))       # active speech at -14 dBFS RMS
talk=np.convolve(act.astype(float),np.ones(int(.25*SR))/int(.25*SR),'same')>0.05
g=np.where(talk,1.0,0.0); a=np.exp(-1/(0.06*SR))
gs=np.empty(N); s=0.0
for i in range(0,N,64): s=a**64*s+(1-a**64)*g[i]; gs[i:i+64]=s
mr=np.sqrt(np.mean(music**2)); g_talk=10**((-14-9.5)/20)/mr; g_gap=g_talk*10**(6/20)
music*=g_gap+(g_talk-g_gap)*gs
# ---------- sound effects (key of C, louder than music)
sfx=np.zeros(N)
def whoosh(t0,dur=.28,g=.35):
    n=int(dur*SR); x=rng.standard_normal(n); y=np.zeros(n); s=0
    fc=np.linspace(400,5000,n); al=np.exp(-2*np.pi*fc/SR)
    for i in range(n): s=(1-al[i])*x[i]+al[i]*s; y[i]=s
    add(sfx,t0-0.05,y/np.abs(y).max()*np.sin(np.pi*np.arange(n)/n)**2,g)
def blip(t0,m,g=.16,d=.03): add(sfx,t0,sq(f(m),d,.25),g)
def ding(t0,g=.32):
    for m in (84,91): add(sfx,t0,sq(f(m),.28,.25)*np.exp(-np.arange(int(.28*SR))/SR/.1),g)
def ticks(t0,t1,step=.075):
    k=0;t=t0
    while t<t1: blip(t,[84,88,91][k%3]); t+=step; k+=1
    ding(t1)
def boom(t0):
    n=int(2.2*SR); tb=np.arange(n)/SR; rate=np.maximum(800,9000*np.exp(-tb/.35)); step=np.cumsum(rate/SR).astype(int)
    v=rng.choice([-1.0,1.0],step.max()+2)[step]*np.exp(-tb/.7); th=np.sin(2*np.pi*np.cumsum(35+90*np.exp(-tb/.1))/SR)*np.exp(-tb/.4)
    add(sfx,t0,v*.75+th*.9)
def zap(t0,t1,m0=60,m1=96,g=.18):
    n=int((t1-t0)*SR); fr=f(m0)*(f(m1)/f(m0))**(np.arange(n)/n); ph=np.cumsum(fr)/SR%1; add(sfx,t0,np.where(ph<.25,1.,-1.)*np.minimum(1,(n-np.arange(n))/(.02*SR)),g)
def chime(t0):
    for i,m in enumerate([84,88,91,96]): add(sfx,t0+i*.06,sq(f(m),.35,.125)*np.exp(-np.arange(int(.35*SR))/SR/.12),.22)
sc=tl['scenes']
for i,s in enumerate(sc):
    st,d=s['start'],s['end']-s['start']
    if i>0: whoosh(st)
    if i==0: h=tl['hook']; add(sfx,h-0.6,np.repeat(rng.choice([-1.,1.],int(.6*SR)//40+1),40)[:int(.6*SR)]*np.linspace(0,1,int(.6*SR))**2,.25); boom(h)
    if i==1: ticks(st+.2,st+.2+.8*d,.09)
    if i==2:
        ticks(st+.3,st+.3+.35*d); ticks(st+.5*d,st+.9*d)
        for q in np.arange(st+.3,st+d,1.1): zap(q,q+.12,96,72,.08)
    if i==3: ticks(st+1,st+1+.4*d,.1)
    if i==4: zap(st+.02,st+.4,72,96,.15); ticks(st+.2,st+.2+.75*d,.11)
    if i==5: chime(st+.3*d); ticks(st+.4*d,st+.9*d,.1)
    if i==6:
        for k in range(12): blip(st+k*.08,[72,76,79,84][k%4]+12*(k//4),.14,.06)
        ding(st+.5*d)
    if i==7: zap(st+.5,st+.5+.45*d,48,84,.1); ticks(st+.55*d,st+.95*d,.12)
    if i==8: boom_n=int(.5*SR); add(sfx,st,np.sin(2*np.pi*np.cumsum(f(36)*np.ones(boom_n))/SR)*np.exp(-np.arange(boom_n)/SR/.2),.6); add(sfx,st,nz(.3,.08,2),.25)
    if i==9: whoosh(st+.5*d,.5,.3); ticks(st+.525*d,st+.95*d,.15)
    if i==10:
        n=int(.5*d*SR); tt=np.arange(n)/SR; fr=f(79)*(1+.06*np.sin(2*np.pi*7*tt)); add(sfx,st,np.sin(2*np.pi*np.cumsum(fr)/SR)*.5*np.minimum(1,tt/.3),.2); zap(st+.5*d,st+.5*d+.3,84,60,.15)
    if i==11: [blip(st+.02+k*.07,m,.25,.08) for k,m in enumerate([83,88,95])]
mix=nar+music*0.5+sfx*0.4
mix[:int(tl.get('cold',0)*SR)]=0   # silent cold open
sf.write('mix_float.wav',np.stack([mix,mix],1).astype('float32'),SR,subtype='FLOAT')
subprocess.run(['ffmpeg','-loglevel','error','-y','-i','mix_float.wav','-af','alimiter=limit=0.95:level=false','final.wav'],check=True)
print('done; music talk/gap gains',round(g_talk,3),round(g_gap,3))

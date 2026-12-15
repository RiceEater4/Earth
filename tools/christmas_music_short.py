import numpy as np, wave
sr=44100; T=4.4; n=int(sr*T); t=np.arange(n)/sr; rng=np.random.default_rng(7)
Q=0.16; BOOM=2.3
def f(m): return 440*2**((m-69)/12)
def sq(freq,dur,duty=0.25,vol=1.0):
    k=np.arange(int(dur*sr))/sr; ph=(k*freq)%1
    w=np.where(ph<duty,1.0,-1.0)
    env=np.minimum(1,(len(k)-np.arange(len(k)))/(0.012*sr))*(0.55+0.45*np.exp(-k/0.08))
    return w*env*vol
def tri(freq,dur,vol=1.0):
    k=np.arange(int(dur*sr))/sr; ph=(k*freq)%1
    w=np.round((4*np.abs(ph-0.5)-1)*7)/7   # 4-bit stepped triangle like old consoles
    env=np.minimum(1,(len(k)-np.arange(len(k)))/(0.01*sr))
    return w*env*vol
def add(buf,start,sig):
    i=int(start*sr)
    if i>=len(buf): return
    j=min(len(buf),i+len(sig)); buf[i:j]+=sig[:j-i]
lead=np.zeros(n); harm=np.zeros(n); bass=np.zeros(n); arp=np.zeros(n); drums=np.zeros(n)
E5,G5,C5,D5=76,79,72,74
F5=77
mel=[(E5,1),(E5,1),(E5,2),(E5,1),(E5,1),(E5,2),(E5,1),(G5,1),(C5,1.5),(D5,0.5),(E5,4),(F5,1),(F5,1),(F5,1.5),(F5,0.5),(F5,1),(E5,1),(E5,1),(E5,0.5),(E5,0.5),(E5,1),(D5,1),(D5,1),(E5,1),(D5,2),(G5,2)]
tt=0
for m,b in mel:
    add(lead,tt,sq(f(m),b*Q,0.25,0.5)); add(harm,tt,sq(f(m-12+ (0 if m!=E5 else -3)),b*Q,0.5,0.18)); tt+=b*Q
# bass: octave bounce on eighths, C then G
for e in range(int(T/(Q/2))):
    st=e*Q/2; beat=int(st/Q)
    bar=beat//4
    root=[48,48,48,48,41,48,50,43,43][min(bar,8)]
    root=root if beat%4<2 or bar>=4 else (43 if root==48 else root)
    add(bass,st,tri(f(root+(12 if e%2 else 0)),Q/2*0.9,0.55))
# fast arpeggio sparkle (C major) on 32nds, quiet
for e in range(int(T/(Q/4))):
    add(arp,e*Q/4,sq(f([72,76,79,84][e%4]+12),Q/4*0.8,0.125,0.07))
# drums: NES-style noise: hats on eighths, snare on 2 & 4, kick on 1 & 3
def noise(dur,decay,vol,lp=1):
    L=int(dur*sr); x=np.repeat(rng.choice([-1.0,1.0],L//lp+1),lp)[:L]
    return x*np.exp(-np.arange(L)/(decay*sr))*vol
for e in range(int(T/(Q/2))):
    st=e*Q/2; add(drums,st,noise(0.05,0.012,0.18))
    if e%4==2: add(drums,st,noise(0.15,0.05,0.35,lp=3))
    if e%4==0:
        k=np.arange(int(0.12*sr))/sr; add(drums,st,np.sin(2*np.pi*np.cumsum(60+120*np.exp(-k/0.02))/sr)*np.exp(-k/0.06)*0.5)
# sleigh bells: bright noise jingles on every quarter + offbeat
for e in range(int(T/(Q/2))):
    L=int(0.09*sr); k=np.arange(L)
    jb=np.sign(np.sin(2*np.pi*np.array([5200,6900,8100])[:,None]*k/sr)).sum(0)/3
    add(drums,e*Q/2,jb*np.exp(-k/(0.025*sr))*(0.12 if e%2 else 0.18))
music=lead+harm+bass+arp+drums
# duck music under the boom, then ending fade
tb=np.clip(t-BOOM,0,None)
music*=np.where(t<BOOM,1,1-0.55*np.exp(-tb/0.6))
# 8-bit explosion: low-rate LFSR-style noise with falling pitch + thump, bitcrushed
on=t>=BOOM
rate=np.maximum(800,9000*np.exp(-tb/0.35))         # noise "pitch" falls like NES explosions
step=np.cumsum(rate/sr).astype(int)
vals=rng.choice([-1.0,1.0],step.max()+2)
boom=vals[step]*np.exp(-tb/0.7)*on*0.9
thump=np.sin(2*np.pi*np.cumsum(35+90*np.exp(-tb/0.1))/sr)*np.exp(-tb/0.4)*on*0.9
# pre-boom rumble (crunchy) building up
pre=(t<BOOM)*np.clip(t/BOOM,0,1)**2
rum=np.repeat(rng.choice([-1.0,1.0],n//40+1),40)[:n]*pre*0.22
mix=music*0.75+boom+thump+rum
mix=np.tanh(mix*1.1)
mix=np.round(mix*48)/48                               # bit-crush for the pixel sound
mix*=np.clip((T-t)/0.3,0,1)
mix=mix/np.abs(mix).max()*0.9
st=np.stack([mix,mix],1); st=(st*32767).astype('<i2')
w=wave.open('xmas_k.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes()); w.close(); print('ok')

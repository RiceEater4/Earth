import re, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
SR=24000
LINES=[
 ("WHAT IF?",          "What if Earth actually exploded?"),
 ("THE AFTERMATH",     "Same rock, same mass. Just… a billion pieces."),
 ("THE ISS",           "Astronauts on the ISS|I_S_S? Debris flies out at over 11|eleven kilometers per second. Way faster than their 28,000|twenty-eight_thousand km/h.|kilometers_an_hour."),
 ("THE MOON",          "The Moon loses its anchor. Moving about 1|one kilometer per second, it would drift off… and orbit the Sun alone."),
 ("THE SUN",           "The Sun doesn't even find out for 8|eight minutes. That's how long the flash takes to get there."),
 ("MARS",              "On Mars, a new star flares up 3|three to 22|twenty-two minutes later, depending on where Mars is."),
 ("NEW ASTEROID BELT", "Then our rubble might spread into a ring around the Sun… a new asteroid belt made of oceans, cities… and you."),
 ("THE COST",          "And the cost? About 2.5|two_point_five times 10|ten to the 32|thirty-two joules. Roughly a week of the Sun's entire output."),
 ("THE TWIST",         "But here's the twist."),
 ("16 PSYCHE",         "Planets may have shattered before. Asteroid 16|sixteen Psyche|Sigh-key might be the metal core of a smashed baby planet. NASA launched a probe there in October 2023.|twenty_twenty-three. It arrives in 2029.|twenty_twenty-nine."),
 ("BILLIONS OF YEARS LATER","So in a few billion years… aliens might send a probe to us."),
 ("FOLLOW",            "Follow for more what ifs. And comment what Earth should be next."),
]
GAP=0.32
k=Kokoro('../kokoro/kokoro-v1.0.onnx','../kokoro/voices-v1.0.bin')
def syl(w):
    return max(1,len(re.findall(r'[aeiouy]+',w.lower())))+0.35
def rmsframes(a,hop=240):
    n=len(a)//hop; return np.array([np.sqrt(np.mean(a[i*hop:(i+1)*hop]**2))+1e-9 for i in range(n)]),hop
OFFSET=1.0
out=[]; t=OFFSET; audio=[]
for li,(label,text) in enumerate(LINES):
    toks=[]
    for raw in text.split(' '):
        disp,spk=(raw.split('|')+[None])[:2]
        if spk is None: spk=raw
        spk=spk.replace('_',' ')
        toks.append((disp,spk))
    spoken=' '.join(s for _,s in toks)
    a,sr=k.create(spoken,voice='am_michael',speed=1.12,lang='en-us'); assert sr==SR
    r,hop=rmsframes(a); db=20*np.log10(r/r.max())
    on=np.where(db>-38)[0]; s0=max(0,on[0]-1)*hop; s1=min(len(a),(on[-1]+2)*hop)
    a=a[s0:s1]; r,hop=rmsframes(a); db=20*np.log10(r/r.max())
    dur=len(a)/SR
    # inner pauses
    quiet=db<-34; pauses=[]; i=0
    while i<len(quiet):
        if quiet[i]:
            j=i
            while j<len(quiet) and quiet[j]: j+=1
            if (j-i)*hop/SR>=0.08 and i>0 and j<len(quiet): pauses.append(((i*hop)/SR,(j*hop)/SR))
            i=j
        else: i+=1
    bidx=[ti for ti,(d,s) in enumerate(toks[:-1]) if re.search(r'[.,?…!]$',s.strip())]
    segs_t=[]
    if pauses and len(pauses)>=len(bidx) and bidx:
        chosen=sorted(sorted(pauses,key=lambda p:p[1]-p[0])[-len(bidx):])
        edges=[0.0]+[x for p in chosen for x in p]+[dur]
        segs_t=[(edges[2*q],edges[2*q+1]) for q in range(len(bidx)+1)]
    else:
        bidx=[]; segs_t=[(0.0,dur)]
    groups=[]; st=0
    for b in bidx+[len(toks)-1]:
        groups.append(list(range(st,b+1))); st=b+1
    words=[]
    for g,(ga,gb) in zip(groups,segs_t):
        ws=[sum(syl(x) for x in toks[ti][1].split()) for ti in g]; tot=sum(ws); c=ga
        for ti,w in zip(g,ws):
            words.append({"w":toks[ti][0],"t":round(t+c,3)}); c+=(gb-ga)*w/tot
    out.append({"label":label,"line_start":round(t,3),"line_end":round(t+dur,3),"words":words})
    audio.append((t,a)); t+=dur+GAP
total=round(t+0.9,3)
for i,s in enumerate(out):
    s["start"]=OFFSET if i==0 else round(s["line_start"]-0.12,3)
for i,s in enumerate(out):
    s["end"]=out[i+1]["start"] if i+1<len(out) else total
hook=[w for w in out[0]["words"] if w["w"].lower().startswith("exploded")][0]["t"]
tl={"fps":30,"total":total,"hook":hook,"cold":OFFSET,"scenes":out}
json.dump(tl,open('full2/timeline.json','w'),indent=1)
buf=np.zeros(int(total*SR))
for st,a in audio: i=int(st*SR); buf[i:i+len(a)]+=a
sf.write('full2/narration_raw.wav',buf,SR)
print('total',total,'hook',hook)
for s in out: print(f"{s['start']:6.2f}-{s['end']:6.2f}  {s['label']:24s} {' '.join(w['w'] for w in s['words'])[:60]}")

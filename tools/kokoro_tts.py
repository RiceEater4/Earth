import sys, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('kokoro/kokoro-v1.0.onnx','kokoro/voices-v1.0.bin')
print([v for v in k.get_voices() if v.startswith('am_')])
for v in ['am_michael','am_adam','am_onyx']:
    a,sr=k.create("What if Earth suddenly exploded?",voice=v,speed=1.0,lang='en-us')
    sf.write(f'kokoro_{v}.wav',a,sr); print(v,len(a)/sr)

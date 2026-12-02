import sys, subprocess, wave, numpy as np
sys.path.insert(0,'/home/claude/histoires-animees/src')
import sfx
TOTAL=20.5
V=[(0.3,"Voici Petit Bus. Il adore rouler !"),(4.4,"Le soleil brille. Petit Bus part à l'aventure."),(10.9,"Oh ! Une grosse flaque !"),(13.5,"Splash ! Petit Bus rigole."),(16.7,"Abonne-toi pour suivre ses aventures !")]
S=[(0.3,"pop",.8),(4.3,"ding",.5),(10.8,"oops",.7),(13.0,"whoosh",.9),(13.05,"thud",.6),(13.6,"sparkle",.8),(16.6,"pop",.7)]
for k in range(30): S.append((0.5+k*0.34 if k*0.34<10.2 else 99,"tick",.12))
S=[s for s in S if s[0]<TOTAL]
if '--tts' in sys.argv:
    from kokoro_onnx import Kokoro; import soundfile as sf
    k=Kokoro("/home/claude/models/kokoro-v1.0.int8.onnx","/home/claude/models/voices-v1.0.bin")
    for i,(t,s) in enumerate(V):
        a,sr=k.create(s,voice="ff_siwis",speed=1.0,lang="fr-fr");sf.write(f"/tmp/bs_raw{i}.wav",a,sr)
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"/tmp/bs_raw{i}.wav","-ar","24000","-ac","1",f"/tmp/bs_{i}.wav"],check=True);print(i,t,round(t+len(a)/sr,2))
else:
    a=sfx.mix(S,TOTAL)[:int(TOTAL*sfx.SR)]*0.4
    for i,(t,s) in enumerate(V):
        with wave.open(f"/tmp/bs_{i}.wav") as w: sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),"<i2").astype(float)/32768
        x=np.interp(np.arange(int(len(x)*sfx.SR/sr))/(sfx.SR/sr),np.arange(len(x)),x)*1.6;j=int(t*sfx.SR);a[j:j+len(x)]+=x[:len(a)-j]
    sfx.write_wav(sys.argv[1],(a/max(1e-6,np.abs(a).max())*0.9).astype(np.float32))

import numpy as np,subprocess
from scipy.signal import butter,sosfilt
SR=48000
def load(p,af='anull'):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.float32).reshape(-1,2).copy()
v=np.load('voice.npy');N=len(v)
def pipe(x,af):
    b=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',af,'-ar',str(SR),'-f','f32le','-'],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout
    return np.frombuffer(b,np.float32).reshape(-1,2)
def fit(x):
    y=np.zeros((N,2));y[:min(N,len(x))]=x[:N];return y
def lufs(x):
    e=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','ebur128','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode()
    return float(e.rsplit('I:',1)[1].split()[0])
v=fit(pipe(v,'highpass=f=75,dynaudnorm=f=250:g=15:m=5:p=0.5,volume=4dB,acompressor=threshold=-20dB:ratio=3:attack=6:release=90,equalizer=f=3200:t=q:w=1:g=2,alimiter=limit=0.6:level=0'))
v*=10**((-15.5-lufs(v))/20)
m=load('audio/music_a.mp3');m=np.concatenate([m,m])[:N]
m*=10**((-29-lufs(m))/20)
t=np.arange(N)/SR
low=sosfilt(butter(4,420,fs=SR,output='sos'),m,axis=0)*1.5
o=np.interp(t,[19.05,19.45],[0,1])[:,None]                 # la musique s'ouvre sur « musique »
g=np.interp(t,[0,.3,33.3,33.7,35.18,35.24,35.3,36.3,36.5,52.9,53.2,53.6,54.1],[0,1,1,.35,.2,1.9,1.9,1.9,1,1,1.7,1.7,0])[:,None]
music=(low*(1-o)+m*o)*g
fx=np.zeros((N,2))
def put(n,at,db):
    x=load(f'audio/{n}.mp3');p=np.abs(x).max();x*=10**(db/20)/p
    a=int(np.argmax(np.abs(x).max(1)>10**(db/20)*.35)) if n not in('whoosh1','whoosh2') else int(np.argmax(np.abs(x).max(1)))
    s=int(at*SR)-a;b=max(0,-s);s=max(0,s);L=min(len(x)-b,N-s);fx[s:s+L]+=x[b:b+L]
for n,at,d in [('whoosh1',2.62,-15),('whoosh2',4.7,-17),('snip',5.56,-9),('snip',6.48,-9),('impact',9.2,-10),('glitch',13.18,-13),('whoosh2',14.2,-14),('whoosh1',16.6,-15),('shutter',16.72,-10),
 ('pop',19.12,-13),('whoosh2',20.68,-13),('whoosh1',27.32,-14),('pop',30.5,-15),('whoosh2',33.6,-15),('impact',35.24,-5),('pop',37.84,-10),('whoosh1',43.38,-15),('whoosh2',44.9,-17),
 ('pop',48.0,-13),('pop',48.56,-13),('pop',49.28,-13),('pop',50.06,-13)]:put(n,at,d)
print('pics',[round(float(np.abs(q).max()),2) for q in(v,music,fx)])
x=pipe(v+music+fx,'alimiter=limit=0.8:attack=3:release=60:level=0')
x.astype(np.float32).tofile('mix.f32')
def rms(y,a,b):return 20*np.log10(np.sqrt((y[int(a*SR):int(b*SR)]**2).mean())+1e-9)
print('voix/musique (avant,après)',[(round(rms(v,a,b),1),round(rms(music,a,b),1)) for a,b in((1,18),(21,33),(39,52))])
import json,re
def ln(extra,out):
    return subprocess.run(['ffmpeg','-hide_banner','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','mix.f32','-af','loudnorm=I=-14:TP=-1.5:LRA=11'+extra,'-ar','48000',*out],capture_output=True,text=True).stderr
j=json.loads(re.search(r'\{[^{}]*\}',ln(':print_format=json',['-f','null','-']).rsplit('Parsed_loudnorm',1)[1]).group())
ln(f":measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}",['mix.wav']);print(j['input_i'],j['input_tp'])

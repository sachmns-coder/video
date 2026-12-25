import json,subprocess,numpy as np
SR=48000;F=25
def load(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.float32).reshape(-1,2).copy()
S=[(.32,2.92,'A'),(3.32,5.28,'B'),(5.80,6.80,'C1'),(7.80,8.72,'C2'),(9.00,10.08,'C3'),(10.12,12.40,'D1'),(12.80,13.72,'D2'),
(17.36,19.24,'E1'),(19.68,20.92,'E2'),(21.72,22.88,'E3'),(24.48,26.48,'F1'),(27.72,29.28,'F2'),(35.44,38.00,'G1'),(38.28,39.28,'G2'),
(50.08,51.08,'I1'),(52.84,55.20,'I2'),(55.68,56.24,'I3'),(56.72,58.76,'I4'),(59.32,62.32,'I5'),(62.88,64.76,'I6'),
(67.72,72.16,'J1'),(72.48,74.00,'J2'),(77.96,80.08,'K1'),(80.44,82.24,'K2'),(82.76,84.36,'L1'),(84.56,86.64,'L2'),(87.00,87.88,'L3'),
(90.16,91.20,'M1'),(91.36,91.84,'M2'),(92.16,93.00,'M3'),(93.40,94.08,'M4'),(94.32,94.72,'M5'),(95.76,97.24,'N'),(97.64,99.40,'O')]
W=[w for w in json.load(open('transcripts/rush.json'))['words'] if w['type']=='word']
src=load('rush.mp4');out=[];words=[];segs=[];t=0
for a,b,n in S:
    x=src[round(a*SR):round(b*SR)].copy();k=int(.02*SR);r=np.linspace(0,1,k)[:,None];x[:k]*=r;x[-k:]*=r[::-1];out.append(x)
    segs.append(dict(n=n,src=a,start=round(t,3),end=round(t+b-a,3)))
    inn=[w for w in W if w['start']>=a-.05 and w['end']<=b+.05]
    cut=[w['text'] for w in W if w not in inn and w['end']>a+.02 and w['start']<b-.02]
    if cut:print('PARTIEL',n,cut)
    for w in inn:words.append(dict(t=w['text'],s=round(t+w['start']-a,3),e=round(t+w['end']-a,3),seg=n))
    t+=b-a
fr=sum(round((b-a)*F) for a,b,_ in S);print('durée',t,'images',fr)
np.save('voice.npy',np.concatenate(out));json.dump(dict(dur=round(t,3),segs=segs,words=words),open('cut.json','w'),ensure_ascii=False)
sel='+'.join(f"between(n,{round(a*F)},{round(b*F)-1})" for a,b,_ in S)
up="scale=1920:1080:flags=lanczos,unsharp=5:5:0.5:3:3:0.0"
gr="curves=all='0/0 0.25/0.21 0.5/0.52 0.75/0.81 1/1',colorbalance=rs=-.03:bs=.05:rm=.03:bm=-.03:rh=.03:bh=-.04,eq=saturation=1.14,vignette=PI/5"
enc=['-an','-c:v','libx264','-preset','veryfast','-crf','15','-g','25','-pix_fmt','yuv420p']
fc=f"[0:v]fps=25,select='{sel}',setpts=N/25/TB,{up},split[a][b];[b]{gr}[c]"
subprocess.run(['ffmpeg','-v','error','-y','-i','rush.mp4','-filter_complex',fc,'-map','[a]',*enc,'raw.mp4','-map','[c]',*enc,'graded.mp4'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-ss','73.6','-t','6','-i','rush.mp4','-vf',f"fps=25,scale=960:540:flags=lanczos,{gr}",*enc,'pip.mp4'],check=True)
c=src[int(69.6*SR):int(71.3*SR)].mean(1);h=480
print('clap',[f"{69.6+i*.01:.2f}:{v:.2f}" for i,v in enumerate(np.abs(c[:len(c)//h*h]).reshape(-1,h).max(1)) if v>.12][:14], 'voix pic',np.abs(src).max())
for s in segs:print(s['n'],s['start'],s['end'],' '.join(f"{w['t']}@{w['s']}" for w in words if w['seg']==s['n']))

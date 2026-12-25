import json,re,math,random
random.seed(4)
D=json.load(open('cut.json'));SG={s['n']:s for s in D['segs']};DUR=D['dur']
ws=[]
for w in D['words']:
    t=w['t'].replace('Thibault','Tibo')
    if t=='?':ws[-1]['t']+=' ?';continue
    ws.append({**w,'t':t})
# --- sous-titres
G=[];cur=[]
for i,w in enumerate(ws):
    if cur and (w['seg']!=cur[-1]['seg'] or len(cur)>=3 or sum(len(x['t'])+1 for x in cur)+len(w['t'])>18 or re.search(r'[.,?]$',cur[-1]['t']) or w['t'] in('dynamique','Tibo')):
        G.append(cur);cur=[]
    cur.append(w)
G.append(cur)
cap='';js=[]
BIG={'K1','K2'}
for i,g in enumerate(G):
    a=max(.04,g[0]['s']-.04);b=G[i+1][0]['s']-.04 if i+1<len(G) else DUR-.7
    b=min(b,g[-1]['e']+.45)
    hero=g[0]['t']=='dynamique'
    c='cap'+(' hero' if hero else ' big' if g[0]['seg'] in BIG else '')
    clean=lambda t:re.sub(r'[.,]$','',t)
    cap+=f'<div class="{c}" id="c{i}">'+' '.join(f'<span id="c{i}w{k}">{clean(w["t"])}</span>' for k,w in enumerate(g))+'</div>\n'
    js.append(f'tl.set("#c{i}",{{visibility:"visible"}},{a:.3f});tl.fromTo("#c{i}",{{scale:{2.2 if hero else .82}}},{{scale:1,duration:.16,ease:"{"power4.out" if hero else "back.out(2.5)"}"}},{a:.3f});tl.set("#c{i}",{{visibility:"hidden"}},{b:.3f});')
    if len(g)>1:
        for k,w in enumerate(g):
            js.append(f'tl.set("#c{i}w{k}",{{color:"#FFE11A"}},{max(a,w["s"]-.02):.3f});')
            if k<len(g)-1:js.append(f'tl.set("#c{i}w{k}",{{color:"#fff"}},{g[k+1]["s"]-.02:.3f});')
# --- caméra : (échelle début, échelle fin)
Z=dict(A=(1.02,1.09),B=(1.2,1.24),C1=(1,1.02),C2=(1.12,1.14),C3=(1.24,1.28),D1=(1.05,1.1),D2=(1.0,1.03),E1=(1.12,1.18),E2=(1,1.04),E3=(1,1),
F1=(1,1),F2=(1,1),G1=(1.1,1.14),G2=(1.25,1.28),I1=(1,1.04),I2=(1.14,1.18),I3=(1.26,1.28),I4=(1,1),I5=(1,1),I6=(1,1.03),J1=(1,1),J2=(1,1),
K1=(1,1.04),K2=(1.12,1.15),L1=(1.16,1.2),L2=(1.02,1.07),L3=(1.24,1.27),M1=(1,1),M2=(1,1),M3=(1,1),M4=(1,1),M5=(1,1),N=(1.14,1.18),O=(1.0,1.16))
for n,(p,q) in Z.items():
    s=SG[n];js.append(f'tl.fromTo("#cam",{{scale:{p}}},{{scale:{q},duration:{s["end"]-s["start"]-.001:.3f},ease:"none",immediateRender:false}},{s["start"]:.3f});')
def shake(t,k,n=6):
    js.append(f'tl.set("#shk",{{scale:1.07}},{t:.2f});')
    for i in range(n):
        f=k*(1-i/n);js.append(f'tl.set("#shk",{{x:{random.uniform(-f,f):.1f},y:{random.uniform(-f,f):.1f}}},{t+i*.04:.2f});')
    js.append(f'tl.set("#shk",{{x:0,y:0,scale:1}},{t+n*.04:.2f});')
shake(9.2,26);shake(13.2,34,7);shake(35.24,40,10)
# --- onde sonore de la timeline
import numpy as np,subprocess
r=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','rush.mp4','-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,np.float32)
def wave(a,b,w):
    n=w//9;e=[np.abs(r[int((a+(b-a)*i/n)*8000):int((a+(b-a)*(i+1)/n)*8000)]).max() for i in range(n)]
    return ''.join(f'<rect x="{i*9+3}" y="{55-min(46,v*230+2):.1f}" width="5" height="{2*min(46,v*230+2):.1f}" rx="2.5"/>' for i,v in enumerate(e))
B=[(5.8,6.8,270),(None,'1,0 s',270),(7.8,8.72,250),(None,'0,3 s',150),(9.0,10.08,290)]
x=0;blk=''
for i,(a,b,w) in enumerate(B):
    blk+=(f'<div class="blk" id="b{i}" style="left:{x}px;width:{w-6}px"><svg width="{w-6}" height="110">{wave(a,b,w-6)}</svg></div>' if a else f'<div class="blk gap" id="b{i}" style="left:{x}px;width:{w-6}px">blanc</div>');x+=w
parts=''
for i in range(34):
    an=2*math.pi*i/34+random.uniform(-.1,.1);d=random.uniform(320,900);sz=random.choice([22,34,48,66])
    parts+=f'<i id="p{i}" style="width:{sz}px;height:{sz}px;background:{random.choice(["#FFE11A","#fff","#35C8FF"])}"></i>'
    js.append(f'tl.fromTo("#p{i}",{{x:0,y:0,opacity:1,scale:1}},{{x:{math.cos(an)*d:.0f},y:{math.sin(an)*d:.0f},scale:.35,duration:{random.uniform(.9,1.2):.2f},ease:"expo.out",immediateRender:false}},35.24);tl.to("#p{i}",{{opacity:0,duration:.25}},36.05);')
J='''
// timeline qui se coupe
tl.fromTo("#tlc",{y:-260},{y:0,duration:.3,ease:"power3.out"},4.62);
tl.fromTo("#b1",{scaleX:1},{scaleX:0,duration:.2,ease:"power3.in"},5.42);
tl.to(["#b2","#b3","#b4"],{x:-270,duration:.2,ease:"power3.in"},5.42);
tl.to("#b3",{scaleX:0,duration:.16,ease:"power3.in"},6.36);
tl.to("#b4",{x:-420,duration:.16,ease:"power3.in"},6.36);
tl.fromTo("#head",{x:0},{x:255,duration:.94,ease:"none"},4.62);
tl.to("#head",{x:510,duration:.92,ease:"none"},5.56);
tl.to("#head",{x:800,duration:1.08,ease:"none"},6.48);
tl.to("#tlc",{y:-260,duration:.22,ease:"power2.in"},7.56);
// flash + bandes « effets »
tl.fromTo(".bar",{x:-2200},{x:2200,duration:.34,ease:"power2.inOut",stagger:.04},13.12);
// fond vert
tl.fromTo("#gl",{x:-720},{x:0,duration:.26,ease:"power4.out"},14.08);
tl.fromTo("#gr",{x:720},{x:0,duration:.26,ease:"power4.out"},14.08);
tl.to("#gl",{x:-720,duration:.2,ease:"power3.in"},14.84);tl.to("#gr",{x:720,duration:.2,ease:"power3.in"},14.84);
// image
tl.fromTo("#photo",{scale:0,rotation:-30},{scale:1,rotation:5,duration:.38,ease:"back.out(1.8)"},16.52);
tl.to("#photo",{rotation:2,scale:1.06,duration:1.46,ease:"sine.inOut"},16.92);
tl.fromTo("#pf",{opacity:1},{opacity:0,duration:.5,ease:"power2.out"},16.62);
tl.to("#photo",{x:700,rotation:25,duration:.2,ease:"power3.in"},18.4);
// musique
tl.fromTo("#eq",{scale:0},{scale:1,duration:.3,ease:"back.out(2)"},19.06);
for(let k=0;k<7;k++)for(let j=0;j<8;j++)tl.to("#e"+k,{scaleY:.25+((k*37+j*53)%70)/90,duration:.107,ease:"sine.inOut"},19.1+j*.107);
tl.to("#eq",{scale:0,duration:.18,ease:"back.in(2)"},19.96);
// colorimétrie
tl.fromTo("#gwrap",{clipPath:"inset(0% 100% 0% 0%)"},{clipPath:"inset(0% 0% 0% 0%)",duration:.84,ease:"power2.inOut"},20.26);
tl.fromTo("#wl",{x:-20},{x:1930,duration:.84,ease:"power2.inOut"},20.26);
// incrustation
tl.fromTo("#pip",{scale:0,rotation:-12},{scale:1,rotation:-2,duration:.36,ease:"back.out(1.7)"},27.24);
tl.to("#pip",{scale:1.08,duration:.18,ease:"power2.out"},30.42);tl.to("#pip",{scale:1,duration:.3,ease:"power2.inOut"},30.62);
tl.to("#pip",{x:-760,duration:.24,ease:"power3.in"},32.74);
// boule d'énergie
tl.fromTo("#ball",{scale:0},{scale:1,duration:.5,ease:"back.out(1.6)"},33.36);
tl.fromTo(".r1",{rotation:0},{rotation:540,duration:1.88,ease:"none"},33.36);
tl.fromTo(".r2",{rotation:0},{rotation:-400,duration:1.88,ease:"none"},33.36);
tl.to("#ball",{scale:1.12,duration:.22,yoyo:true,repeat:3,ease:"sine.inOut"},33.88);
tl.to("#ball",{scaleX:.25,scaleY:1.15,x:50,y:50,duration:.24,ease:"power3.in"},34.98);
tl.set("#ball",{opacity:0},35.24);
tl.fromTo("#ring",{scale:0,opacity:1},{scale:9,opacity:0,duration:.8,ease:"expo.out",immediateRender:false},35.24);
tl.fromTo("#flash",{opacity:0},{opacity:.85,duration:.04},35.2);tl.to("#flash",{opacity:0,duration:.36,ease:"power2.out"},35.26);
// haltère sur le doigt
tl.fromTo("#bell",{scale:0,y:120},{scale:1,y:0,duration:.34,ease:"back.out(2)"},37.72);
tl.fromTo("#bells",{rotation:-20},{rotation:340,duration:1.24,ease:"power1.out"},37.72);
// identité
tl.fromTo("#idb",{x:-900},{x:0,duration:.34,ease:"power4.out"},43.28);
tl.fromTo("#ida",{x:-900},{x:0,duration:.34,ease:"power4.out"},44.8);
tl.to("#ida",{x:-900,duration:.22,ease:"power3.in"},47.1);tl.to("#idb",{x:-900,duration:.22,ease:"power3.in"},47.16);
// liste
[47.96,48.52,49.24,50.02].forEach((t,i)=>{tl.fromTo("#k"+i,{x:700},{x:0,duration:.28,ease:"back.out(1.3)"},t-.06);tl.fromTo("#v"+i,{strokeDashoffset:60},{strokeDashoffset:0,duration:.2,ease:"power2.out"},t+.2);});
tl.to(".ck",{x:700,duration:.22,ease:"power3.in",stagger:.03},50.7);
// fin
tl.fromTo("#end",{opacity:0},{opacity:1,duration:.5,ease:"power2.in"},53.6);
'''
C=lambda s,e:f'class="clip" data-start="{s}" data-duration="{round(e-s,3)}"'
marks=''.join(f'<b style="left:{x}%;top:{y}%">+</b>' for x in(22,72) for y in(12,37,62,87))
H=f'''<!doctype html><html lang="fr"><head><meta charset="UTF-8"><script src="assets/gsap.min.js"></script><style>
@font-face{{font-family:"AB";src:url(assets/fonts/ab.ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1920px;height:1080px;overflow:hidden;background:#000}}
#root{{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:"AB";color:#fff}}
#shk,#cam,#gwrap,video.f,.full{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
#shk{{left:-0px}}#cam{{transform-origin:46% 34%}}
.cap{{position:absolute;left:0;width:1920px;text-align:center;top:878px;font-size:88px;line-height:1.1;text-transform:uppercase;visibility:hidden;white-space:nowrap;-webkit-text-stroke:16px #0b0b0b;paint-order:stroke fill;text-shadow:0 8px 0 rgba(0,0,0,.45)}}
.cap.big{{font-size:128px;top:842px}}.cap.hero{{font-size:226px;top:760px;color:#FFE11A;-webkit-text-stroke-width:26px}}
#tlc{{position:absolute;left:345px;top:30px;width:1230px;height:110px}}
.blk{{position:absolute;top:0;height:110px;background:#2f6bff;border-radius:12px;overflow:hidden;transform-origin:0 50%}}.blk rect{{fill:#fff}}
.gap{{background:#ff3b30;font-size:34px;line-height:110px;text-align:center;text-transform:uppercase}}
#head{{position:absolute;left:0;top:-14px;width:8px;height:138px;background:#FFE11A;border-radius:4px}}
.bar{{position:absolute;left:0;width:1920px;height:150px;mix-blend-mode:screen}}
#gl,#gr{{position:absolute;top:0;width:560px;height:1080px;background:#00b83f}}#gl{{left:0}}#gr{{right:0}}#gl b,#gr b{{position:absolute;font-size:70px;color:#008a2e}}
#photo{{position:absolute;left:1385px;top:70px;width:440px;height:520px;background:#fff;border-radius:8px;box-shadow:0 24px 60px rgba(0,0,0,.55)}}
#photo img,#pf{{position:absolute;left:22px;top:22px;width:396px;height:396px}}#pf{{background:#fff}}#photo p{{position:absolute;bottom:26px;width:440px;text-align:center;color:#111;font-size:40px}}
#eq{{position:absolute;left:1330px;top:120px;width:430px;height:230px;display:flex;gap:18px;align-items:flex-end}}#eq i{{flex:1;height:230px;background:#FFE11A;border-radius:10px;transform-origin:50% 100%;transform:scaleY(.4)}}
#wl{{position:absolute;left:0;top:0;width:10px;height:1080px;background:#fff}}
#pip{{position:absolute;left:52px;top:52px;width:592px;height:333px;border:10px solid #FFE11A;border-radius:20px;overflow:hidden;background:#111;box-shadow:0 20px 50px rgba(0,0,0,.5)}}#pip video{{position:absolute;left:0;top:0;width:572px;height:313px;object-fit:cover}}
#ball{{position:absolute;left:1145px;top:355px;width:330px;height:330px}}#ball div{{position:absolute;inset:0;border-radius:50%}}
.core{{background:radial-gradient(circle,#fff 0 16%,#9be7ff 30%,#2aa8ff 48%,rgba(20,90,255,.35) 62%,rgba(20,90,255,0) 72%)}}
.r1{{border:9px solid transparent;border-top-color:#FFE11A;border-left-color:#FFE11A;transform-origin:50% 50%}}.r2{{border:6px solid transparent;border-bottom-color:#fff;border-right-color:#fff}}
#burst{{position:absolute;left:1360px;top:570px}}#burst i{{position:absolute;border-radius:50%;opacity:0}}#ring{{position:absolute;left:-110px;top:-110px;width:220px;height:220px;border:14px solid #fff;border-radius:50%;opacity:0}}
#flash{{background:#fff;opacity:0}}
#bell{{position:absolute;left:1398px;top:120px;width:420px;height:300px}}
#idb,#ida{{position:absolute;left:0;height:104px;line-height:104px;padding:0 44px 0 76px;font-size:62px;white-space:nowrap}}#idb{{top:626px;background:#FFE11A;color:#0b0b0b}}#ida{{top:730px;background:#0b0b0b;font-size:44px;height:80px;line-height:80px}}
.ck{{position:absolute;right:72px;width:500px;height:112px;background:#0b0b0b;border-radius:18px;line-height:112px;padding-left:128px;font-size:52px}}.ck svg{{position:absolute;left:28px;top:20px}}.ck path{{fill:none;stroke:#0b0b0b;stroke-width:11;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:60}}
#end{{background:#000;opacity:0}}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080" data-fps="25">
<div id="shk"><div id="cam">
<video id="vraw" class="clip f" data-start="0" data-duration="21.16" data-media-start="0" data-track-index="0" src="assets/raw.mp4" muted playsinline></video>
<div id="gwrap"><video id="vgr" class="clip f" data-start="20.24" data-duration="{DUR-20.24:.2f}" data-media-start="20.24" data-track-index="1" src="assets/graded.mp4" muted playsinline></video></div>
</div></div>
<div id="s1" {C(4.6,7.8)} data-track-index="2"><div id="tlc">{blk}<div id="head"></div></div></div>
<div id="s2" {C(13.1,13.64)} data-track-index="2"><div class="bar" style="top:120px;background:#ff2d55"></div><div class="bar" style="top:430px;background:#35C8FF;height:90px"></div><div class="bar" style="top:660px;background:#FFE11A;height:200px"></div></div>
<div id="s3" {C(14.08,15.04)} data-track-index="2"><div id="gl">{marks}</div><div id="gr">{marks}</div></div>
<div id="s4" {C(16.52,18.6)} data-track-index="2"><div id="photo"><img src="assets/photo.jpg"><div id="pf"></div><p>l'image</p></div></div>
<div id="s5" {C(19.04,20.16)} data-track-index="2"><div id="eq">{''.join(f'<i id="e{k}"></i>' for k in range(7))}</div></div>
<div id="s6" {C(20.24,21.12)} data-track-index="2"><div id="wl"></div></div>
<div id="s7"><div id="pip"><video id="vpip" data-start="27.24" data-duration="5.76" data-media-start="0" data-track-index="3" src="assets/pip.mp4" muted playsinline></video></div></div>
<div id="s8" {C(33.36,36.4)} data-track-index="2"><div id="ball"><div class="core"></div><div class="r1"></div><div class="r2" style="inset:34px"></div></div><div id="burst"><div id="ring"></div>{parts}</div><div id="flash" class="full"></div></div>
<div id="s9" {C(37.72,38.96)} data-track-index="2"><div id="bell"><svg id="bells" width="420" height="300" viewBox="-210 -150 420 300" style="overflow:visible"><g stroke="#0b0b0b" stroke-width="9" stroke-linejoin="round"><rect x="-120" y="-17" width="240" height="34" fill="#d9dde3"/><rect x="-128" y="-92" width="44" height="184" rx="13" fill="#FFE11A"/><rect x="84" y="-92" width="44" height="184" rx="13" fill="#FFE11A"/><rect x="-168" y="-64" width="40" height="128" rx="12" fill="#ff3b30"/><rect x="128" y="-64" width="40" height="128" rx="12" fill="#ff3b30"/><rect x="-190" y="-17" width="22" height="34" rx="6" fill="#d9dde3"/><rect x="168" y="-17" width="22" height="34" rx="6" fill="#d9dde3"/></g></svg></div></div>
<div id="s10" {C(43.28,47.4)} data-track-index="2"><div id="idb">TIBO INSHAPE</div><div id="ida">31 ans · vidéaste</div></div>
<div id="s11" {C(47.86,51.1)} data-track-index="2">{''.join(f'<div class="ck" id="k{i}" style="top:{150+i*136}px"><svg width="72" height="72"><rect width="72" height="72" rx="16" fill="#FFE11A"/><path id="v{i}" d="M18 38 L31 51 L55 23"/></svg>{t}</div>' for i,t in enumerate(["MUSIQUE","COLO","EFFETS","TEXTE"]))}</div>
<div id="caps" class="full" data-track-kind="captions">{cap}</div>
<div id="end" class="full"></div>
</div><script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
{J}
{chr(10).join(js)}
window.__timelines["main"]=tl;tl.seek(0);</script></body></html>'''
open('hf/index.html','w').write(H);print(len(G),'groupes');print(' | '.join(' '.join(w['t'] for w in g) for g in G))

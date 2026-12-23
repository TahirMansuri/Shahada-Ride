"""Cuts the six recordings in voices/ into single lines and packs them into voices.js.
Usage: python3 tools/pack_voices.py        (needs ffmpeg, numpy, soundfile)
A recording holds one line after another with a short pause between them. The order is that of YELLS in index.html
(people, cart sellers, drivers) and then the passenger's three lines. Women's recordings leave out cart sellers and drivers."""
import base64,json,os,subprocess,tempfile
import numpy as np,soundfile as sf
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');SR=44100
PARTS={'male':[('ped',6),('cart',4),('veh',4),('fare',3)],'female':[('ped',6),('fare',3)]}
TMP=tempfile.mkdtemp()
def load(name):
  w=f'{TMP}/{name}.wav';subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{ROOT}/voices/{name}.mp3','-ac','1','-ar',str(SR),w],check=True);return sf.read(w)[0]
def lines(a,want,name):
  h=SR//100;x=a/np.abs(a).max();e=np.array([np.sqrt((x[i:i+2*h]**2).mean()) for i in range(0,len(x)-2*h,h)])
  for gap in (30,34,26,40,22):   # length of the pause between lines, in hundredths of a second
    out=[];s=None;last=0
    for i,v in enumerate(e):
      if v>.02:s=i if s is None else s;last=i
      elif s is not None and i-last>gap:out.append((s,last+2));s=None
    if s is not None:out.append((s,last+2))
    out=[q for q in out if q[1]-q[0]>12]
    if len(out)==want:return [a[max(0,(s-3)*h):(t+8)*h].copy() for s,t in out]
  raise SystemExit(f'{name}: found {len(out)} lines, expected {want}')
def level(a): # same loudness for every line, peaks rounded off
  loud=np.sqrt(np.mean(np.sort(a**2)[len(a)//2:]));a=np.tanh(a/loud*.27*1.15)/1.0;a/=max(1,np.abs(a).max()/.94);n=SR//200;a[:n]*=np.linspace(0,1,n);a[-4*n:]*=np.linspace(1,0,4*n);return a
out={}
for lang in ('mr','hi','en'):
  got={}
  for who,parts in PARTS.items():
    cut=lines(load(f'{lang}_{who}'),sum(n for _,n in parts),f'{lang}_{who}');k=0
    for kind,n in parts:got[kind,who]=cut[k:k+n];k+=n
  track=[np.zeros(SR//10)];pos=SR//10;T={}
  for kind,n in PARTS['male']:
    T[kind]=[]
    for i in range(n):
      row=[]
      for who in ('male','female'):
        if (kind,who) not in got:continue
        a=level(got[kind,who][i]);row.append([round(pos/SR,3),round(len(a)/SR,3)]);gap=np.zeros(int(SR*.15));track+=[a,gap];pos+=len(a)+len(gap)
      T[kind].append(row)
  sf.write(f'{TMP}/t.wav',np.concatenate(track),SR);subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{TMP}/t.wav','-b:a','64k',f'{TMP}/t.mp3'],check=True)
  d=open(f'{TMP}/t.mp3','rb').read();print(lang,sum(len(r) for v in T.values() for r in v),'lines',round(pos/SR,1),'s',len(d)//1024,'KB');out[lang]={'t':T,'d':base64.b64encode(d).decode()}
open(f'{ROOT}/voices.js','w').write('/* Voices for Shahada Ride, packed by tools/pack_voices.py from the recordings in voices/.\n   t: [start, length] in seconds of each line, a man first and then a woman; d: the MP3 as base64 */\nwindow.VOICES='+json.dumps(out,separators=(',',':'))+';\n')

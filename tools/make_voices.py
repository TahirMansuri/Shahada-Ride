"""Makes voices.js: every line that people shout in the game, in Marathi, Hindi and English.
Voices come from Kokoro-82M (Apache 2.0). Needs: pip install kokoro-onnx soundfile, ffmpeg, and next to this script
kokoro-v1.0.onnx and voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx (release model-files-v1.0).
The lines must stay in the same order as YELLS and FARE in index.html."""
import base64,json,re,subprocess,sys,unicodedata,os
import numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from phonemizer.backend.espeak.wrapper import EspeakWrapper
import phonemizer,espeakng_loader
LINES={ # what is said (spelled for the voice); ped and fare lines get a man's and a woman's take
'mr':{'ped':['अरे भाऊ!','गाडी नीट चालव!','डोळे फुटले का?','अरे देवा!','थांब, पळू नको!','बाप रे!'],'cart':['अरे, माझा गाडा!','भरपाई दे! पैसे दे!','सगळी फळं गेली!','अरे माझा धंदा!'],'veh':['अरे, नवीन गाडी आहे!','ब्रेक मार ना!','लायसन्स आहे का?','अरे, ठोकली!'],'fare':['चला, लवकर चला!','धन्यवाद दादा!','उशीर झाला, मी उतरतो!']},
'hi':{'ped':['अरे भाई!','गाड़ी ठीक से चला!','आँखें हैं या बटन?','हे भगवान!','रुक, भाग मत!','बाप रे!'],'cart':['अरे, मेरा ठेला!','पैसे भर! पैसे!','सारे फल गए!','अरे मेरा धंधा!'],'veh':['अरे, नई गाड़ी है!','ब्रेक मार ना!','लाइसेंस है क्या?','अरे, ठोक दी!'],'fare':['चलो, जल्दी चलो!','धन्यवाद भैया!','देर हो गई, मैं उतर रहा हूँ!']},
'en':{'ped':['Hey, brother!','Drive properly!','Are you blind?','Oh my god!','Stop right there!','Watch out!'],'cart':['My cart!','Pay for this!','All my fruit!','There goes my day!'],'veh':['It was brand new!','Use the brakes!','Got a licence?','You hit me!'],'fare':['Come on, let us go!','Thank you, brother!','Too late, I am getting off!']}}
HERE=os.path.dirname(os.path.abspath(__file__));K=Kokoro(HERE+'/kokoro-v1.0.onnx',HERE+'/voices-v1.0.bin');VOC=set(K.tokenizer.vocab)
def phon(t,l):
  p=phonemizer.phonemize(t,language={'mr':'mr','hi':'hi','en':'en-gb'}[l],backend='espeak',preserve_punctuation=True,with_stress=True,strip=True)
  p=unicodedata.normalize('NFD',p).replace('͡','')
  if l=='mr':p=p.replace('ɟʰ','dz').replace('tʃ','ʧ').replace('c','ʧ').replace('ɟ','ʤ').replace('ɭ','l').replace('ɽ','ɖ')
  p=p.replace('r.','ɽ' if 'ɽ' in VOC else 'ɾ')
  if l=='en':
    for a,b in (('tʃ','ʧ'),('dʒ','ʤ'),('eɪ','A'),('aɪ','I'),('aʊ','W'),('əʊ','Q')):p=p.replace(a,b)
  if l=='hi':p=p.replace('cʰ','ʧʰ').replace('c','ʧ').replace('ɟ','ʤ')
  bad={c for c in p if c not in VOC};
  if bad:print('  dropped',l,t,p,bad)
  return ''.join(c for c in p if c in VOC)
def trim(a,sr):
  e=np.convolve(np.abs(a),np.ones(400)/400,'same');i=np.where(e>.012)[0];return a[max(0,i[0]-500):i[-1]+1800]
def take(t,l,voice,semi):
  a,sr=K.create(phon(t,l),voice=voice,speed=.9,is_phonemes=True,trim=False) if l!='en' else K.create(phon(t,l),voice=voice,speed=1.05,is_phonemes=True,trim=False)
  a=trim(a,sr);r=2**(semi/12) # a shout: higher, faster, harder
  a=np.interp(np.arange(0,len(a),r),np.arange(len(a)),a);a=a/np.abs(a).max();a=np.tanh(a*1.7);f=np.linspace(0,1,120);a[:120]*=f;a[-600:]*=np.linspace(1,0,600);return a/np.abs(a).max()*.92,sr
if __name__=='__main__':
  out={};
  for l,g in LINES.items():
    track=[np.zeros(2400)];T={};pos=2400
    for kind,ls in g.items():
      T[kind]=[]
      for i,t in enumerate(ls):
        row=[]
        for s in ('mf' if kind in('ped','fare') else 'm'):
          v={'m':['hm_omega','hm_psi'],'f':['hf_alpha','hf_beta']}[s][i%2];a,sr=take(t,l,v,1.1 if kind!='fare' else .4)
          sf.write(f'{HERE}/clips/{l}_{kind}{i}{s}.wav',a,sr) if os.path.isdir(HERE+'/clips') else 0
          row.append([round(pos/sr,3),round(len(a)/sr,3)]);track+=[a,np.zeros(int(sr*.18))];pos+=len(a)+int(sr*.18)
        T[kind].append(row)
    w=np.concatenate(track);sf.write('/tmp/v.wav',w,sr);subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.wav','-ac','1','-ar','24000','-b:a','40k','/tmp/v.mp3'],check=True)
    d=open('/tmp/v.mp3','rb').read();print(l,round(len(w)/sr,1),'s',len(d)//1024,'KB');out[l]={'t':T,'d':base64.b64encode(d).decode()}
  open(os.path.join(HERE,'..','voices.js'),'w').write('/* Shouts for Shahada Ride, made by tools/make_voices.py with Kokoro-82M (Apache 2.0).\n   t: [start, length] in seconds of each line, a man first and then a woman; d: the MP3 as base64 */\nwindow.VOICES='+json.dumps(out,separators=(',',':'))+';\n')

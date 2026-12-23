# कार और बस के इंजन की रिकॉर्डिंग को sounds.js में बाँधता है। रिकॉर्डिंग: Ubuntu का supertuxkart-data पैकेज (CC BY-SA 3.0),
# dpkg-deb -x से खोलकर नीचे S में उसका पता दें।
# car and bus loops: one loop, three times over, so that the middle one can be repeated without the gap MP3 adds
import subprocess,base64,json,numpy as np
S='/tmp/snd/x_supertuxkart-data/usr/share/games/supertuxkart/data/sfx/';o={}
for k,f in (('car','engine_small'),('bus','engine_large')):
  d=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',S+f+'.ogg','-ac','1','-ar','32000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
  X=2400;n=len(d)-X;q=np.linspace(0,1,X);l=d[:n].copy();l[:X]=d[:X]*np.sqrt(q)+d[n:]*np.sqrt(1-q);l*=.2/l.std();l=np.tanh(l*1.1)/1.1
  t=np.concatenate([l[-16000:],l,l[:16000]]).astype(np.float32);p=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','32000','-ac','1','-i','-','-c:a','libmp3lame','-b:a','56k','-f','mp3','-'],input=t.tobytes(),capture_output=True).stdout
  o[k]={'s':.5,'n':round(n/32000,5),'d':base64.b64encode(p).decode()};print(k,n/32000,len(p))
# three street dogs, two barks each, all CC0 recordings from freesound.org (through the ESC-50 collection on GitHub): felix.blume 199261, ahill86 207124, UnderlinedDesigns 191687
E='/tmp/snd/esc/d/';parts=[np.zeros(6400,np.float32)];cuts=[];at=6400
for f,ts in (('4-199261-A-0',((.06,.27),(.29,.55))),('4-207124-A-0',((.08,.42),(.66,1.05))),('4-191687-A-0',((.29,.72),(.78,1.2)))):
  d=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',E+f+'.wav','-ac','1','-ar','32000','-f','f32le','-'],capture_output=True).stdout,np.float32)
  for a,b in ts:
    x=d[int(a*32000):int(b*32000)].copy();x[:160]*=np.linspace(0,1,160);k=min(len(x)//3,3200);x[-k:]*=np.linspace(1,0,k)**1.5;x*=.8/abs(x).max();cuts.append([round(at/32000,3),round(len(x)/32000,3)]);parts+=[x,np.zeros(6400,np.float32)];at+=len(x)+6400
p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','32000','-ac','1','-i','-','-c:a','libmp3lame','-b:a','56k','-f','mp3','-'],input=np.concatenate(parts).astype(np.float32).tobytes(),capture_output=True).stdout
o['dog']={'s':0,'n':round(at/32000,3),'c':cuts,'d':base64.b64encode(p).decode()};print('dog',cuts,len(p))
# a light sprinkle of rain: "Wind and Sprinkling Rain" by asbestos bill, CC0 (freesound.org, through ESC-50)
d=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/tmp/snd/esc/rain/4-181286-A-10.wav','-af','highpass=f=260,highpass=f=260,lowpass=f=7000','-ac','1','-ar','32000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
d=d[3200:-3200];X=19200;n=len(d)-X;q=np.linspace(0,1,X);l=d[:n].copy();l[:X]=d[:X]*np.sqrt(q)+d[n:]*np.sqrt(1-q);l*=.1/l.std();l=np.tanh(l)
t=np.concatenate([l[-16000:],l,l[:16000]]).astype(np.float32);p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','32000','-ac','1','-i','-','-c:a','libmp3lame','-b:a','56k','-f','mp3','-'],input=t.tobytes(),capture_output=True).stdout
o['rain']={'s':.5,'n':round(n/32000,5),'d':base64.b64encode(p).decode()};print('rain',n/32000,len(p))
open('sounds.js','w').write('window.SOUNDS='+json.dumps(o,separators=(',',':'))+';')

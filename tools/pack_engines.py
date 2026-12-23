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
open('sounds.js','w').write('window.SOUNDS='+json.dumps(o,separators=(',',':'))+';')

"""Turns hand-traced roads (below) and the river colour in a map screenshot into data/map.json.
Usage: python3 tools/trace_map.py osm_z15.jpg osm_z16.jpg   (OpenStreetMap views of the town at zoom 15 and 16)
Needs: numpy, opencv-python. Paste the result into MAP in index.html."""
import sys
import json,cv2,numpy as np
im15=cv2.imread(sys.argv[1]);im16=cv2.imread(sys.argv[2])
print(im15.shape,im16.shape)
S=1.864
F=lambda p:(566+(p[0]-265)*S,91+(p[1]-264)*S)
def f(*p):return [F(q) for q in p]
r=[]
def add(c,pts):r.append((c,[tuple(map(float,p)) for p in pts]))
add(2,[(566,91),(590,260),(580,345),(584,457),(617,470),(655,471),(664,478),(738,481),(781,475),(839,457),(865,445),(885,430),(925,392),(968,367),(1024,341),(1067,332),(1172,322),(1305,299)])
add(2,[(664,478),(668,525),(675,565),(707,675),(722,728),(750,826),(786,876)]+f((394,720),(402,772)))
add(2,[(786,876)]+f((345,729)))
add(2,[(566,91)]+f((285,240),(325,185),(340,158),(400,105),(455,55)))
add(2,[(566,91)]+f((155,306)))
add(2,f((0,75),(15,115),(40,170),(65,200),(95,240),(130,275),(155,306),(163,330),(163,350),(153,371),(105,375),(85,390),(68,415),(0,410)))
add(1,f((68,415),(100,468)))
add(1,[(584,457),(579,485),(564,497)]); add(1,[(617,470),(564,497),(512,525),(480,532),(408,529),(327,537)])
add(1,[(564,497),(570,550),(580,600),(592,660),(597,717),(640,723),(680,728),(722,728)])
add(1,[F((100,468)),(299,447),(320,480),(327,537),(345,600),(359,660),(366,735),(350,775),(345,830)]+f((143,700),(140,755),(128,800),(115,899)))
add(0,[(299,447),(326,422),(400,440),(455,437),(500,440),(584,457)])
add(0,[(281,458),(205,520),(193,536),(204,553),(230,535),(244,565),(327,537)])
add(0,[(345,600),(388,594),(410,594),(450,592),(487,592)])
add(0,[(408,529),(410,594)]);add(0,[(448,531),(450,592)])
add(0,[(487,531),(487,592),(500,670),(492,700)])
add(0,[(359,660),(386,658),(410,658),(440,670),(463,684),(492,700),(540,712),(597,717)])
add(0,[(410,594),(425,620),(452,628),(487,592)]);add(0,[(455,628),(463,684)])
add(0,[(388,594),(386,658),(392,805),(410,810),(412,822),(457,822),(478,880)]+f((218,743)))
add(0,[(366,735),(429,738),(427,822)]);add(0,[(410,810),(411,770)])
add(0,[(457,822),(461,795),(461,770)]);add(0,[(461,795),(495,793),(585,808),(588,716)])
add(0,[(640,723),(615,838),(617,923)]+f((293,735),(297,808),(298,855)));add(0,f((297,808),(258,814)))
add(0,[(615,838),(690,838),(750,826)])
add(1,[(707,675),(813,685),(972,692),(987,712),(987,795),(1020,827),(1046,841),(1112,850),(1190,907)])
add(1,[(839,457),(838,540),(826,575),(817,595),(813,685)])
add(0,[(786,876),(998,885)])
add(0,[(570,548),(664,524)]);add(0,[(675,565),(597,583),(612,688),(707,675)])
add(3,f((0,739),(50,745),(140,755),(220,743),(293,734),(330,730),(370,738),(392,755),(402,772),(427,890),(428,930)))
add(3,[(1305,455),(1260,520),(1135,660),(1087,740),(1030,830),(998,885)]+f((475,730),(432,890),(428,930)))
add(0,f((400,105),(437,135),(467,188)));add(0,f((390,113),(360,98),(330,88),(275,108),(230,162)))
add(0,f((449,826),(500,826),(515,805),(553,805)));add(0,f((500,826),(515,865),(560,850),(580,822),(530,824),(515,805)))
# split graph
segs=[(c,np.array(p[i]),np.array(p[i+1])) for c,p in r for i in range(len(p)-1)]
def split(segs):
  pts=[q for s in segs for q in s[1:]]
  # crossings
  for i in range(len(segs)):
    for j in range(i):
      a,b=segs[i][1:];c,d=segs[j][1:];u=b-a;v=d-c;D=u[0]*v[1]-u[1]*v[0]
      if abs(D)<1e-6:continue
      w=c-a;t=(w[0]*v[1]-w[1]*v[0])/D;s=(w[0]*u[1]-w[1]*u[0])/D
      if .01<t<.99 and .01<s<.99:pts.append(a+u*t)
  nodes=[]
  def nid(p):
    for i,n in enumerate(nodes):
      if np.hypot(*(n-p))<5:return i
    nodes.append(p);return len(nodes)-1
  for p in pts:nid(p)
  E={}
  for c,a,b in segs:
    u=b-a;L=u@u;on=[]
    for i,n in enumerate(nodes):
      t=(n-a)@u/L if L else 0
      if 0<=t<=1 and np.hypot(*(a+u*t-n))<5:on.append((t,i))
    on.append((-1,nid(a)));on.append((2,nid(b)));on.sort()
    ids=[i for _,i in on]
    for x,y in zip(ids,ids[1:]):
      if x!=y:
        k=(min(x,y),max(x,y));E[k]=max(E.get(k,0),c)
  return nodes,E
nodes,E=split(segs)
# connectivity
par=list(range(len(nodes)))
def fi(x):
  while par[x]!=x:x=par[x]
  return x
for a,b in E:par[fi(a)]=fi(b)
print(len(nodes),len(E),'components',len({fi(i) for i in range(len(nodes))}))
# water from z15
hsv=np.abs(im15.astype(int)-np.array([223,211,170])).max(2)<14
m=hsv.astype(np.uint8)*255;m[:55]=0;m[860:]=0;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
W=[]
for c in cs:
  if cv2.contourArea(c)>3000:
    p=cv2.approxPolyDP(c,3,True)[:,0].astype(float);p[p[:,1]<57,1]=-40;p[p[:,0]<1,0]=-80;W.append([F(q) for q in p]);print('water',len(p),p.tolist())
w=lambda p:[round((p[0]-664)*2),round((p[1]-478)*2)]
json.dump({'n':[w(n) for n in nodes],'e':[[a,b,c] for (a,b),c in E.items()],'w':[[w(q) for q in p] for p in W]},open('data/map.json','w'),separators=(',',':'))
inv=lambda p:(int(265+(p[0]-566)/S),int(264+(p[1]-91)/S))
o=cv2.resize(im15,None,fx=1,fy=1)
for (a,b),c in E.items():cv2.line(o,inv(nodes[a]),inv(nodes[b]),[(255,0,0),(200,0,200),(0,120,0),(0,0,0)][c],1,cv2.LINE_AA)
for n in nodes:cv2.circle(o,inv(n),2,(0,0,255),-1)
o2=im16.copy()
for (a,b),c in E.items():cv2.line(o2,tuple(map(int,nodes[a])),tuple(map(int,nodes[b])),[(255,0,0),(200,0,200),(0,120,0),(0,0,0)][c],1,cv2.LINE_AA)
o2=o2[:, :1305]
o=cv2.resize(o,(615,923));cv2.imwrite('trace_check.png',np.hstack([o,o2]))

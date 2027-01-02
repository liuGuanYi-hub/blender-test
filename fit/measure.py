from pathlib import Path
import json,struct,numpy as np
C=Path(__file__).resolve().parent.parent/'cache'
for p in sorted([*C.glob('fit/*.vrm'),C/'routeA/vita_cdn.vrm']):
 d=p.read_bytes();n=int.from_bytes(d[12:16],'little');j=json.loads(d[20:20+n]);v=j['extensions']['VRM']
 assert v['meta']['licenseName']=='CC0'
 def acc(i):
  a=j['accessors'][i];b=j['bufferViews'][a['bufferView']];return np.frombuffer(d,{5126:'f',5123:'H',5125:'I'}[a['componentType']],count=a['count']*(3 if a['type']=='VEC3' else 1),offset=n+28+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
 def points(pr):
  return acc(pr['attributes']['POSITION'])[acc(pr['indices']).ravel()]
 face,body,hair=j['meshes']
 skin=points(body['primitives'][0])
 top=max(points(pr)[:,1].max() for pr in hair['primitives'])
 floor=min(points(pr)[:,1].min() for pr in body['primitives'])
 chin=points(face['primitives'][7])[:,1].min()
 eye=points(face['primitives'][5])
 def widths(h):
  band=skin[(np.abs(skin[:,1]-h)<.024)&(np.abs(skin[:,0])<.235)]
  return round(100*np.ptp(band[:,0])/(top-floor),1) if len(band) else 0
 h=skin[:,1].max()
 print(p.name,'height',round(top-floor,3),'heads',round((top-floor)/(top-chin),2),'eye',round(eye[:,1].mean(),3),'chin',round(chin,3),'finger',sum(any(t in k['bone'] for t in ['Thumb','Middle','Index','Ring','Little']) for k in v['humanoid']['humanBones']),'face',len(face['primitives'][0]['targets']),'widths',[widths(h*k) for k in [.82,.69,.58,.50]],'clothes', [m['name'].split('_')[3] for m in j['materials'] if 'CLOTH' in m['name']])

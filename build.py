import bpy as b, math as m
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
D=Path(__file__).parent
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='BLENDER_WORKBENCH'
sh=s.display.shading
sh.light='STUDIO'; sh.color_type='MATERIAL';sh.show_cavity=False;sh.cavity_type='WORLD';sh.show_specular_highlight=False
s.world=b.data.worlds.new('Ice');s.world.color=(.34,.41,.53)
s.render.resolution_percentage=100;s.render.resolution_x=600;s.render.resolution_y=900
s.view_settings.view_transform='Standard'
s.render.fps=30;s.frame_end=90
mats={}
for k,v in dict(snow='EEF1FF',hair='DCDFF6',ice='ADCFF6',night='333E64',blue='5976A4',skin='FFE2D8',ink='35334E',iris='48AADD',lip='A6596A',gem='7AE4ED',white='FFFFFF').items():
 a=b.data.materials.new(k);a.diffuse_color=[(c/255)**2.2 for c in bytes.fromhex(v)]+[1];mats[k]=a
def pt(p):return Vector(p)*.00175
def coll(n):
 c=b.data.collections.new(n);s.collection.children.link(c);return c
body=coll('01 Body');head=coll('02 Face');hair=coll('03 Hair');coat=coll('04 Outfit');hands=coll('05 Hands')
parts=[]
bones={}
def bone(n,a,z,p=None):bones[n]=(pt(a),pt(z),p)
bone('root',(0,0,0),(0,0,65))
bone('hips',(0,0,518),(0,0,603),'root')
bone('spine',(0,0,603),(0,0,692),'hips')
bone('chest',(0,0,692),(0,0,814),'spine')
bone('neck',(0,0,814),(0,0,868),'chest')
bone('head',(0,0,868),(0,0,985),'neck')
def mesh(n,v,f,k,j,c):
 a=b.data.meshes.new(n);a.from_pydata([pt(p) for p in v],[],f);a.update()
 o=b.data.objects.new(n,a);c.objects.link(o);a.materials.append(mats[k])
 for x in a.polygons:x.use_smooth=True
 parts.append((o,j));return o
def rings(n,R,k,j,c=coat,closed=True):
 N=len(R[0]);F=[]
 for i in range(len(R)-1):
  for t in range(N if closed else N-1):
   u=i*N+t;w=i*N+(t+1)%N;F.append((u,w,w+N,u+N))
 if closed:F+=[tuple(reversed(range(N))),tuple(range((len(R)-1)*N,len(R)*N))]
 return mesh(n,sum(R,[]),F,k,j,c)
def loft(n,A,k,j,c=coat):
 return rings(n,[[(x+w*cos(t*pi/20),y+d*sin(t*pi/20),z) for t in range(40)] for z,w,d,x,y in A],k,j,c)
def ball(n,p,r,k,j='head',c=head):
 x,y,z=p;u,v,w=r
 return loft(n,[(z+w*sin(t*pi/20),u*cos(t*pi/20),v*cos(t*pi/20),x,y) for t in range(-10,11)],k,j,c)
def line(n,P,W,k,j='head',c=head):
 R=[]
 for i,p in enumerate(P):
  d=(Vector(P[min(i+1,len(P)-1)])-Vector(P[max(i-1,0)])).normalized()
  a=d.orthogonal().normalized() if abs(d.y)>.98 else d.cross(Vector((0,1,0))).normalized()
  h=d.cross(a);r=W[i] if type(W)==list else W
  R.append([Vector(p)+r*(a*cos(t*pi/6)+h*sin(t*pi/6)) for t in range(12)])
 return rings(n,R,k,j,c)
loft('Neck',[(794,23,24,0,0),(870,19,18,0,0)],'skin','neck',body)
loft('Face',[(857,3,5,0,-33),(863,15,19,0,-26),(876,31,35,0,-14),(894,45,48,0,-5),(916,50,53,0,0),(944,51,52,0,1),(969,41,43,0,1),(985,19,22,0,1)],'skin','head',head)
ball('Nose',(0,-52,897),(2,2,4),'skin')
line('Mouth',[(-9,-49,882),(0,-50,882.5),(9,-49,882)],[.3,1,.3],'lip')
for q in (-1,1):
 def face(n,P,w,k):line(n,[(q*x,y,z) for x,y,z in P],w,k)
 ball('Eye',(q*20,-49,910),(15,4.1,7.5),'white')
 ball('Blue',(q*19,-53,910),(6.4,1.2,7),'iris')
 ball('Pupil',(q*19,-54,911),(2.5,.7,5),'ink')
 ball('Spark',(q*19-2,-55,913),(1.5,.5,1.5),'white')
 face('Lash',[(5,-52,911),(12,-54,916),(23,-54,918),(31,-52,917),(39,-49,921)],[.35,1.6,2,2.1,.1],'ink')
 face('Brow',[(9,-55,923),(25,-51,928),(36,-45,928)],[.7,1.5,.2],'ink')
 face('Lid',[(10,-53,906),(20,-53,903),(30,-52,906)],[0.1,.65,.1],'blue')
# Fitted scalp with open face
R=[]
for i in range(17):
 row=[]
 for h in range(64):
  t=h*pi/32;u=.01+i/16*(1.34+.99*(1+sin(t))/2)
  row.append((60*sin(u)*cos(t),5+62*sin(u)*sin(t),923+76*cos(u)))
 R.append(row)
rings('Crown',R[::-1],'hair','head',hair)
def lock(P,W,k='hair'):
 return loft('Lock',[(z,w,max(.25,w*.46),x,y) for (x,y,z),w in reversed(list(zip(P,W)))],k,'head',hair)
for h in range(-6,7):
 u=h/6
 lock([(35*u,30,969),(51*u,48,930),(62*u,68,823),(86*u,87,684),(115*u,95,563),(105*u,100,526),(93*u,92,451+abs(h)*12)],[8,17,22,22,20,13,.2])
for q in (-1,1):
 for h in range(3):
  lock([(q*32,-16,977),(q*51,-23+h*10,935),(q*(51+h*4),-24+h*12,878),(q*(60+h*8),-27+h*25,810),(q*(63+h*14),-50+h*43,746),(q*(53+h*21),-70+h*55,695-h*28)],[5,9,10,10,6,.1])
 lock([(q*14,-28,989),(q*26,-49,969),(q*34,-51,944),(q*45,-42,917),(q*34,-43,889)],[3,14,13,8,.2])
 lock([(q*9,-34,987),(q*14,-55,960),(q*23,-57,940),(q*36,-52,925)],[2,13,9,.1])
lock([(0,-21,996),(1,-48,978),(3,-59,951),(1,-62,929),(-12,-62,905)],[1,14,16,11,.1])
# Clothing
loft('Jacket',[(603,55,42,0,0),(676,48,39,0,0),(710,58,47,0,-4),(747,76,63,0,-14),(775,80,54,0,-9),(804,91,38,0,0),(820,71,31,0,0),(831,25,26,0,0)],'snow','chest')
for q in (-1,1):
 line('Collar',[(q*20,-15,849),(q*25,-27,826),(0,-43,803),(-q*24,-61,776),(-q*36,-71,748),(-q*39,-60,728),(-q*38,-36,693)][:7 if q==1 else 3],[6,8,8,8,8,7,4],'ice','chest',coat)
loft('Belt',[(637,63,50,0,0),(660,54,45,0,0),(689,56,45,0,0),(695,59,46,0,0)],'blue','spine')
for z in [640,688]:loft('Braid',[(z,63,51,0,0),(z+3,63,51,0,0)],'ice','spine')
ball('Clasp',(40,-40,655),(16,5,16),'night','spine',coat)
for i in range(6):
 t=i*pi/3;line('Star',[(40,-47,655),(40+15*cos(t),-47,655+15*sin(t))],1.6,'white','spine',coat)

for q in (-1,1):
 R=[]
 for i in range(15):
  u=i/14;row=[]
  for h in range(33):
   t=h/32;ang=-1.49+3.1*t
   z=637-u*(145+315*sin(t*pi)**2-40*q*(1-t))
   row.append((q*(64+128*u**.67)*cos(ang),(54+75*u**.65)*sin(ang),z))
  R.append(row)
 rings('Split skirt',R if q==1 else R[::-1],'snow','hips',coat,False)
 line('Hem',R[-1],3,'ice','hips',coat)
 line('Trim',[row[0] for row in R],2,'ice','hips',coat)
for q,suf in [(1,'.L'),(-1,'.R')]:
 def xyz(x,y,z):return (q*x,y,z)
 shoulder=xyz(83,0,792);elbow=xyz(128,-5,656);wrist=xyz(163,-20,544);palm=xyz(177,-24,502)
 hip=xyz(49,0,531);knee=xyz(62,-9,325);ankle=xyz(65,0,79)
 for n,a,z,p,w,k in [('clavicle',xyz(16,0,799),shoulder,'chest',22,'snow'),('arm',shoulder,elbow,'clavicle',27,'snow'),('forearm',elbow,wrist,'arm',21,'snow'),('hand',wrist,palm,'forearm',14,'skin'),('thigh',hip,knee,'hips',47,'night'),('shin',knee,ankle,'thigh',31,'night'),('foot',ankle,xyz(65,-80,16),'shin',18,'snow')]:
  j=n+suf;bone(j,a,z,p if p in ['chest','hips'] else p+suf)
  if n=='hand':
   ball('Palm',xyz(170,-22,522),(15,10,26),k,j,hands)
   continue
  if n=='foot':
   loft('Shoe',[(2,23,46,q*65,-50),(16,26,54,q*65,-43),(30,24,53,q*65,-40),(54,20,31,q*65,-13),(83,19,20,q*65,0)],k,j)
   line('Heel',[xyz(65,12,2),xyz(65,9,63)],[6,12],'blue',j,coat)
   continue
  ball(n,a,(w,w,w),k,j,body)
  P=[Vector(a).lerp(Vector(z),f) for f in (0,.29,.68,1)]
  if n=='shin':
   loft(n,[(135,15,15,q*65,0),(220,28,27,q*64,-3),(273,35,33,q*63,-6),(325,31,30,q*62,-9)],k,j,body)
  else:
   line(n,P,[w,w*1.08,w*.96,w*.74],k,j,body)
 line('Cuff',[xyz(154,-16,575),wrist],[21,17],'blue','forearm'+suf,coat)
 loft('Boot',[(63,20,21,q*65,0),(112,19,22,q*65,0),(205,32,34,q*63,-4),(249,36,36,q*63,-6)],'snow','shin'+suf)
 for z in (230,246):loft('Edge',[(z,37,38,q*63,-6),(z+5,37,38,q*63,-6)],'ice','shin'+suf)
 for f,name in enumerate(['thumb','index','middle','ring','little']):
  off=(f-2.5)*7;length=[31,42,47,43,34][f]
  def finger(u):
   if not f:return xyz(159-11*u,-25-16*u,526-29*u)
   return xyz(176+off+u*(10+.23*off),-24-4*u,506-length*u)
  parent='hand'+suf
  for l,(u,v) in enumerate([(0,.42),(.42,.74),(.74,1)]):
   j=name+str(l+1)+suf;bone(j,finger(u),finger(v),parent)
   line(name,[finger(u),finger(v)],[3.8-.4*l,3.6-.4*l],'skin',j,hands)
   ball('Knuckle',finger(v),(3.2,3.2,3.2),'skin',j,hands);parent=j
# Continuous front wrap above the split panels
R=[]
for i in range(15):
 u=i/14; row=[]
 for h in range(37):
  v=h/36; a=-1.26+v*2.4
  row.append(((60+60*u)*sin(a),-(56+70*u**.65)*cos(a)-4,638-u*(183-89*v)))
 R.append(row)
rings('Apron',R[::-1],'snow','hips',coat,False)
line('Border',R[-1],2,'ice','hips',coat)
line('Tassel',[(41,-56,647),(41,-78,623),(41,-100,581)],[1,4,6],'gem','hips',coat)
for q in (-1,1):
 line('Boot piping',[(q*34,-18,245),(q*63,-44,214),(q*92,-18,245)],3,'blue','shin'+('.L' if q==1 else '.R'),coat)

arm=b.data.armatures.new('BaiNingBing');rig=b.data.objects.new('BaiNingBing | FK',arm);s.collection.objects.link(rig)
arm.display_type='STICK';b.context.view_layer.objects.active=rig;rig.select_set(True)
b.ops.object.mode_set(mode='EDIT')
for n,(a,z,p) in bones.items():
 e=arm.edit_bones.new(n);e.head=a;e.tail=z
 if p:e.parent=arm.edit_bones[p]
b.ops.object.mode_set(mode='OBJECT')
for o,j in parts:
 o.parent=rig;g=o.vertex_groups.new(name=j);g.add(range(len(o.data.vertices)),1,'REPLACE')
 mod=o.modifiers.new('FK','ARMATURE');mod.object=rig
for frame,t in [(1,0),(24,1),(45,1),(62,1),(90,0)]:
 for n in bones:
  p=rig.pose.bones[n];p.rotation_mode='XYZ'
  if n=='forearm.L':p.rotation_euler.x=-2.22*t
  elif n=='hand.L':p.rotation_euler.y={1:0,24:-.2,45:.35,62:-.25,90:0}[frame]
  elif n.startswith(('ring','little','middle','index','thumb')) and n.endswith('.L'):
   p.rotation_euler.x=-.68 if frame==45 else 0
  elif n=='head':p.rotation_euler.z=.1*t
  else:continue
  p.keyframe_insert('rotation_euler',frame=frame)
s.frame_set(1)
for f,n in [(1,'A Pose'),(24,'Lift'),(45,'Curl'),(62,'Open'),(90,'Return')]:s.timeline_markers.new(n,frame=f)
b.ops.object.camera_add(location=(0,-6,.875),rotation=(pi/2,0,0));cam=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=1.98;s.camera=cam
for name in ['正面定稿','三视图','表情']:
 a=b.data.images.load(str(D/(name+'.png')));a.pack();a.use_fake_user=True
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False
  a.spaces.active.shading.color_type='MATERIAL'
s.render.filepath='//preview/'
b.ops.wm.save_as_mainfile(filepath=str(D/'Bai_v001.blend'))
print('BUILD',len(parts),len(arm.bones))
for frame in (1,45):
 s.frame_set(frame);s.render.filepath=str(D/f'pose{frame}.png');b.ops.render.render(write_still=True)

"""Original 8-second FK dance; standard VMD file, T-rest VRM profile."""
import bpy as b,sys,hashlib,math
from mathutils import Vector,Quaternion,Matrix
from math import sin,cos,pi,radians
from pathlib import Path
D=Path(__file__).resolve().parent
lib=D.parent/'cache'/'routeA'
assert hashlib.sha256((lib/'vmd.py').read_bytes()).hexdigest()=='acd55402a33c7b72f78fe907b093d976dad44cfa50b4bc74e1d7d6a66925c5b4'
sys.path.insert(0,str(lib))
import vmd
s=b.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
rig.animation_data_clear()
keys=b.data.objects['Face'].data.shape_keys
keys.animation_data_clear()
for k in list(keys.key_blocks)[1:]:k.value=0
vita='vita' in sys.argv
name='Vita' if vita else 'BaiFit'
bones=rig.pose.bones
mapping={'センター':'C_Hips','上半身':'C_Spine','上半身2':'C_Chest','首':'C_Neck','頭':'C_Head'}
for pre,side in [('左','L_'),('右','R_')]:
    for jp,en in [('肩','Shoulder'),('腕','UpperArm'),('ひじ','LowerArm'),('手首','Hand'),('足','UpperLeg'),('ひざ','LowerLeg'),('足首','Foot')]:
        mapping[pre+jp]=side+en
    for digit,jp in zip(('Thumb','Index','Middle','Ring','Little'),('親指','人指','中指','薬指','小指')):
        for i in range(3):
            mapping[pre+jp+'０１２３'[i+(digit!='Thumb')]]=side+digit+str(i+1)
express={'まばたき':'EYE_Close','笑い':'ALL_Joy','あ':'MTH_A','真面目':'BRW_Angry'}
path=D/'SnowStep.vmd'
def rot(ax,a):return Matrix.Rotation(radians(a),3,ax)
def make():
    m=vmd.File();m.header=vmd.Header();m.header.model_name='VRM_T'
    m.boneAnimation=vmd.BoneAnimation();m.shapeKeyAnimation=vmd.ShapeKeyAnimation()
    for frame in range(241):
        t=frame/30
        ph=pi*t
        env=min(1,t*2,(8-t)*2)
        wave=sin(ph)*env;bounce=sin(ph*2)**2*env
        def add(key,mat,loc=(0,0,0)):
            r=vmd.BoneFrameKey();r.frame_number=frame;r.location=loc
            q=mat.to_quaternion();r.rotation=(-q.x,-q.z,-q.y,q.w)
            r.interp=([20]*8+[107]*8)*4
            m.boneAnimation[key].append(r)
        lean=5*wave;bend=12*bounce
        add('センター',rot('Z',0),(.81*sin(radians(lean))*12.5,-(1-cos(radians(lean))*cos(radians(bend)))*10,0))
        add('上半身',rot('Y',-6*wave)@rot('X',3*bounce))
        add('上半身2',rot('Z',9*wave))
        add('首',rot('Y',3*wave))
        add('頭',rot('Z',-17*wave)@rot('Y',-6*wave)@rot('X',3*bounce))
        for pre,q in [('左',1),('右',-1)]:
            # alternating waves, double lift, diagonal reach, finish
            poses=[(72,5),(65,129),(72,15),(40,68),(60,121),(70,124),(45,85),(65,127),(65,7),(28,53),(17,8),(35,92),(61,123),(58,130),(70,116),(40,50),(72,5)]
            idx=min(15,int(t*2));a=(1-cos(pi*(t*2-idx)))/2
            def select(i):
                if q<0 and i in [1,2,3,4]:i={1:2,2:1,3:4,4:3}[i]
                if q<0 and 8<=i<=11:i=19-i
                return poses[i]
            u,e=[x+(y-x)*a for x,y in zip(select(idx),select(idx+1))]
            openarm=min(e/110,1)
            add(pre+'肩',rot('Y',-q*3*bounce))
            add(pre+'腕',rot('Y',q*u))
            add(pre+'ひじ',rot('Y',-q*e)@rot('X',-42*openarm))
            add(pre+'手首',rot('Z',q*(-18+15*sin(4*ph))*openarm)@rot('X',-44*openarm))
            thigh=rot('Y',lean)@rot('X',-bend)
            shin=rot('X',2*bend)
            add(pre+'足',thigh);add(pre+'ひざ',shin);add(pre+'足首',(thigh@shin).inverted())
            for d,jp in enumerate(['親指','人指','中指','薬指','小指']):
                curl=(.5+.5*cos(2*ph))*openarm*(10 if d<3 else 43)
                for l in range(3):
                    add(pre+jp+'０１２３'[l+(d!=0)],rot('Z',q*[-7,-9,0,9,17][d]*openarm*(l==0))@rot('Y',q*curl*[.7,1,.75][l]))
        for k,v in zip(express,[max(0,1-abs(t-1.95)*9),max(0,1-abs(t-6.48)*1.6)*.72,.27*bounce,.35*env]):
            r=vmd.ShapeKeyFrameKey();r.frame_number=frame;r.weight=v;m.shapeKeyAnimation[k].append(r)
    m.save(filepath=str(path))
if 'build' in sys.argv:make()
m=vmd.File();m.load(filepath=str(path))
assert set(m.boneAnimation)==set(mapping) and set(m.shapeKeyAnimation)==set(express)
for n,frames in m.boneAnimation.items():
    p=bones['J_Bip_'+mapping[n]]
    p.rotation_mode='QUATERNION'
    base=(rig.matrix_world@p.bone.matrix_local).to_3x3().normalized()
    for k in frames:
        x,y,z,w=k.rotation
        p.rotation_quaternion=(base.inverted()@Quaternion((w,-x,-z,-y)).to_matrix()@base).to_quaternion()
        p.keyframe_insert('rotation_quaternion',frame=k.frame_number+1)
        if n=='センター':
            x,y,z=k.location;root=bones["Root"]; rootbase=(rig.matrix_world@root.bone.matrix_local).to_3x3().normalized();root.location=rootbase.inverted()@Vector((x,z,y))*.08
            root.keyframe_insert('location',frame=k.frame_number+1)
for n,frames in m.shapeKeyAnimation.items():
    p=next(k for k in keys.key_blocks if k.name.endswith('Fcl_'+express[n]))
    for k in frames:p.value=k.weight;p.keyframe_insert('value',frame=k.frame_number+1)
# Correct rest-length mismatch on both planted ankles, then solve two-link leg FK.
s.frame_set(1)
def joint(side,n):
    return bones['J_Bip_'+side+'_'+n]
def world(p):
    return rig.matrix_world@p.head
feet={q:world(joint(q,'Foot')) for q in ('L','R')}
for i in range(1,242):
    s.frame_set(i)
    delta=sum((feet[q]-world(joint(q,'Foot')) for q in feet),Vector())*.5
    root.location+=rootbase.inverted()@(delta-Vector((0,0,.003)))
    root.keyframe_insert('location',frame=i)
    b.context.view_layer.update()
    for q,target in feet.items():
        a,k,e=[joint(q,n) for n in ('UpperLeg','LowerLeg','Foot')]
        start,mid,end=map(world,(a,k,e))
        d=target-start;length=d.length;d.normalize()
        l1=(mid-start).length;l2=(mid-end).length
        along=(l1*l1-l2*l2+length*length)/(2*length)
        pole=Vector((0,-1,0))
        knee=start+d*along+(pole-d*pole.dot(d)).normalized()*max(0,l1*l1-along*along)**.5
        rest=e.matrix.copy()
        for bone,vec,dest in [(a,mid-start,knee-start),(k,end-mid,target-knee)]:
            current=bone.matrix.copy()
            src=world(k)-world(a) if bone==a else world(e)-world(k)
            rot=rig.matrix_world.to_quaternion()
            turn=rot.inverted()@src.rotation_difference(dest)@rot
            changed=turn.to_matrix().to_4x4()@current
            changed.translation=current.translation
            bone.matrix=changed
            bone.keyframe_insert('rotation_quaternion',frame=i)
            b.context.view_layer.update()
        rest.translation=e.matrix.translation
        e.matrix=rest;e.keyframe_insert('rotation_quaternion',frame=i)
        b.context.view_layer.update()
s.frame_start=1;s.frame_end=240;s.render.fps=30
s.camera.location=(0,-5,.89);s.camera.rotation_euler=(pi/2,0,0);s.camera.data.ortho_scale=2.1
s.render.resolution_x=756;s.render.resolution_y=960;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
for f in [16,76,143,196]:
    s.frame_set(f)
    s.render.filepath=str(D/(name+str(f)+'.png'));b.ops.render.render(write_still=True)
s.frame_set(1)
s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.audio_codec='NONE'
s.render.filepath='//'+name+'.mp4'
s.render.ffmpeg.constant_rate_factor='HIGH'
print('PASS',name,len(mapping),len(express),len(frames),hashlib.sha256(path.read_bytes()).hexdigest())
b.ops.wm.save_as_mainfile(filepath=str(D/(name+'.blend')),compress=True)

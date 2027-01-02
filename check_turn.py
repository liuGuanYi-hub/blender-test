from pathlib import Path
from PIL import Image
import numpy as np
frames=[]
for i in range(1,74):
    im=Image.open(f'cache/turn/frame_{i:04d}.png').convert('RGB')
    assert im.size==(480,720)
    frames.append(np.array(im,dtype=np.int16))
assert np.abs(frames[0]-frames[-1]).mean()<1
assert np.abs(frames[0]-frames[36]).mean()>3
assert np.abs(frames[17]-frames[20]).mean()>0.5
for name,box in [('fringe',(155,100,325,210)),('nose',(145,303,335,373))]:
    x,y,X,Y=box
    means=np.array([a[y:Y,x:X].mean() for a in frames])
    print(name,'max adjacent mean change %.2f/255'%max(abs(np.diff(means))))
    assert max(abs(np.diff(means)))<10
print('PASS 73 renders, endpoint MAE',np.abs(frames[0]-frames[-1]).mean())

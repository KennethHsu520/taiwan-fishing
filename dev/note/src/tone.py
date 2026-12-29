import numpy as np,sys
from PIL import Image
o,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); a=np.fromfile(f'/tmp/note/{o}.f32','f4').reshape(H,W,3)*float(sys.argv[4] if len(sys.argv)>4 else 1)
x=a; y=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); y=np.clip(y,0,1)**(1/2.2); Image.fromarray((y*255+.5).astype('uint8')).save(f'/tmp/note/{o}.png'); print(a.mean((0,1)))

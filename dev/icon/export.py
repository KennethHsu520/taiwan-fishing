from PIL import Image, ImageFilter
import os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../icons/')
a = Image.open('F1_0.png').convert('RGB'); m = Image.open('F2_0.png').convert('RGB')
def ex(im, s, n, sh): im.resize((s, s), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.6, sh, 0)).save(D + n, optimize=True); print(n, os.path.getsize(D + n))
ex(a, 180, 'app2-180.png', 55); ex(a, 192, 'app2-192.png', 55); ex(a, 512, 'app2-512.png', 25); ex(m, 512, 'app2-mask-512.png', 25); ex(a, 64, 'app2-64.png', 60)

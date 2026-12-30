import bpy, sys, numpy as np
from PIL import Image
def load(p):
    im = bpy.data.images.load(p); im.colorspace_settings.name = 'Linear Rec.709' if 'Linear Rec.709' in [i.name for i in bpy.types.Image.bl_rna.properties['file_format'].enum_items] else im.colorspace_settings.name
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(h, w, 4)[::-1]
def tone(x):
    x = np.maximum(x, 0); a, b, c, d, e = 2.51, .03, 2.43, .59, .14; y = np.clip(x * .8 * (a * x * .8 + b) / (x * .8 * (c * x * .8 + d) + e), 0, 1); return np.where(y <= .0031308, 12.92 * y, 1.055 * y ** (1 / 2.4) - .055)
if __name__ == '__main__':
    a = load(sys.argv[1]); bg = np.array([.012, .10, .13]); c = a[..., :3] + bg * (1 - a[..., 3:]); Image.fromarray((tone(c) * 255).astype(np.uint8)).save(sys.argv[2])

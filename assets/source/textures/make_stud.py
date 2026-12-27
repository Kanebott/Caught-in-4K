"""stud_diffuse.png = the voxel skill's square stud overlay x 2 (white = part colour), used as ColorMap of the Stud MaterialVariants."""
import sys, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float) / 255
m = np.clip(2 * a, 0, 1); s = np.where(m > .0031308, 1.055 * m ** (1 / 2.4) - .055, 12.92 * m)
Image.fromarray((s * 255).round().astype('uint8')).save(sys.argv[2]); print(a.shape, a.min(), a.max())

"""Contact sheet: blender -b -P sheet.py -- out.jpg cols cell img1 img2 ..."""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--')+1:]; out, cols, cell = a[0], int(a[1]), int(a[2]); fs = a[3:]
rows = -(-len(fs)//cols); S = np.zeros((rows*cell, cols*cell, 4), 'f'); S[..., 3] = 1
for i, f in enumerate(fs):
    im = bpy.data.images.load(f); im.scale(cell-4, cell-4); p = np.empty(len(im.pixels), 'f'); im.pixels.foreach_get(p); p = p.reshape(cell-4, cell-4, 4)
    r = rows-1-i//cols; c = i % cols; S[r*cell+2:(r+1)*cell-2, c*cell+2:(c+1)*cell-2] = p; bpy.data.images.remove(im)
o = bpy.data.images.new('s', cols*cell, rows*cell); o.pixels.foreach_set(S.ravel()); o.filepath_raw = out; o.file_format = 'JPEG'; o.save()

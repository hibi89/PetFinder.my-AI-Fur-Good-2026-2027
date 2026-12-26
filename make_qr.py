"""Rebuild an offline, static giving link with OpenCV. Never opens the URL."""
import json
from pathlib import Path
import cv2
import numpy as np
target='https://www.petfinder.my/sponsorship.htm'
matrix=cv2.QRCodeEncoder_create().encode(target)
matrix=np.pad(matrix,4,constant_values=255)
assert cv2.QRCodeDetector().detectAndDecode(cv2.resize(matrix,None,fx=10,fy=10,interpolation=cv2.INTER_NEAREST))[0]==target
rows=[''.join('1' if v==0 else '0' for v in line) for line in matrix]
Path('give.js').write_text('window.GivingLink='+json.dumps(dict(target=target,rows=rows),indent=2)+';\n',encoding='utf8')

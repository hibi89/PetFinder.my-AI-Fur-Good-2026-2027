"""Check the deployed browser ranker against training math on a fresh fixture."""
import json
from pathlib import Path
import subprocess
import numpy as np
from train import draw,features
images,*_ = draw(729,10)
expected = features(images)
js = """
global.window={}; require('./model.js');require('./rank.js');
const r=window.SameSpotRank
const albums=JSON.parse(require('fs').readFileSync(0,'utf8'));
const tests=albums.map(album=>{
  const [first,...rest]=album.map(img=>r.describe(img.flat()))
  return rest.map(candidate=>r.compare(first,candidate))
})
console.log(JSON.stringify(tests))
"""
actual=json.loads(subprocess.run(['node','-e',js],input=json.dumps(images.tolist()),capture_output=True,text=True,check=True).stdout)
X=np.array([[item['features'] for item in album] for album in actual])
scores=np.array([[item['score'] for item in album] for album in actual])
params=json.loads(Path('model.js').read_text(encoding='utf-8-sig').split('=',1)[1].strip().rstrip(';'))
Y=expected@np.array(params['weights'])
assert abs(X-expected).max()<1e-9
assert abs(scores-Y).max()<1e-9
assert np.array_equal(scores.argsort(axis=1),Y.argsort(axis=1))
print('60 pairs, 25 features, 10 rankings match. Max feature error',abs(X-expected).max())

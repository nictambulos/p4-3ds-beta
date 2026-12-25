import json
from pathlib import Path
data=json.loads((Path(__file__).resolve().parent.parent/'personas.json').read_text())
NOM=['']*256
INF=[[0]*12 for _ in range(256)]
for k,(name,info) in data.items(): NOM[int(k)]=name; INF[int(k)]=info

import sys,os,configparser,math
from ast import literal_eval
os.chdir('legacy'); sys.path.insert(0,'.')
import numpy as np
import scipy
if not hasattr(scipy,'pi'): scipy.pi=math.pi
from acoustics import tube
c=configparser.ConfigParser(); c.read('analyzer/turkish-kaval-la#.analyze.conf')
holes=sorted([literal_eval(v) for k,v in c.items('holes')],key=lambda t:t[0],reverse=True)
cfg={k:c.getfloat('tube',k) for k in('lt','dt','gt','dle')}; cfg['holes']=holes
a=tube.Tube(cfg).analyze(registers=3)
import csv
rows=list(csv.reader(open('measurements/scales/turkish-kaval-la#.csv')))[1:]
for r in (1,2,3):
    pred=a['register%d'%r]['frequency']
    meas=[float(x[r]) for x in rows]
    n=min(len(pred),len(meas))
    cents=[1200*math.log2(pred[i]/meas[i]) for i in range(n)]
    print('H%d'%r,'n=%d'%n,' '.join('%+.0f'%x for x in cents),'| rms %.1f max %.1f'%(np.sqrt(np.mean(np.square(cents))),max(map(abs,cents))))
# inharmonicity of the measured bare tube
for row in list(csv.reader(open('measurements/harmonics/triple-layer-ppr-d14.3mm.csv')))[1:]:
    h=[float(x) if x else None for x in row[2:12]]
    if h[1]: print(row[1],' '.join('%+.0f'%(1200*math.log2(h[k]/((k+1)/2*h[1]))) if h[k] else '.' for k in range(10)))

import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(HERE,'..'))
import gerber2font as g,math
from shapely.ops import unary_union
from shapely import affinity
PL,AP=g.parse_gerber(open(os.path.join(HERE,'ae-logo.gbr')).read())
B=lambda ps:(min(x for p in ps for x,_ in p),min(y for p in ps for _,y in p),max(x for p in ps for x,_ in p),max(y for p in ps for _,y in p))
if __name__=='__main__':
    b=B(PL);print('strokes',len(PL),'ap',AP,'bounds/ap',[round(v/AP,2) for v in b])
    for p in PL:print([round(v/AP,2) for v in B([p])],len(p))

"""Skeletons -> one Gerber per character -> font, through gerber2font (its parser, stroke and glyph code)."""
import sys,math,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import gerber2font as g
from skeletons import G
R=1.5;U=1000   # one stroke = 0.01 in = 1000 at FSLAX25Y25
CELL=550
# Heights = mean of 20 common fonts (10 mono, 10 sans, measured 29 Dec 2026): x 516, H 689, d 731, p -204 of 1000.
XH,CAP,ASC=4.36,6.09,6.5   # centreline, in strokes, for the Regular aperture 0.8
def ymap(y,low):
    if y<=0:return y
    if low:return y*XH/5 if y<=5 else XH+(y-5)*(ASC-XH)/2 if y<=7 else ASC+y-7
    return y*CAP/7 if y<=7 else CAP+y-7
def path(s,K=1,low=False):
    s=s.strip();closed=s.startswith('o ');s=s[2:] if closed else s
    P=[]
    for t in s.split():
        t,_,r=t.partition(':');x,y=map(float,t.split(','));P.append((x*K,ymap(y,low),float(r) if r else R))
    n=len(P);cor=[None]*n
    want=[0]*n
    for i in range(n):
        if not closed and i in(0,n-1):continue
        a,b,c=P[i-1],P[i],P[(i+1)%n];v1=(a[0]-b[0],a[1]-b[1]);v2=(c[0]-b[0],c[1]-b[1]);l1=math.hypot(*v1);l2=math.hypot(*v2)
        ang=math.acos(max(-1,min(1,(v1[0]*v2[0]+v1[1]*v2[1])/l1/l2)))
        want[i]=b[2]/math.tan(ang/2) if b[2] and ang<3.13 else 0;cor[i]=(v1,v2,l1,l2,ang)
    segs=[]
    for i in range(n):
        if cor[i] is None or not want[i]:segs.append((P[i][:2],None));continue
        v1,v2,l1,l2,ang=cor[i]
        def lim(l,o):return l/2 if want[o] else l
        t=min(want[i],lim(l1,(i-1)%n),lim(l2,(i+1)%n));r=t*math.tan(ang/2);b=P[i]
        p=(b[0]+v1[0]/l1*t,b[1]+v1[1]/l1*t);q=(b[0]+v2[0]/l2*t,b[1]+v2[1]/l2*t)
        m=(v1[0]/l1+v2[0]/l2,v1[1]/l1+v2[1]/l2);k=math.hypot(*m);d=r/math.sin(ang/2)
        c=(b[0]+m[0]/k*d,b[1]+m[1]/k*d);segs.append((p,(q,c,(v1[0]*v2[1]-v1[1]*v2[0])<0)))
    f=lambda v:str(round(v*U))
    out=[];cur=None
    def move(p):out.append(f"G01X{f(p[0])}Y{f(p[1])}D02*")
    def line(p):
        if cur is None or math.dist(cur,p)>1e-6:out.append(f"G01X{f(p[0])}Y{f(p[1])}D01*")
    start=segs[0][1][0] if closed and segs[0][1] else segs[0][0]
    move(start);cur=start
    for p,a in (segs[1:]+segs[:1] if closed else segs[1:]):
        line(p);cur=p
        if a:
            q,c,ccw=a;out.append(f"G0{3 if ccw else 2}X{f(q[0])}Y{f(q[1])}I{round((c[0]-p[0])*U)}J{round((c[1]-p[1])*U)}D01*");cur=q
    return out
def width(ch):
    X=[float(t.split(',')[0]) for s in G[ch].split(';') for t in s.replace('o ','').split()];w=max(X)-min(X)
    return 4/w if w>4 else 1   # nothing is wider than 4 strokes
def gerber(ch,ap):
    return "\n".join([f"G04 ae mono U+{ord(ch):04X}*","%FSLAX25Y25*MOIN*%",f"%ADD10C,{ap}*%","G75*","%LPD*%","G54D10*"]+[l for s in G[ch].split(';') for l in path(s,width(ch),ch.islower())]+["M02*",""])
def build(style,ap,weight,outdir):
    os.makedirs(f"{outdir}/gerber-{style}",exist_ok=True);glyphs={};S=10000
    for ch in sorted(G):
        t=gerber(ch,ap);open(f"{outdir}/gerber-{style}/U{ord(ch):04X}.gbr","w").write(t)
        pl,a=g.parse_gerber(t);geom=g.stroke_to_polygons(pl,a).simplify(.00003)
        x0,_,x1,_=geom.bounds;dx=CELL/2-(x0+x1)/2*S
        assert (x1-x0)*S<=CELL,(ch,(x1-x0)*S)
        gl=g.polygons_to_glyph(geom,S,dx,a/2*S);gl.recalcBounds(None);glyphs[f"uni{ord(ch):04X}"]=(ord(ch),gl)
    import truelogo as L   # the logo itself, from its own Gerber: U+E000 letters, U+E001 letters in the frame
    inner=[p for p in L.PL if all(10.445<x<10.555 and 6.06<y<6.14 for x,y in p)]
    for cp,ps,h,y0 in((0xE000,inner,689,0),(0xE001,L.PL,840,-76)):
        q=g.stroke_to_polygons(ps,L.AP).simplify(.00003);x0,yb,x1,yt=q.bounds;s=h/(yt-yb)
        gl=g.polygons_to_glyph(q,s,CELL-(x0+x1)/2*s,y0-yb*s);gl.recalcBounds(None);glyphs[f"uni{cp:04X}"]=(cp,gl)
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    for cp in(0x20,0xA0):
        e=TTGlyphPen(None).glyph();e.xMax=e.xMin=0;glyphs[f"uni{cp:04X}"]=(cp,e)
    fam="ae mono";p=f"{outdir}/ae-mono-{style}.ttf"
    g.build_font(glyphs,p,fam,ascent=970,descent=-230,copyright_notice="Copyright 2026 A2E Tech Limited. Drawn from Gerber artwork.",license_notice="All rights reserved. The ae logo (U+E000, U+E001) is the mark of A2E Tech Limited; its use needs written permission.")
    from fontTools.ttLib import TTFont
    f=TTFont(p)
    for n in f['hmtx'].metrics:
        gl=f['glyf'][n];f['hmtx'][n]=(2*CELL if n in('uniE000','uniE001') else CELL,getattr(gl,'xMin',0) or 0)
    f['post'].isFixedPitch=1;f['OS/2'].usWeightClass=weight;f['OS/2'].sxHeight=round(XH*100+ap*S);f['OS/2'].sCapHeight=round(CAP*100+ap*S)
    f['OS/2'].panose.bProportion=9
    bold=style=='Bold'
    if bold:
        f['OS/2'].fsSelection=0x20;f['head'].macStyle=1
        for r in f['name'].names:
            if r.nameID in(2,3,4,6):r.string=str(r).replace('Regular','Bold')
    f.save(p);f.flavor='woff2';f.save(p[:-3]+'woff2');print(style,len(glyphs),os.path.getsize(p),os.path.getsize(p[:-3]+'woff2'))
if __name__=="__main__":
    o=sys.argv[1] if len(sys.argv)>1 else 'out'
    build('Regular',.008,400,o);build('Bold',.01,700,o)

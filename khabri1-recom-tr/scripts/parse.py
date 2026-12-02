from lxml import etree
import json
NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
T=etree.parse('x/ppt/slides/slide1.xml'); root=T.find('.//p:cSld/p:spTree',NS)
def xf(el):
    x=el.find('./*/a:xfrm',NS) if el.tag.endswith('}grpSp') else None
    return x
out=[]
def walk(node,M,depth,path):
    for ch in node:
        tag=etree.QName(ch).localname
        if tag not in('sp','pic','grpSp','cxnSp'): continue
        nv=ch.find('.//p:cNvPr',NS); name=nv.get('name')
        if tag=='grpSp':
            g=ch.find('./p:grpSpPr/a:xfrm',NS)
            o=g.find('a:off',NS);e=g.find('a:ext',NS);co=g.find('a:chOff',NS);ce=g.find('a:chExt',NS)
            ox,oy,ex,ey=[int(v) for v in (o.get('x'),o.get('y'),e.get('cx'),e.get('cy'))]
            cx,cy,cex,cey=[int(v) for v in (co.get('x'),co.get('y'),ce.get('cx'),ce.get('cy'))]
            sx=ex/cex if cex else 1; sy=ey/cey if cey else 1
            # child -> parent: X = ox + (x-cx)*sx
            M2=lambda x,y,M=M,ox=ox,oy=oy,cx=cx,cy=cy,sx=sx,sy=sy: M(ox+(x-cx)*sx, oy+(y-cy)*sy)
            walk(ch,M2,depth+1,path+[name]); continue
        sp=ch.find('./p:spPr',NS)
        x=sp.find('a:xfrm',NS) if sp is not None else None
        if x is None: continue
        o=x.find('a:off',NS);e=x.find('a:ext',NS); ox,oy,ex,ey=[int(v) for v in (o.get('x'),o.get('y'),e.get('cx'),e.get('cy'))]
        rec=dict(tag=tag,name=name,path=path,box=[*M(ox,oy),*M(ox+ex,oy+ey)])
        txt=''.join(ch.itertext()).strip()
        rec['text']=' '.join(t.text for t in ch.findall('.//a:t',NS) if t.text)[:60]
        ln=sp.find('a:ln',NS)
        if ln is not None:
            c=ln.find('.//a:srgbClr',NS); rec['ln']=c.get('val') if c is not None else None; rec['w']=ln.get('w')
        cg=sp.find('a:custGeom',NS)
        if cg is not None:
            paths=[]
            for pth in cg.findall('.//a:path',NS):
                pw,ph=int(pth.get('w',ex) or ex),int(pth.get('h',ey) or ey); pts=[]
                for pt in pth.iter('{%s}pt'%NS['a']):
                    px,py=int(pt.get('x')),int(pt.get('y'))
                    X=ox+px*ex/pw if pw else ox; Y=oy+py*ey/ph if ph else oy
                    pts.append(M(X,Y))
                paths.append(pts)
            rec['paths']=paths
        b=ch.find('.//a:blip',NS)
        if b is not None: rec['embed']=b.get('{%s}embed'%NS['r'])
        out.append(rec)
walk(root,lambda x,y:(x,y),0,[])
json.dump(out,open('shapes.json','w'))
for r in out: print(r['tag'],r['name'],'/'.join(r['path'])[-40:],[round(v/12700) for v in r['box']],r.get('ln'),r.get('embed'),len(r.get('paths',[[]])[0]) if r.get('paths') else '',r['text'][:30])

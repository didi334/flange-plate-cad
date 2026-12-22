import math, os
from PIL import Image, ImageDraw, ImageFont
OUT=os.path.expanduser('~/workspace/cad-demo')
# primitives: (kind, layer, data)
P=[]
def line(x1,y1,x2,y2,layer='OUTLINE'): P.append(('LINE',layer,(x1,y1,x2,y2)))
def circle(x,y,r,layer='OUTLINE'): P.append(('CIRCLE',layer,(x,y,r)))
def arc(x,y,r,a1,a2,layer='OUTLINE'): P.append(('ARC',layer,(x,y,r,a1,a2)))
def text(x,y,s,h=4,layer='TEXT',rot=0,align='c'): P.append(('TEXT',layer,(x,y,s,h,rot,align)))
def arrow(x,y,ang): # tip at x,y pointing ang deg
    for da in (160,-160):
        a=math.radians(ang+da); line(x,y,x+4*math.cos(a),y+4*math.sin(a),'DIM')
def dim_h(x1,x2,y,label,ext_from=None):
    if ext_from is not None:
        for x in (x1,x2): line(x,ext_from,x,y+(2 if y>ext_from else -2),'DIM')
    line(x1,y,x2,y,'DIM'); arrow(x1,y,180); arrow(x2,y,0); text((x1+x2)/2,y+3,label,4,'DIM')
def dim_v(y1,y2,x,label,ext_from=None):
    if ext_from is not None:
        for y in (y1,y2): line(ext_from,y,x+(-2 if x<ext_from else 2),y,'DIM')
    line(x,y1,x,y2,'DIM'); arrow(x,y1,-90); arrow(x,y2,90); text(x-3,(y1+y2)/2,label,4,'DIM',90)
def leader(x1,y1,x2,y2,label):
    line(x1,y1,x2,y2,'DIM'); arrow(x1,y1,math.degrees(math.atan2(y1-y2,x1-x2)))
    line(x2,y2,x2+8,y2,'DIM'); text(x2+10,y2,label,4,'DIM',0,'l')

# --- top view: plate 120x80 R8, centre bore D40, 4x D9 on 90x50 pitch ---
line(8,0,112,0); line(120,8,120,72); line(112,80,8,80); line(0,72,0,8)
arc(112,8,8,-90,0); arc(112,72,8,0,90); arc(8,72,8,90,180); arc(8,8,8,180,270)
circle(60,40,20)
holes=[(15,15),(105,15),(15,65),(105,65)]
for x,y in holes: circle(x,y,4.5)
# centre lines
line(-6,40,126,40,'CENTER'); line(60,-6,60,86,'CENTER')
for x,y in holes:
    line(x-8,y,x+8,y,'CENTER'); line(x,y-8,x,y+8,'CENTER')
# dimensions
dim_h(0,120,94,'120',80)
dim_v(0,80,-14,'80',0)
dim_h(15,105,-12,'90',15)
dim_v(15,65,134,'50',105)
leader(74.1,54.1,96,86,'%%c40')
leader(108.2,68.2,126,84,'4x%%c9')
leader(117.7,77.7,132,92,'R8')
text(60,88,'TOP VIEW',3.5)
# --- front view: thickness 10 ---
line(0,-28,120,-28); line(120,-28,120,-38); line(120,-38,0,-38); line(0,-38,0,-28)
for x in (40,80,10.5,19.5,100.5,109.5): line(x,-28,x,-38,'HIDDEN')
line(60,-24,60,-42,'CENTER')
dim_v(-38,-28,134,'10',120)
text(60,-46,'FRONT VIEW',3.5)
# title block + notes
line(66,-54,160,-54,'TEXT'); line(160,-54,160,-78,'TEXT'); line(160,-78,66,-78,'TEXT'); line(66,-78,66,-54,'TEXT')
line(66,-62,160,-62,'TEXT'); line(66,-70,160,-70,'TEXT'); line(112,-62,112,-78,'TEXT')
text(68,-58,'PART: FLANGE PLATE',3.8,'TEXT',0,'l')
text(68,-66,'MATERIAL: Q235',3.5,'TEXT',0,'l'); text(114,-66,'THICKNESS: 10',3.5,'TEXT',0,'l')
text(68,-74,'UNIT: mm',3.5,'TEXT',0,'l'); text(114,-74,'SCALE: 1:1',3.5,'TEXT',0,'l')
text(-30,-58,'NOTES:',3.5,'TEXT',0,'l')
text(-30,-64,'1. BREAK ALL SHARP EDGES C0.5.',3.2,'TEXT',0,'l')
text(-30,-70,'2. UNMARKED TOLERANCE +/-0.2.',3.2,'TEXT',0,'l')

# ---------- DXF R12 ----------
def pairs(*items):
    out=[]
    for c,v in items: out += [str(c), str(v)]
    return out
dxf=[]
dxf+=pairs((0,'SECTION'),(2,'HEADER'),(9,'$ACADVER'),(1,'AC1009'),(9,'$EXTMIN'),(10,-38),(20,-82),(30,0),(9,'$EXTMAX'),(10,165),(20,102),(30,0),(0,'ENDSEC'))
dxf+=pairs((0,'SECTION'),(2,'TABLES'))
dxf+=pairs((0,'TABLE'),(2,'LTYPE'),(70,3))
for name,desc,pat in [('CONTINUOUS','Solid line',[]),('CENTER','Center ____ _ ____',[12,-3,2,-3]),('HIDDEN','Hidden __ __ __',[4,-2])]:
    dxf+=pairs((0,'LTYPE'),(2,name),(70,0),(3,desc),(72,65),(73,len(pat)),(40,sum(abs(v) for v in pat)))
    for v in pat: dxf+=pairs((49,v),(74,0))
dxf+=pairs((0,'ENDTAB'))
layers=[('OUTLINE',7,'CONTINUOUS'),('CENTER',1,'CENTER'),('HIDDEN',2,'HIDDEN'),('DIM',3,'CONTINUOUS'),('TEXT',7,'CONTINUOUS')]
dxf+=pairs((0,'TABLE'),(2,'LAYER'),(70,len(layers)))
for n,c,lt in layers: dxf+=pairs((0,'LAYER'),(2,n),(70,0),(62,c),(6,lt))
dxf+=pairs((0,'ENDTAB'),(0,'ENDSEC'))
dxf+=pairs((0,'SECTION'),(2,'ENTITIES'))
lt={'CENTER':'CENTER','HIDDEN':'HIDDEN'}
for kind,layer,d in P:
    base=[(0,kind),(8,layer)]+([(6,lt[layer])] if layer in lt else [])
    if kind=='LINE':
        x1,y1,x2,y2=d; dxf+=pairs(*base,(10,x1),(20,y1),(30,0),(11,x2),(21,y2),(31,0))
    elif kind=='CIRCLE':
        x,y,r=d; dxf+=pairs(*base,(10,x),(20,y),(30,0),(40,r))
    elif kind=='ARC':
        x,y,r,a1,a2=d; dxf+=pairs(*base,(10,x),(20,y),(30,0),(40,r),(50,a1),(51,a2))
    elif kind=='TEXT':
        x,y,s,h,rot,align=d
        ha=1 if align=='c' else 0
        dxf+=pairs(*base,(10,x),(20,y),(30,0),(40,h),(1,s),(50,rot),(72,ha),(73,2),(11,x),(21,y),(31,0))
dxf+=pairs((0,'ENDSEC'),(0,'EOF'))
open(f'{OUT}/flange-plate.dxf','w').write('\n'.join(dxf)+'\n')

# ---------- PNG preview ----------
S=6.5; X0,Y1=-40,104; W=int((168-X0)*S); H=int((Y1+84)*S)
img=Image.new('RGB',(W,H),'white'); dr=ImageDraw.Draw(img)
def pt(x,y): return ((x-X0)*S,(Y1-y)*S)
def font(sz,bold=False):
    p='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc' if bold else '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',sz)
cols={'OUTLINE':(20,20,20),'CENTER':(200,40,40),'HIDDEN':(150,110,0),'DIM':(20,120,60),'TEXT':(20,20,20)}
def seg(x1,y1,x2,y2,col,w=2,dash=None):
    if not dash: dr.line([pt(x1,y1),pt(x2,y2)],fill=col,width=w); return
    L=math.hypot(x2-x1,y2-y1); ux,uy=(x2-x1)/L,(y2-y1)/L; t=0; i=0
    while t<L:
        d=dash[i%len(dash)]; t2=min(L,t+d)
        if i%2==0: dr.line([pt(x1+ux*t,y1+uy*t),pt(x1+ux*t2,y1+uy*t2)],fill=col,width=w)
        t=t2; i+=1
dr.text(pt(-32,100),'安装法兰板（示例）',fill=(20,20,20),font=font(34,True),anchor='lm')
for kind,layer,d in P:
    col=cols[layer]; w=3 if layer=='OUTLINE' else 2
    if kind=='LINE':
        dash=[3,1,0.7,1] if layer=='CENTER' else ([1.6,1.1] if layer=='HIDDEN' else None)
        seg(*d,col,w,dash)
    elif kind=='CIRCLE':
        x,y,r=d; dr.ellipse([pt(x-r,y+r),pt(x+r,y-r)],outline=col,width=w)
    elif kind=='ARC':
        x,y,r,a1,a2=d; dr.arc([pt(x-r,y+r),pt(x+r,y-r)],start=-a2,end=-a1,fill=col,width=w)
    elif kind=='TEXT':
        x,y,s,h,rot,align=d; s=s.replace('%%c','Ø')
        f=font(int(h*S*0.95))
        if rot:
            tmp=Image.new('RGBA',(300,60),(0,0,0,0)); ImageDraw.Draw(tmp).text((150,30),s,fill=col,font=f,anchor='mm')
            tmp=tmp.rotate(rot,expand=True); cx,cy=pt(x,y); img.paste(tmp,(int(cx-tmp.width/2),int(cy-tmp.height/2)),tmp)
        else:
            dr.text(pt(x,y),s,fill=col,font=f,anchor='mm' if align=='c' else 'lm')
img.save(f'{OUT}/flange-plate.png')
print('entities',len(P),'png',img.size)

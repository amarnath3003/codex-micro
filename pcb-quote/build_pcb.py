"""Reproducible quotation-only passive PCB. Run: python build_pcb.py"""
from pathlib import Path
import json, math, zipfile
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Point, LineString, box

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'gerbers'
OUT.mkdir(exist_ok=True)
NAME = 'codex-micro-quote-v1'
W, H = 80.0, 60.0
PITCH, PAD, DRILL, TRACK = 2.54, 1.8, 1.0, 0.6
# Each peripheral pin connects ONLY to the matching host-harness pin.
# No power bus, MCU footprint, regulator or logic driver is included.
GROUPS = [
    ('KEYS', 10, 34, ['GND'] + [f'K{i}' for i in range(1,9)]),
    ('DISPLAY', 28, 34, ['3V3','GND','SCK','MOSI','CS','DC','RST','BL']),
    ('JOYSTICK', 46, 34, ['3V3','GND','X','Y','SW']),
    ('ENCODER', 64, 34, ['GND','A','B','SW']),
    ('SLIDER', 10, 10, ['3V3','GND','SIG']),
    ('HAPTIC', 28, 10, ['3V3','GND','SDA','SCL']),
    ('RGB', 46, 10, ['5V','GND','DATA']),
    ('KEY-LED', 64, 10, ['5V','GND','DATA']),
]
HOLES = [(4,4),(76,4),(4,56),(76,56)]
pads, tracks, netlist, pixels = [], [], [], []
for gi, (name,x,y,signals) in enumerate(GROUPS):
    for i, sig in enumerate(signals):
        yy = y + i*PITCH
        net = f'{name}_{sig}'
        nid = len(netlist)+1
        netlist.append(dict(id=nid, net=net, signal=sig, peripheral=f'J{2*gi+1}.{i+1}', host=f'J{2*gi+2}.{i+1}'))
        for xx in (x,x+10):
            pads.append(dict(x=xx,y=yy,square=i==0,net=nid))
        tracks.append(dict(x1=x,y1=yy,x2=x+10,y2=yy,width=TRACK,net=nid))

# Rasterize small uppercase labels into Gerber rectangles. Each pixel is
# 0.18 mm, above ordinary silkscreen minimum feature sizes.
font = ImageFont.load_default()
def label(text,x,y):
    im = Image.new('1',(max(1,len(text)*8),15))
    ImageDraw.Draw(im).text((0,0),text,font=font,fill=1)
    box = im.getbbox()
    if not box: return
    im=im.crop(box)
    p=.18
    for j in range(im.height):
        for i in range(im.width):
            if im.getpixel((i,j)):
                pixels.append((x+i*p,y+(im.height-1-j)*p,p))
label('CODEX MICRO - QUOTE V1', 30, 57.5)
label('PASSIVE HARNESS - VERIFY PINOUTS', 21, 24)
label('P = PERIPHERAL  H = HOST', 24, 27)
label('80 X 60 MM / 2 LAYERS', 25, 2)
for gi,(name,x,y,signals) in enumerate(GROUPS):
    label(name,x-2,y-4)
    label(f'J{2*gi+1} P',x-2,y+len(signals)*PITCH+0.3)
    label(f'J{2*gi+2} H',x+8,y+len(signals)*PITCH+0.3)
    # Only pin 1 marked: square pad. Pin sequence increases upward.
    label('1',x-2,y-.5)

def xy(x,y): return f'X{round(x*1e6):d}Y{round(y*1e6):d}'
def gerber(ext,function,body,aps,polarity='Positive'):
    s=[f'G04 {NAME} quotation prototype*','%FSLAX46Y46*%','%MOMM*%',
       f'%TF.FileFunction,{function}*%',f'%TF.FilePolarity,{polarity}*%','%TF.Part,Single*%']
    s += [f'%ADD{n}{shape},{size}*%' for n,shape,size in aps]
    s += ['%LPD*%','G01*']+body+['M02*']
    (OUT/f'{NAME}.{ext}').write_text('\n'.join(s)+'\n',encoding='ascii')

padbody=[]
for p in pads:
    padbody += [f'D{11 if p["square"] else 10}*',xy(p['x'],p['y'])+'D03*']
tracebody=['D12*']
for t in tracks:
    tracebody += [xy(t['x1'],t['y1'])+'D02*',xy(t['x2'],t['y2'])+'D01*']
aps=[(10,'C','1.800000'),(11,'R','1.800000X1.800000'),(12,'C','0.600000')]
gerber('GTL','Copper,L1,Top',padbody+tracebody,aps)
gerber('GBL','Copper,L2,Bot',padbody,aps)
maskbody=[]
for p in pads: maskbody += ['D10*',xy(p['x'],p['y'])+'D03*']
for x,y in HOLES: maskbody += ['D11*',xy(x,y)+'D03*']
for ext,side in [('GTS','Top'),('GBS','Bot')]:
    gerber(ext,f'Soldermask,{side}',maskbody,[(10,'C','2.000000'),(11,'C','3.400000')], 'Negative')
gerber('GTO','Legend,Top',['D10*']+[xy(x+.09,y+.09)+'D03*' for x,y,p in pixels],[(10,'R','0.180000X0.180000')])
gerber('GBO','Legend,Bot',[],[(10,'C','0.180000')])
edge=['D10*',xy(0,0)+'D02*',xy(W,0)+'D01*',xy(W,H)+'D01*',xy(0,H)+'D01*',xy(0,0)+'D01*']
gerber('GKO','Profile,NP',edge,[(10,'C','0.050000')])
def drillfile(suffix,diameter,locations,plated):
    lines=['M48',f'; #@! TF.FileFunction,{plated},1,2,{"PTH" if plated=="Plated" else "NPTH"}',
           '; FILE_FORMAT=3:3','METRIC',f'T01C{diameter:.3f}','G90','%','G05','T01']
    lines += [f'X{x:.3f}Y{y:.3f}' for x,y in locations]
    lines += ['M30']
    (OUT/f'{NAME}-{suffix}.drl').write_text('\n'.join(lines)+'\n',encoding='ascii')
drillfile('PTH',DRILL,[(p['x'],p['y']) for p in pads],'Plated')
drillfile('NPTH',3.2,HOLES,'NonPlated')

# Editable KiCad PCB, using the same geometry/net definitions as the Gerbers.
k=['(kicad_pcb (version 20221018) (generator pcbnew)',
   '  (general (thickness 1.6))','  (paper "A4")',
   '  (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (36 "B.SilkS" user "b.silkscreen") (37 "F.SilkS" user "f.silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user))',
   '  (setup (pad_to_mask_clearance 0.1))','  (net 0 "")']
k += [f'  (net {n["id"]} "{n["net"]}")' for n in netlist]
for gi,(name,x,y,signals) in enumerate(GROUPS):
    for side,xx in enumerate((x,x+10)):
        ref=f'J{2*gi+side+1}'
        k += [f'  (footprint "Quote:Header_{len(signals)}" (layer "F.Cu") (at {xx} {H-y}) (attr through_hole)',
              f'    (fp_text reference "{ref}" (at 0 2.8) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
              f'    (fp_text value "{name}_{"PERIPHERAL" if side==0 else "HOST"}" (at 0 4.5) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))']
        for i,sig in enumerate(signals):
            n=next(n for n in netlist if n['net']==f'{name}_{sig}')
            k += [f'    (pad "{i+1}" thru_hole {"rect" if i==0 else "circle"} (at 0 {-i*PITCH:.4f}) (size 1.8 1.8) (drill 1) (layers "*.Cu" "*.Mask") (net {n["id"]} "{n["net"]}"))']
        k += ['  )']
for i,(x,y) in enumerate(HOLES):
    k += [f'  (footprint "Quote:M3_Clearance" (layer "F.Cu") (at {x} {H-y}) (attr board_only exclude_from_pos_files exclude_from_bom)',
          '    (pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) (layers "*.Cu" "*.Mask"))', '  )']
for t in tracks:
    k += [f'  (segment (start {t["x1"]} {H-t["y1"]:.4f}) (end {t["x2"]} {H-t["y2"]:.4f}) (width 0.6) (layer "F.Cu") (net {t["net"]}))']
for a,b in [((0,0),(W,0)),((W,0),(W,H)),((W,H),(0,H)),((0,H),(0,0))]:
    k += [f'  (gr_line (start {a[0]} {H-a[1]}) (end {b[0]} {H-b[1]}) (stroke (width 0.05) (type default)) (layer "Edge.Cuts"))']
from shapely.ops import unary_union
mask_openings=unary_union([Point(q['x'],q['y']).buffer(1.0) for q in pads])
for x,y,p in pixels:
    k += [f'  (gr_rect (start {x:.4f} {H-y-p:.4f}) (end {x+p:.4f} {H-y:.4f}) (stroke (width 0) (type default)) (fill solid) (layer "F.SilkS"))']
k += [')']
(ROOT/f'{NAME}.kicad_pcb').write_text('\n'.join(k)+'\n')
(ROOT/'layout-and-netlist.json').write_text(json.dumps(dict(board_mm=[W,H],groups=GROUPS,nets=netlist,pads=pads,tracks=tracks,mounting_holes=HOLES),indent=2))

# Geometric checks of the actual parameterized geometry; no circuit certification.
from shapely.geometry import Point, LineString, box
features=[]
for p in pads:
    geom=box(p['x']-.9,p['y']-.9,p['x']+.9,p['y']+.9) if p['square'] else Point(p['x'],p['y']).buffer(.9)
    features.append((p['net'],geom))
for t in tracks: features.append((t['net'],LineString([(t['x1'],t['y1']),(t['x2'],t['y2'])]).buffer(t['width']/2)))
min_clear=min(g.distance(h) for i,(n,g) in enumerate(features) for m,h in features[i+1:] if n!=m)
min_edge=min(g.distance(box(0,0,W,H).boundary) for n,g in features)
min_mount=min(g.distance(Point(x,y).buffer(1.6)) for n,g in features for x,y in HOLES)
assert min_clear>=.25 and min_edge>=.5 and min_mount>=.5
assert (PAD-DRILL)/2>=.25
assert len(pads)==2*len(netlist)==78 and len(tracks)==39
for x,y,p in pixels:
    assert x>=0 and y>=0 and x+p<=W and y+p<=H
    assert box(x,y,x+p,y+p).distance(mask_openings)>.02, 'Silkscreen over soldermask opening'

# Preview derived from generated Gerber, independently parsed by gerbonara.
from gerbonara import GerberFile, ExcellonFile
from gerbonara.utils import MM
parsed={f.suffix+('-NPTH' if 'NPTH' in f.name else '-PTH' if 'PTH' in f.name else ''):
        (ExcellonFile.open(f) if f.suffix=='.drl' else GerberFile.open(f)) for f in OUT.iterdir()}
assert len(parsed['.GTL'].objects)==117
assert len(parsed['.GBL'].objects)==78
assert len(parsed['.drl-PTH'].objects)==78
assert len(parsed['.drl-NPTH'].objects)==4
scale, margin=15,45
im=Image.new('RGB',(round(W*scale)+2*margin,round(H*scale)+2*margin),(20,27,32))
d=ImageDraw.Draw(im)
def screen(x,y): return (margin+x*scale,margin+(H-y)*scale)
d.rectangle([screen(0,H),screen(W,0)],fill=(22,98,70),outline=(200,210,200),width=2)
for obj in parsed['.GTL'].objects:
    for prim in obj.to_primitives(unit=MM):
        (x0,y0),(x1,y1)=prim.bounding_box()
        bounds=[screen(x0,y1),screen(x1,y0)]
        if prim.__class__.__name__=='Circle': d.ellipse(bounds,fill=(200,167,73))
        elif prim.__class__.__name__=='Line':
            d.line([screen(prim.x1,prim.y1),screen(prim.x2,prim.y2)],fill=(200,167,73),width=round(prim.width*scale))
        else: d.rectangle(bounds,fill=(200,167,73))
for obj in parsed['.GTO'].objects:
    for prim in obj.to_primitives(unit=MM):
        (x0,y0),(x1,y1)=prim.bounding_box()
        d.rectangle([screen(x0,y1),screen(x1,y0)],fill=(242,241,215))
for key in ('.drl-PTH','.drl-NPTH'):
    for obj in parsed[key].objects:
        r=obj.tool.diameter/2
        d.ellipse([screen(obj.x-r,obj.y+r),screen(obj.x+r,obj.y-r)],fill=(20,27,32))
im.save(ROOT/'board-preview.png')
report=dict(status='PASS - Gerber parsing and parameterized geometry checks; not an electrical or KiCad DRC signoff',
    dimensions_mm=[W,H],copper_layers=2,pth_count=len(pads),npth_count=4,isolated_nets=len(netlist),
    minimum_copper_clearance_mm=round(min_clear,3),minimum_edge_clearance_mm=round(min_edge,3),
    minimum_mounting_hole_clearance_mm=round(min_mount,3),annular_ring_mm=.4,track_width_mm=TRACK,
    files={f.name:len(v.objects) for f,v in zip(sorted(OUT.iterdir()),[parsed[f.suffix+('-NPTH' if 'NPTH' in f.name else '-PTH' if 'PTH' in f.name else '')] for f in sorted(OUT.iterdir())])})
(ROOT/'validation.json').write_text(json.dumps(report,indent=2))
with zipfile.ZipFile(ROOT/f'{NAME}-gerbers.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(OUT.iterdir()): z.write(f,f.name)
print(json.dumps(report,indent=2))

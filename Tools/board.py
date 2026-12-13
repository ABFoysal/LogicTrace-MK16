import pcbnew as p, csv,uuid
B=p.BOARD();B.SetCopperLayerCount(2)
def point(x,y):return p.VECTOR2I_MM(x+100,y+60)
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_DNS,'LogicTrace-MK16.'+s))
parts=[]
nets={}
def part(ref,val,fp,x,y,pins,angle=0):
    lib,name=fp.split(':')
    f=p.FootprintLoad('C:/Program Files/KiCad/10.0/share/kicad/footprints/'+lib+'.pretty',name)
    assert f,fp
    f.SetReference(ref);f.SetValue(val);f.SetPosition(point(x,y));f.SetOrientationDegrees(angle)
    f.SetFPID(p.LIB_ID(lib,name))
    f.Reference().SetVisible(False);f.Value().SetVisible(False)
    path=p.KIID_PATH()
    path.push_back(p.KIID(uid('root')));path.push_back(p.KIID(uid(ref)));f.SetPath(path)
    B.Add(f)
    pins=pins.split()
    parts.append((ref,val,fp,pins))
    for pad in f.Pads():
        n=pins[int(pad.GetNumber())-1]
        if n=='NC':continue
        if n not in nets:
            nets[n]=p.NETINFO_ITEM(B,'/'+n);B.Add(nets[n])
        pad.SetNet(nets[n])
def header(i,x,y,pins,angle=0):
    part('J'+str(i),'Header','Connector_PinHeader_2.54mm:PinHeader_1x%02d_P2.54mm_Vertical'%len(pins.split()),x,y,pins,angle)
def cap(i,x,y,pins='VDD GND',v='100n',a=0):
    part('C'+str(i),v,'Capacitor_SMD:C_0603_1608Metric',x,y,pins,a)
def res(i,x,y,n,v='10k'):
    part('R'+str(i),v,'Resistor_SMD:R_0603_1608Metric',x,y,n)
def label(x,y,text,h=.9):
    t=p.PCB_TEXT(B);t.SetText(text);t.SetTextSize(p.VECTOR2I_MM(h,h));t.SetTextThickness(p.FromMM(.14))
    t.SetLayer(p.F_SilkS);t.SetPosition(point(x,y));B.Add(t)

title='LogicTrace-MK16'
def pad(s):
    r,n=s.split('.')
    return B.FindFootprintByReference(r).FindPadByNumber(n)
def wire(*seq,w=.25):
    net=pad(seq[0]).GetNet()
    for a,b in zip(seq,seq[1:]):
        def pos(e):
            if isinstance(e,tuple):return point(*e)
            assert pad(e).GetNetname()==net.GetNetname(), e
            return pad(e).GetPosition()
        t=p.PCB_TRACK(B);t.SetLayer(p.F_Cu);t.SetNet(net);t.SetWidth(p.FromMM(w))
        t.SetStart(pos(a));t.SetEnd(pos(b));B.Add(t)
def ground(ref,x,y):
    wire(ref,(x,y),w=.35)
    t=p.PCB_VIA(B);t.SetPosition(point(x,y));t.SetWidth(700000);t.SetDrill(350000)
    t.SetNet(nets['GND']);B.Add(t)

W,H=36,34
header(1,4,6,' '.join('IN'+str(i) for i in range(8))+' GND')
header(2,32,6,' '.join('PA'+str(i) for i in range(8))+' GND')
for i in range(8):
    y=6+i*2.54
    res(i+1,14,y,'IN%d PA%d'%(i,i),'1k')
    res(i+9,21,y,'PA%d GND'%i,'100k')
    wire(f'J1.{i+1}',f'R{i+1}.1')
    wire(f'R{i+1}.2',f'R{i+9}.1')
    wire(f'R{i+9}.1',(20.175,y+1.2),(24,y+1.2),(25.2,y),f'J2.{i+1}')
    ground(f'R{i+9}.2',23,y)
    label(7,y,'D'+str(i));label(29,y,'A'+str(i))
label(18,2,'LOGICTRACE   /   MK16',1.15)
label(8,26.32,'GND');label(28,26.32,'GND')
label(18,30.5,'INPUT   >   3V3 ONLY   >   MCU')

for a,b in zip([(0,0),(W,0),(W,H),(0,H)],[(W,0),(W,H),(0,H),(0,0)]):
    e=p.PCB_SHAPE(B);e.SetShape(p.SHAPE_T_SEGMENT);e.SetStart(point(*a));e.SetEnd(point(*b));e.SetWidth(50000);e.SetLayer(p.Edge_Cuts);B.Add(e)
z=p.ZONE(B);z.SetLayer(p.B_Cu);z.SetNet(nets['GND']);z.SetLocalClearance(250000);z.SetMinThickness(250000);z.SetPadConnection(p.ZONE_CONNECTION_FULL)
z.Outline().NewOutline()
for x,y in [(.5,.5),(W-.5,.5),(W-.5,H-.5),(.5,H-.5)]:z.Outline().Append(point(x,y))
B.Add(z)
p.ZONE_FILLER(B).Fill(B.Zones())
p.SaveBoard('KiCad/'+title+'.kicad_pcb',B)
with open('Hardware/bom.csv','w',newline='') as f:
    writer=csv.writer(f);writer.writerow(['Ref','Value','Footprint','Nets in pin order'])
    for r,v,fp,n in parts:writer.writerow([r,v,fp,' '.join(n)])
import schematic

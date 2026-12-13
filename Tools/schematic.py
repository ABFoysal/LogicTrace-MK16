import csv,uuid
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_DNS,'LogicTrace-MK16.'+s))
root=uid('root')
lib=[];items=[]
font='(effects (font (size 1.15 1.15)))'
with open('Hardware/bom.csv') as f: rows=list(csv.reader(f))[1:]
for j,(ref,value,fp,data) in enumerate(rows):
    nets=data.split()
    names=nets[:]
    if ref=='U1':names=['OUT','GND','IN+','IN-','VS']
    else:names=[str(i+1) for i in range(len(nets))]
    x,y=45+(j%5)*58,42+(j//5)*53
    x=round(x/1.27)*1.27;y=round(y/1.27)*1.27
    name='Core:'+ref
    h=len(nets)*5.08
    pins=[];ids=[]
    for i,net in enumerate(nets):
        dy=i*5.08
        kind='passive'
        if ref=='J3' and i==2:kind='power_out'
        if ref=='U1' and net=='VDD':kind='power_in'
        pins.append(f'(pin {kind} line (at -15.24 {-dy} 0) (length 5.08) (name "{names[i]}" {font})(number "{i+1}" {font}))')
        ids.append(f'(pin "{i+1}" (uuid "{uid(ref+":"+str(i))}"))')
        pos=f'(at {x-15.24:.4f} {y+dy:.4f}'
        if net=='NC':items.append(f'(no_connect {pos})(uuid "{uid(ref+"nc")}"))')
        else:items.append(f'(label "{net}" {pos} 180)(effects (font (size 1.1 1.1))(justify right bottom))(uuid "{uid("l"+ref+":"+str(i))}"))')
    lib.append(f'''(symbol "{name}" (pin_names (offset 1.016)) (in_bom yes)(on_board yes)
    (property "Reference" "{ref[0]}" (at 0 6 0){font})
    (property "Value" "{value}" (at 0 4 0){font})
    (symbol "{ref}_0_1" (rectangle (start -10.16 2.54)(end 10.16 {2.54-h})(stroke (width 0.25)(type default))(fill(type background))))
    (symbol "{ref}_1_1" {''.join(pins)}))''')
    items.append(f'''(symbol (lib_id "{name}")(at {x} {y} 0)(unit 1)(in_bom yes)(on_board yes)(uuid "{uid(ref)}")
    (property "Reference" "{ref}" (at {x} {y-7} 0){font})
    (property "Value" "{value}" (at {x} {y-4.5} 0){font})
    (property "Footprint" "{fp}" (at {x} {y} 0)(effects(font(size 1 1)) hide))
    {''.join(ids)}
    (instances(project "LogicTrace-MK16"(path "/{root}"(reference "{ref}")(unit 1)))))''')
open('KiCad/LogicTrace-MK16.kicad_sch','w').write(f'''(kicad_sch(version 20231120)(generator "eeschema")(uuid "{root}")(paper "A3")
(title_block(title "LogicTrace-MK16")(rev "A")(company "Abul Bashar Foysal"))
(lib_symbols {''.join(lib)}){''.join(items)}
(sheet_instances(path "/"(page "1"))))''')
open('KiCad/Core.kicad_sym','w').write('(kicad_symbol_lib (version 20231120)(generator "kicad_symbol_editor")'+''.join(lib).replace('"Core:', '"')+')')

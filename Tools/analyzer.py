"""LogicTrace-MK16. Decode fixed-size L1 captures and export VCD and CSV."""
import argparse,binascii,csv,struct
from pathlib import Path
import matplotlib.pyplot as plt

FS=500000
N=8192
LABELS=['UART','SCK','MOSI','CS_n','SCL','SDA','PWM','D7']
def pack(data,command=b't',status=0):
    body=struct.pack('<2sBcI',b'L1',status,command,FS)+bytes(data)
    return body+struct.pack('<H',binascii.crc_hqx(body,65535))
def parse(packet):
    if len(packet)<10 or binascii.crc_hqx(packet[:-2],65535)!=int.from_bytes(packet[-2:],'little'):
        raise ValueError('Incomplete record or CRC mismatch')
    tag,status,cmd,rate=struct.unpack('<2sBcI',packet[:8])
    if tag!=b'L1' or rate!=FS or cmd not in (b't',b'c'):raise ValueError('Unsupported header')
    if status==1:raise TimeoutError('No D0 falling edge in 3 s')
    if status:raise IOError('DMA stall or transfer error')
    if len(packet)!=N+10:raise ValueError('Incorrect length')
    return packet[8:-2],cmd

def uart(samples,baud=9600):
    period=FS/baud
    if period<8:raise ValueError('Require at least eight samples per bit')
    i=1
    while i<len(samples):
        if samples[i-1]&1 and not samples[i]&1:
            at=lambda bit:i+round((bit+.5)*period)
            if at(9)>=len(samples):
                yield i,'UART','truncated'
                return
            if not samples[at(0)]&1:
                value=sum((samples[at(j+1)]&1)<<j for j in range(8))
                yield i,'UART',f'0x{value:02X}' if samples[at(9)]&1 else 'framing error'
                i=at(9)
                continue
        i+=1

def spi(samples):
    # Mode 0, sample MOSI on rising SCK while chip select is low.
    bits=value=0
    # If capture begins mid-transaction there is no reliable byte boundary.
    aligned=bool(samples and samples[0]&8)
    if samples and not aligned:yield 0,'SPI','partial start'
    for i in range(1,len(samples)):
        a,b=samples[i-1:i+1]
        if b&8:
            aligned=True
            if bits:yield i,'SPI','partial byte'
            bits=value=0
        elif aligned and not a&2 and b&2:
            value=value*2+((b>>2)&1)
            bits+=1
            if bits==8:
                yield i,'SPI',f'0x{value:02X}'
                value=bits=0
    if bits:yield len(samples)-1,'SPI','truncated'

def i2c(samples):
    active=False
    bits=value=0
    for i in range(1,len(samples)):
        a,b=samples[i-1:i+1]
        if a&b&16 and (a^b)&32:
            if b&32:
                if active:yield i,'I2C','STOP'
                active=False
            else:
                yield i,'I2C','RESTART' if active else 'START'
                active=True
                bits=value=0
        elif active and not a&16 and b&16:
            if bits<8:
                bits+=1
                value=value*2+((b>>5)&1)
            else:
                yield i,'I2C',f'0x{value:02X} '+('NACK' if b&32 else 'ACK')
                bits=value=0
    if active:yield len(samples)-1,'I2C','truncated'

def pulse(data):
    edges=[i for i in range(1,len(data)) if data[i]&64 and not data[i-1]&64]
    if len(edges)<2:return None
    span=edges[-1]-edges[0]
    return FS*(len(edges)-1)/span,100*sum(bool(x&64) for x in data[edges[0]:edges[-1]])/span

def fixture():
    samples=bytearray([57])*N
    def level(bit,start,stop,v):
        for j in range(start,stop):
            samples[j]=(samples[j]&~(1<<bit))|(v<<bit)
    for n in range(0,N,500):level(6,n,min(n+175,N),1)
    for k,byte in enumerate(b'OK'):
        for j,v in enumerate([0]+[(byte>>i)&1 for i in range(8)]+[1]):
            level(0,4096+600*k+round(j*FS/9600),4096+600*k+round((j+1)*FS/9600),v)
    level(3,3700,4510,0)
    for j in range(16):
        t=3705+j*50
        level(2,t,t+50,(0xa53c>>(15-j))&1)
        level(1,t+12,t+37,1)
    level(5,3850,3875,0)
    for j,v in enumerate([int(x) for x in '100100000001011010']):
        t=3875+j*40
        level(4,t,t+20,0)
        level(5,t,t+40,v)
    level(4,4595,4615,0)
    level(5,4595,4635,0)
    return bytes(samples)

def vcd(samples,path):
    with path.open('w',encoding='ascii') as f:
        print('$timescale 1 ns $end\n$scope module LogicTrace $end',file=f)
        for i,name in enumerate(LABELS):print(f'$var wire 1 {chr(65+i)} {name} $end',file=f)
        print('$upscope $end\n$enddefinitions $end',file=f)
        for t,value in enumerate(samples):
            change=255 if t==0 else samples[t-1]^value
            if change:
                print('#'+str(2000*t),file=f)
                for j in range(8):
                    if change&(1<<j):print(str((value>>j)&1)+chr(65+j),file=f)
        print('#'+str(2000*len(samples)),file=f)

def main():
    ap=argparse.ArgumentParser()
    src=ap.add_mutually_exclusive_group(required=True)
    src.add_argument('--demo',action='store_true')
    src.add_argument('--port')
    src.add_argument('--replay',type=Path)
    ap.add_argument('--trigger',action='store_true')
    ap.add_argument('--baud',type=int,default=9600)
    ap.add_argument('--out',type=Path)
    args=ap.parse_args()
    if args.baud<=0 or args.baud>FS/8:ap.error('Invalid UART baud')
    base=args.out or Path('Results/demo' if args.demo else 'recordings/capture')
    base.parent.mkdir(exist_ok=True,parents=True)
    if not args.demo and any(base.with_suffix(s).exists() for s in ['.bin','.csv','.vcd','.png']):
        ap.error('Choose an unused output name')
    if args.demo:packet=pack(fixture())
    elif args.port:
        import serial
        with serial.Serial(args.port,115200,timeout=5) as port:
            port.reset_input_buffer()
            port.write(b't' if args.trigger else b'c')
            header=port.read(8)
            if len(header)!=8:raise TimeoutError('Missing header')
            packet=header+port.read(2 if header[2] else N+2)
    else:packet=args.replay.read_bytes()
    data,cmd=parse(packet)
    events=sorted([*uart(data,args.baud),*spi(data),*i2c(data)])
    print(events)
    print('PWM (Hz, %)',pulse(data))
    base.with_suffix('.bin').write_bytes(packet)
    vcd(data,base.with_suffix('.vcd'))
    with base.with_suffix('.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['sample','microseconds','bus','event'])
        for i,bus,value in events:w.writerow([i,2*i,bus,value])
    fig,ax=plt.subplots(figsize=(11,5.6),layout='constrained')
    for j in range(8):
        ax.step([i*2 for i in range(N)],[7-j+.55*((x>>j)&1) for x in data],where='post',lw=1.25,color=['#006e68','#265579','#b05025','#265579'][j%4])
    ax.set_yticks([7-j+.27 for j in range(8)],LABELS)
    if cmd==b't':ax.axvline(N,ls='--',color='#b05025',alpha=.6)
    if args.demo:ax.set_xlim(7150,10400)
    ax.set_xlabel('Time from start (µs)')
    ax.grid(axis='x',alpha=.2)
    ax.set_title('LogicTrace-MK16   /   '+('Synthetic capture   ·   UART 4F 4B   ·   SPI A5 3C   ·   I²C 90 2D' if args.demo else 'L1 record, nominal 500 kS/s'))
    fig.savefig(base.with_suffix('.png'),dpi=150)
if __name__=='__main__':main()

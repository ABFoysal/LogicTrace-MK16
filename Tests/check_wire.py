import sys
import subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Tools.analyzer import parse,N
data=bytes.fromhex(subprocess.check_output([sys.argv[1] if len(sys.argv)>1 else str(Path('wire.exe').resolve())],text=True))
ring=bytes(i%197 for i in range(N))
assert parse(data[:-10])==(ring[8150:]+ring[:8150],b't')
try:parse(data[-10:])
except TimeoutError:pass
else:raise AssertionError('Missing timeout')
print('PASS C to Python L1 ring rotation, CRC and timeout')

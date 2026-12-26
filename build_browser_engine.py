"""Generate the browser-only game engine archive from the authoritative Python source."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import re
ROOT=Path(__file__).resolve().parent
source=(ROOT/'server.py').read_text()
core=source[:source.index('class Handler(')]
# Remove actual networking and threads; all rules, validation and snapshots retained.
core=core.replace('threading, time, socket, ipaddress, functools, gzip','time')
core=re.sub(r'^from http\.server import .*\n','',core,flags=re.M)
core=re.sub(r'^from urllib\.parse import .*\n','',core,flags=re.M)
core=re.sub(r'^from qrencoder import .*\n','',core,flags=re.M)
core=core.replace("rooms={}; lock=threading.RLock()","rooms={}")
a=core.index('@functools.lru_cache');b=core.index('def clamp',a);core=core[:a]+core[b:]
a=core.index('def loop():');b=core.index('def action(',a);core=core[:a]+core[b:]
a=source.index('    def api(self,a):');b=source.index("if __name__=='__main__':",a)
api='\n'.join(line[4:] if line.startswith('    ') else line for line in source[a:b].splitlines()).replace('def api(self,a):','def api(a):',1)
engine=core+'\n'+api+'\n'
compile(engine,'browser_core.py','exec')
modules=['platformer.py','extra_drive.py','extra_party.py','extra_table.py','v7_room.py','v7_party.py','v7_table.py','v7_sports.py','v8_bump.py','v8_stack.py','v8_table.py','browser_bridge.py']
with ZipFile(ROOT/'web'/'local-engine.zip','w',ZIP_DEFLATED) as z:
 z.writestr('browser_core.py',engine)
 for name in modules:z.write(ROOT/name,name)
print('Engine archive generated:',(ROOT/'web'/'local-engine.zip').stat().st_size,'bytes')

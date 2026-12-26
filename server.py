"""Legacy LAN entry point. Implementation lives in src/partygrid."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
from partygrid.engine import *
from partygrid.lan_server import run
if __name__=='__main__':run()

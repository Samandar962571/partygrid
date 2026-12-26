"""Discover game plugins by package, including modules inside the browser ZIP."""
from importlib import import_module
from pkgutil import iter_modules
from types import ModuleType
from . import games
class GameRegistry:
    def __init__(self):self.modes={};self.plugins={}
    def register(self,plugin:ModuleType):
        definitions=getattr(plugin,'MODES',None)
        if not definitions:return
        for method in ('start','tick','action'):
            if not callable(getattr(plugin,method,None)):raise TypeError(f'{plugin.__name__} missing {method}')
        for mode,meta in definitions.items():
            if mode in self.modes:raise ValueError(f'Duplicate game ID: {mode}')
            if len(meta)!=7 or not isinstance(meta[0],str) or not 2<=meta[2]<=meta[3]<=8:raise ValueError(f'Invalid game metadata: {mode}')
            self.modes[mode]=meta;self.plugins[mode]=plugin
    def discover(self):
        modules=sorted(iter_modules(games.__path__),key=lambda p:(p.name!='classic',p.name))
        for entry in modules:
            if not entry.name.startswith('_'):self.register(import_module(f'{games.__name__}.{entry.name}'))
        return self
    def __getitem__(self,mode):return self.plugins[mode]
REGISTRY=GameRegistry().discover()

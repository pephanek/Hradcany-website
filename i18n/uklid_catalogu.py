# uklid_catalogu.py : spusti build-jazyky s logovanim pouzitych klicu a odstrani z catalog.json nepouzite (osirele) zaznamy.
import sys, os, json, importlib.util
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT); os.chdir(ROOT)
spec=importlib.util.spec_from_file_location('bj',os.path.join(ROOT,'build-jazyky.py')); bj=importlib.util.module_from_spec(spec); spec.loader.exec_module(bj)
used=set()
class LogDict(dict):
    def get(self,k,default=None):
        if k in self: used.add(k)
        return dict.get(self,k,default)
    def __getitem__(self,k): used.add(k); return dict.__getitem__(self,k)
orig_init=bj.Cat.__init__
def init(self):
    orig_init(self); self.d=LogDict(self.d)
bj.Cat.__init__=init
bj.main()
C=os.path.join(ROOT,'i18n','catalog.json'); cat=json.load(open(C,encoding='utf-8'))
keep={k:v for k,v in cat.items() if k in used or not isinstance(v,dict)}
gone=[k for k in cat if k not in keep]
print('\ncatalog:',len(cat),'zaznamu, pouzito',len(used&set(cat)),'→ odstraneno',len(gone))
if '--apply' in sys.argv:
    json.dump(keep,open(C,'w',encoding='utf-8'),ensure_ascii=False,indent=1); print('zapsano',len(keep))
else:
    import collections; print('ukazky:',[ (k,(cat[k].get('cs') or '')[:50]) for k in gone[:8]]); print('(bez --apply se nic nemeni)')

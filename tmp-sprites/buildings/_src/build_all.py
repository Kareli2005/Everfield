"""Rebuild every Everfield building sprite, then the contact sheet."""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bkit, houses, town, farm, utility
OUT = bkit.OUT
for f in glob.glob(os.path.join(OUT, '*.*')):
    if f.endswith(('.ase', '.png', '.gif', '.json')): os.remove(f)
for mod in (houses, town, farm, utility):
    bkit.run(mod.SPECS)
import contact
contact.main()

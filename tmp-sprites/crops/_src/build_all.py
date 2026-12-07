"""Rebuild every crop sprite + contact sheet:  python3 crops/_src/build_all.py"""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
for s in ('crops_grains.py', 'crops_veg.py', 'crops_tall.py', 'icons.py', 'fx.py', 'contact_sheet.py'):
    subprocess.run([sys.executable, os.path.join(here, s)], cwd=here, check=True)

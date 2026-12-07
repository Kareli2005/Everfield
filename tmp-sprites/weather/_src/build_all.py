"""Rebuild every Everfield sky sprite and the contact sheet:  python3 build_all.py"""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
for script in ('atmos.py', 'hud.py', 'contact_sheet.py'):
    subprocess.run([sys.executable, os.path.join(here, script)], cwd=here, check=True)

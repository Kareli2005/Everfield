"""Rebuild every props sprite + manifest + contact sheet:  python3 props/_src/build_all.py"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for script in ('trees.py', 'nature.py', 'fences.py', 'farm.py', 'tools_icons.py', 'village.py', 'contact_sheet.py'):
    print('==', script)
    subprocess.run([sys.executable, os.path.join(HERE, script)], cwd=HERE, check=True)

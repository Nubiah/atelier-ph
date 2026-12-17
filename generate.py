"""Reconstruire le site autonome à partir des modèles HEOS."""
import os, sys, subprocess
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
os.environ['MPLBACKEND']='Agg'
Path('data').mkdir(exist_ok=True)
for name in ['moteur','R449A','R454C','R455A','R513A','build']:
    subprocess.run([sys.executable,name+'.py'],check=True)

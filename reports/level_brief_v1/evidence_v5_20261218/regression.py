"""Run the unmodified V4, V3 and layered regression suites with V5 as their build factory."""
from pathlib import Path
import runpy
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
V = ROOT/'research/level_brief_v1'
sys.path.insert(0, str(V/'evidence_v5'))
import prepare

if __name__=='__main__':
    suites = [V/'evidence_v4/check.py', V/'evidence_v3/check.py', ROOT/'reports/level_brief_v1/evidence_v3_20261218/regression.py']
    if len(sys.argv)==1:
        for suite in suites:
            subprocess.run([sys.executable,'-B',__file__,str(suite)],check=True)
    else:
        suite = Path(sys.argv[1])
        assert suite in suites
        # All scripts import "prepare" by name, which now refers to V5.
        assert prepare.HERE.name=='evidence_v5'
        sys.argv = [str(suite),'-v']
        runpy.run_path(str(suite), run_name='__main__')

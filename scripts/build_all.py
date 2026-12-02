"""Build the syllabus documents and website; run from any directory."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
STEM = 'BIOS5204_Syllabus_2027'

def executable(name, alternatives=()):
    for candidate in (os.environ.get(name.upper()), shutil.which(name), *alternatives):
        if candidate and Path(candidate).is_file():
            return str(candidate)
    raise RuntimeError(f'{name} not found. Install it or set {name.upper()} to its executable path.')

def run(args):
    subprocess.run([str(x) for x in args], cwd=ROOT, check=True)

def build(documents_only=False):
    quarto = None if documents_only else executable('quarto', ['/Applications/quarto/bin/quarto', '/usr/local/bin/quarto'])
    if quarto:
        os.environ['QUARTO'] = quarto
    office = executable('soffice', ['/Applications/LibreOffice.app/Contents/MacOS/soffice'])
    output = ROOT / 'output'
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.syllabus-', dir=output) as tmp:
        stage = Path(tmp)
        run([sys.executable, ROOT/'scripts/build_syllabus.py', '--output-dir', stage])
        run([office, '-env:UserInstallation='+ (stage/'lo-profile').as_uri(), '--headless', '--convert-to', 'pdf', '--outdir', stage, stage/(STEM+'.docx')])
        for ext in ('.docx', '.pdf'):
            f = stage/(STEM+ext)
            if not f.is_file() or not f.stat().st_size:
                raise RuntimeError(f'Missing generated file: {f.name}')
        for ext in ('.docx', '.pdf'):
            os.replace(stage/(STEM+ext), output/(STEM+ext))
    if quarto:
        run([quarto, 'render', '--to', 'html'])
    print('Build completed successfully.', flush=True)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--documents-only', action='store_true')
    args = parser.parse_args()
    try:
        build(args.documents_only)
    except (RuntimeError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f'Build failed: {exc}')

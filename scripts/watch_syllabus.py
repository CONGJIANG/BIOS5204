"""Watch source files and rebuild after a quiet period; Ctrl+C stops."""
import hashlib
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def snapshot():
    paths = [ROOT/'_quarto.yml', ROOT/'styles.css', ROOT/'images/downstate-logo.png']
    paths += list(ROOT.glob('*.qmd'))
    for folder in ('lectures', 'assignments', 'project', 'scripts'):
        paths += list((ROOT/folder).rglob('*.qmd' if folder != 'scripts' else '*.py'))
    result = {}
    for p in paths:
        try:
            result[str(p)] = hashlib.sha256(p.read_bytes()).hexdigest()
        except FileNotFoundError:
            pass
    return result

def main():
    previous = snapshot()
    pending = True
    changed = time.monotonic()-2
    print('Watching course sources. Save a file to rebuild; Ctrl+C to stop.', flush=True)
    while True:
        current = snapshot()
        if current != previous:
            previous = current
            changed = time.monotonic()
            pending = True
        if pending and time.monotonic()-changed >= 1:
            pending = False
            print('Building Word, PDF and HTML...', flush=True)
            result = subprocess.run([sys.executable, str(ROOT/'scripts/build_all.py')], cwd=ROOT)
            if result.returncode:
                print('Build failed. Fix the error and save again to retry.', flush=True)
        time.sleep(.4)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nWatcher stopped.')

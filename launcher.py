"""Non-blocking desktop launcher for local Jupyter Notebook (Windows/Linux/macOS)."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import time

_process = None
_ready = None
_log = None


def launch_status():
    """Report real child status and startup progress without closing a slow GUI."""
    if _process is None:
        return 'No SSCBS process has been started.'
    details = _log.read_text(encoding='utf-8', errors='replace').strip() if _log and _log.exists() else ''
    if _process.poll() is not None:
        state = f'SSCBS has exited (code {_process.returncode}).'
    elif _ready and _ready.exists():
        state = 'SSCBS window is open. Use Alt+Tab or the taskbar if needed.'
    else:
        state = 'SSCBS is starting. The process has not been terminated. Check the taskbar and any Windows prompts.'
    return state + (f'\nStartup log: {_log}\n{details}' if _log else '')


def launch_gui(timeout=8):
    """Launch with the notebook interpreter; never kill a healthy but slow child."""
    global _process, _ready, _log
    if _process is not None and _process.poll() is None:
        print(launch_status())
        return _process
    folder = Path(__file__).resolve().parent
    run_folder = Path(tempfile.mkdtemp(prefix='sscbs-'))
    _ready = run_folder / 'window.ready'
    _log = run_folder / 'startup.log'
    env = os.environ.copy()
    env['SSCBS_READY_FILE'] = str(_ready)
    env['PYTHONIOENCODING'] = 'utf-8'
    with _log.open('w', encoding='utf-8') as log:
        _process = subprocess.Popen(
            [sys.executable, '-u', str(folder / 'main.py')],
            cwd=str(folder), env=env, stdout=log, stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
        )
    deadline = time.monotonic() + max(0, timeout)
    while True:
        if _process.poll() is not None:
            raise RuntimeError(launch_status() + '\nRun the setup cell if a dependency is missing. Tkinter needs a local desktop.')
        if _ready.exists():
            print('SSCBS window opened. Use Alt+Tab or the taskbar if needed.')
            return _process
        if time.monotonic() >= deadline:
            print(launch_status())
            return _process
        time.sleep(0.1)


def stop_gui():
    """Explicitly stop this launcher-owned process (session records will be lost)."""
    if _process is not None and _process.poll() is None:
        _process.terminate()
        try:
            _process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            _process.kill()
            _process.wait()

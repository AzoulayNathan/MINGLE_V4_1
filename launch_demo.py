"""Start the local demo, opening the browser only after the actual server is ready."""
import argparse
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--check', action='store_true', help='Start, check health and stop with a temporary database')
    parser.add_argument('--port', type=int, default=8080)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error('Choose a port between 1024 and 65535.')
    try:
        import qrcode
        import PIL
    except ImportError:
        print('Missing dependencies. Run START_MINGLE.bat or sh start.sh.', flush=True)
        return 1
    with socket.socket() as sock:
        try:
            sock.bind(('127.0.0.1', args.port))
        except OSError:
            print(f'Port {args.port} already in use. Close the other server or choose --port 8081.', flush=True)
            return 1
    import tempfile
    temp = tempfile.TemporaryDirectory() if args.check else None
    db = Path(temp.name) / 'showcase.sqlite' if temp else ROOT / 'data' / 'showcase.sqlite'
    env = dict(os.environ, MINGLE_MODE='demo', MINGLE_HOST='127.0.0.1', MINGLE_PORT=str(args.port), MINGLE_SEED_DEMO='1', MINGLE_DB=str(db))
    process = subprocess.Popen([sys.executable, str(ROOT / 'server.py')], cwd=ROOT, env=env)
    base = f'http://127.0.0.1:{args.port}'
    try:
        for _ in range(150):
            if process.poll() is not None:
                print('Server exited before startup. See the error above.', flush=True)
                return 1
            try:
                with urllib.request.urlopen(base+'/api/health', timeout=1) as response:
                    health = json.load(response)
                if health.get('ok') and health.get('mode') == 'demo':
                    break
            except (OSError, ValueError):
                pass
            time.sleep(.2)
        else:
            print('Server health check timed out.', flush=True)
            return 1
        print(f'MINGLE ready: {base}/ | Demo: {base}/demo', flush=True)
        if args.check:
            with urllib.request.urlopen(base+'/', timeout=5) as response:
                assert response.status == 200 and b'/app.js' in response.read()
            print('Startup self-test: PASS', flush=True)
            return 0
        if not args.no_browser:
            webbrowser.open(base+'/')
        return process.wait()
    except KeyboardInterrupt:
        return 0
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        if temp:
            temp.cleanup()

if __name__ == '__main__':
    sys.exit(main())

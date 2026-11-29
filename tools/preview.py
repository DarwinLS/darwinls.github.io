"""Local preview. Run from the repo root:

    python tools/preview.py            serve the site, and the prototype if present
    python tools/preview.py --build    rebuild the prototype first
    python tools/preview.py --no-open  do not open browser tabs

Site:      http://localhost:8765
Prototype: http://localhost:8766  (only if _private/proto-2026-11 exists)
Ctrl+C stops both.
"""
import functools
import subprocess
import sys
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROTO = ROOT / "_private" / "proto-2026-11"


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        # Always serve fresh files so a rebuild shows on reload.
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *args):
        pass


def serve(directory, port):
    handler = functools.partial(Handler, directory=str(directory))
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main():
    args = sys.argv[1:]
    targets = [("Site", ROOT, 8765)]
    if (PROTO / "site").is_dir():
        if "--build" in args:
            subprocess.run([sys.executable, "build.py"], cwd=PROTO, check=True)
        targets.append(("Prototype", PROTO / "site", 8766))

    servers = []
    for name, directory, port in targets:
        try:
            servers.append(serve(directory, port))
        except OSError as err:
            sys.exit(f"{name}: port {port} is unavailable ({err})")
        url = f"http://localhost:{port}"
        print(f"{name + ':':<11}{url}")
        if "--no-open" not in args:
            webbrowser.open(url)

    print("Ctrl+C to stop.")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
    for server in servers:
        server.shutdown()


if __name__ == "__main__":
    main()

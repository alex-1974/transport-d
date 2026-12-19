#!/usr/bin/env python3
"""Run the existing HTTP probe using the selected compiler and resolved DUB deps."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile
import threading
from http.server import ThreadingHTTPServer

from http_test_server import Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", default=os.environ.get("DC", "dmd"))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="transport-http-") as temporary:
        received = Path(temporary) / "received.bin"
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        server.received_path = received
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            command = [os.environ.get("DUB", "dub"), "run", "--root=tools/http-probe",
                       "--compiler=" + args.compiler, "--force", "--verbose", "--",
                       "http://127.0.0.1:%s/resource" % server.server_port]
            print("HTTP command:", command, flush=True)
            result = subprocess.run(command, cwd=root)
            if result.returncode:
                return result.returncode
            if not received.exists() or received.read_bytes() != bytes([9, 8, 7, 6]):
                print("FAIL: PUT body differs from the expected four bytes", flush=True)
                return 1
            print("HTTP GET/range/EOF/PUT body checks passed", flush=True)
            return 0
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    raise SystemExit(main())

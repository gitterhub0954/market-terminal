"""Read the metadata-only check annotations from an isolated audit job."""

import base64
import json
import subprocess
import sys
import zlib


def read(run):
    def gh(path, jq):
        return subprocess.check_output(
            ["gh", "api", "repos/gitterhub0954/market-terminal/" + path, "--jq", jq],
            text=True,
        ).splitlines()

    for job in gh(
        f"actions/runs/{int(run)}/jobs", '.jobs[]|select(.conclusion=="success")|.id'
    ):
        lines = gh(f"check-runs/{job}/annotations?per_page=100", ".[].message")
        parts = sorted(l.split() for l in lines if l.startswith("AUDIT "))
        if parts:
            blob = "".join(p[2] for p in parts)
            yield json.loads(zlib.decompress(base64.b64decode(blob, validate=True)))


if __name__ == "__main__":
    for obj in read(sys.argv[1]):
        print(json.dumps(obj))

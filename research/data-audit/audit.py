"""Metadata-only runner. Invoked from the repository root, no site build."""

import contextlib
import logging
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from metrics import report


def run(name):
    logging.disable(logging.CRITICAL)
    with (
        open(os.devnull, "w") as sink,
        contextlib.redirect_stdout(sink),
        contextlib.redirect_stderr(sink),
    ):
        if name == "domestic":
            import domestic

            domestic.collect()
        elif name == "exchange":
            import exchange

            for k in ("cfd", "fx", "futures"):
                exchange.collect(k)
        elif name == "europe":
            import europe

            europe.collect()
        elif name == "bis":
            import international

            international.collect()
        else:
            raise ValueError
    from metrics import requests, results

    report()
    if not results or any(
        r.get("error") or r.get("failed") or any(r.get("unmapped", []))
        for r in requests.values()
    ):
        raise ValueError


if __name__ == "__main__":
    try:
        run(sys.argv[1])
    except Exception as exc:  # noqa: BLE001 - prevent response text in logs
        import traceback

        print(
            "::error::Audit stopped",
            type(exc).__name__,
            [f.lineno for f in traceback.extract_tb(exc.__traceback__)],
        )
        sys.exit(1)

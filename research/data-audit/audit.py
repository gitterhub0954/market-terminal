"""Metadata-only runner. Invoked from the repository root, no site build."""
import contextlib, logging, os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from metrics import report

def run(name):
    logging.disable(logging.CRITICAL)
    with open(os.devnull,"w") as sink, contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
        if name=="domestic":
            import domestic
            domestic.collect()
        elif name=="exchange":
            import exchange
            for k in ("cfd","fx","futures"): exchange.collect(k)
        elif name in ("europe","recheck"):
            import europe
            europe.collect(name=="recheck")
        elif name=="rates":
            import exchange
            exchange.collect("futures")
        elif name=="bis":
            import international
            international.collect()
        else: raise ValueError
    report()

if __name__=="__main__":
    try: run(sys.argv[1])
    except Exception as exc:
        import traceback
        print("::error::Audit stopped",type(exc).__name__,[f.lineno for f in traceback.extract_tb(exc.__traceback__)])
        sys.exit(1)

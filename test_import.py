import importlib, traceback

try:
    mod = importlib.import_module("backend.database")
    print("backend.database imported OK")
    names = [n for n in dir(mod) if not n.startswith("_")]
    print("Exported names:", names)
except Exception:
    traceback.print_exc()

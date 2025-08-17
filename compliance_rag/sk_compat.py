# sk_compat.py
from importlib import import_module
import pkgutil
import types

NEEDED_MODEL_NAMES = [
    "vectorstoremodel",
    "VectorStoreRecordKeyField",
    "VectorStoreRecordDataField",
    "VectorStoreRecordVectorField",
]

NEEDED_ENUM_NAMES = ["DistanceFunction", "IndexKind"]

KNOWN_MODEL_PATHS = [
    "semantic_kernel.data.record_definition",   # newer docs
    "semantic_kernel.data",                     # some wheels export directly
    "semantic_kernel.data.vector_store.record_definition",  # alt layout
    "semantic_kernel.data.vector_store",        # alt layout
]

KNOWN_ENUM_PATHS = [
    "semantic_kernel.data.vector",
    "semantic_kernel.data",                     # sometimes exported here
    "semantic_kernel.data.vector_store",
]

def _try_from(module_name: str, names: list[str]) -> dict:
    try:
        m = import_module(module_name)
    except Exception:
        return {}
    out = {}
    for n in names:
        if hasattr(m, n):
            out[n] = getattr(m, n)
    return out

def _scan_semantic_kernel(names: list[str]) -> dict:
    import semantic_kernel as sk
    found = {}
    for _, modname, _ in pkgutil.walk_packages(sk.__path__, sk.__name__ + "."):
        try:
            m = import_module(modname)
        except Exception:
            continue
        for n in names:
            if n not in found and hasattr(m, n):
                found[n] = getattr(m, n)
        if all(k in found for k in names):
            break
    return found

# 1) Try known locations for model annotations
_model = {}
for p in KNOWN_MODEL_PATHS:
    _model |= _try_from(p, NEEDED_MODEL_NAMES)
    if all(k in _model for k in NEEDED_MODEL_NAMES):
        break
if not all(k in _model for k in NEEDED_MODEL_NAMES):
    # brute-force scan
    _model = _scan_semantic_kernel(NEEDED_MODEL_NAMES)

# 2) Try known locations for enums
_enums = {}
for p in KNOWN_ENUM_PATHS:
    _enums |= _try_from(p, NEEDED_ENUM_NAMES)
    if all(k in _enums for k in NEEDED_ENUM_NAMES):
        break
if not all(k in _enums for k in NEEDED_ENUM_NAMES):
    _enums = _scan_semantic_kernel(NEEDED_ENUM_NAMES)

missing = [n for n in (NEEDED_MODEL_NAMES + NEEDED_ENUM_NAMES) if n not in (_model | _enums)]
if missing:
    raise ImportError(
        "Semantic Kernel vector-store symbols not found in this install. "
        f"Missing: {missing}. Try pinning 'semantic-kernel[qdrant]==1.35.3' (clean), "
        "or a newer version once available on PyPI."
    )

# Re-export for your code
vectorstoremodel = _model["vectorstoremodel"]
VectorStoreRecordKeyField = _model["VectorStoreRecordKeyField"]
VectorStoreRecordDataField = _model["VectorStoreRecordDataField"]
VectorStoreRecordVectorField = _model["VectorStoreRecordVectorField"]
DistanceFunction = _enums["DistanceFunction"]
IndexKind = _enums["IndexKind"]

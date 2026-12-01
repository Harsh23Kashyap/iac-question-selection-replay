"""Fixed locations. The released Ambig-IaC clone (MIT, commit 25a5e29) supplies plan_to_spec and the Structure scorer."""
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CLONE = os.path.join(PKG, "private", "src-clone", "ambig-iac")
DATASET = os.path.join(CLONE, "datasets", "ambig-iac")
CACHE = os.environ.get("STUDY_CACHE", os.path.abspath(os.path.join(PKG, "..", "..", "cache")))
MODELS = {
    "qwen25_15b": os.path.join(CACHE, "models", "mlx-community", "Qwen2.5-1.5B-Instruct-4bit", "8b403126fc14f14cfc99bb4cfa72ecbc129ea677"),
}
CLONE_COMMIT = "25a5e29326a48fc76dad5d613477d65bf9e52084"


def use_clone():
    """Put the clone first on sys.path so that `src.*` and `evaluate` resolve to the released code."""
    if CLONE not in sys.path:
        sys.path.insert(0, CLONE)


def task_dir(task_id):
    return os.path.join(DATASET, str(task_id))

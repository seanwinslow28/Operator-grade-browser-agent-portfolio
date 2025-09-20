import os
import pathlib
import time

PRIMARY_MODEL = os.getenv("PRIMARY_MODEL", "openai/gpt-4o-mini")
REASONER_MODEL = os.getenv("REASONER_MODEL", "openai/o3-mini")

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent.parent
ARTIFACTS_DIR = BASE_DIR / ".artifacts"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)


def new_run_dir(prefix: str = "run") -> pathlib.Path:
    ts = time.strftime("%Y%m%d-%H%M%S")
    p = ARTIFACTS_DIR / f"{prefix}-{ts}"
    p.mkdir(parents=True, exist_ok=True)
    (p / "screens").mkdir(exist_ok=True)
    (p / "videos").mkdir(exist_ok=True)
    return p


# Langfuse (optional, auto no-op if keys not present)
LANGFUSE_PUBLIC_KEY = os.getenv("LANGFUSE_PUBLIC_KEY")
LANGFUSE_SECRET_KEY = os.getenv("LANGFUSE_SECRET_KEY")
LANGFUSE_HOST = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")

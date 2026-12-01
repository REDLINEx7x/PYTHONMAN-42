from pathlib import Path
import sys


def resource_path(relative_path: str) -> str:
    """Resolve an asset path from source or a PyInstaller bundle."""
    base = Path(
        getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)
    )
    return str(base / relative_path)

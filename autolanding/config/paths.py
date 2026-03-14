"""Shared path helpers for the results directory structure."""

import re
import unicodedata
from pathlib import Path

RESULTS_DIR = Path(__file__).resolve().parents[2] / "results"


def _sanitize_name(name: str) -> str:
    """Turn a business name into a filesystem-safe folder name."""
    nfkd = unicodedata.normalize("NFKD", name)
    ascii_name = nfkd.encode("ascii", "ignore").decode("ascii")
    cleaned = re.sub(r"[^\w\s-]", "", ascii_name).strip().lower()
    return re.sub(r"[\s-]+", "_", cleaned)


def results_dir_for(business_name: str) -> Path:
    """Return the results directory for a business, e.g. results/ignisci_travel/."""
    return RESULTS_DIR / _sanitize_name(business_name)

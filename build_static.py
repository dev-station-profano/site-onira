import re
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PUBLIC_DIR = ROOT / "dist"
INDEX_FILE = ROOT / "index.html"


def main() -> None:
    page = INDEX_FILE.read_text(encoding="utf-8")
    references = set(
        re.findall(r"""["']((?:assets|attached_assets)/[^"']+)["']""", page)
    )

    if PUBLIC_DIR.exists():
        shutil.rmtree(PUBLIC_DIR)
    PUBLIC_DIR.mkdir(parents=True)
    shutil.copy2(INDEX_FILE, PUBLIC_DIR / "index.html")

    for reference in sorted(references):
        source = (ROOT / reference).resolve()
        if ROOT not in source.parents:
            raise ValueError(f"Asset path escapes the project: {reference}")
        if not source.is_file():
            raise FileNotFoundError(f"Referenced site asset is missing: {reference}")

        destination = PUBLIC_DIR / reference
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)

    print(f"Prepared {len(references)} referenced assets in {PUBLIC_DIR.name}/")


if __name__ == "__main__":
    main()

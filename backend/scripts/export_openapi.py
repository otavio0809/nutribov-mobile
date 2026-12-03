from pathlib import Path
import sys

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.main import app


OUTPUT_PATH = PROJECT_ROOT / "docs" / "openapi.yaml"


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8") as output_file:
        yaml.safe_dump(
            app.openapi(),
            output_file,
            allow_unicode=True,
            sort_keys=False,
            width=100,
        )
    print(f"OpenAPI exportado para {OUTPUT_PATH}")


if __name__ == "__main__":
    main()

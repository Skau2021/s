from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC_PATH = ROOT / "src"
PACKAGE_NAME = "trade_model"
PACKAGE_PATH = SRC_PATH / PACKAGE_NAME

if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

spec = importlib.util.spec_from_file_location(PACKAGE_NAME, PACKAGE_PATH / "__init__.py")
if spec is None or spec.loader is None:
    raise ImportError(f"Cannot load package {PACKAGE_NAME} from {PACKAGE_PATH}")
package = importlib.util.module_from_spec(spec)
package.__path__ = [str(PACKAGE_PATH)]
sys.modules[PACKAGE_NAME] = package
spec.loader.exec_module(package)

cli_spec = importlib.util.spec_from_file_location(f"{PACKAGE_NAME}.cli", PACKAGE_PATH / "cli.py")
if cli_spec is None or cli_spec.loader is None:
    raise ImportError(f"Cannot load module {PACKAGE_NAME}.cli")
cli = importlib.util.module_from_spec(cli_spec)
sys.modules[f"{PACKAGE_NAME}.cli"] = cli
cli_spec.loader.exec_module(cli)

main = cli.main

if __name__ == "__main__":
    main()

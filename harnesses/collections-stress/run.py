"""Trace a delayed customer payment through the debt payment date."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2] / "skills"
for name in ("working-capital-bridge", "cash-waterfall", "arrears-aging"):
    sys.path.insert(0, str(ROOT / name / "scripts"))
from bridge import bridge
from waterfall import allocate
from aging import age


def run(receivables):
    # Cash is measured before the three listed obligations. There are no
    # other changes or receipts between the due date and the reporting date.
    movements = bridge([30, 10, 20], [receivables, 14, 28])
    available = 110 + movements["cash_effect"]
    payments = allocate(available, 25, 55, 15)
    aging = age("2030-04-10", [("loan", "2030-04-01", 55, payments["debt"]["paid"])])
    return {"working_capital": movements, "cash": available, "payments": payments, "aging": aging}


if __name__ == "__main__":
    print(json.dumps({"base": run(45), "delay": run(70)}, indent=2))

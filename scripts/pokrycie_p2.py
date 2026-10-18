"""Zestawia osobno pokrycie instrukcji i galezi wybranych metod."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METHODS = ["BankSystem.wplac", "BankSystem.wyplac", "BankSystem.przelew"]


def main():
    for stage in ("przed", "po"):
        data = json.loads((ROOT / "raport" / "p2" / f"{stage}.json").read_text())

        module = data["files"]["zespol_A.py"]
        print(f"\nPomiar: {stage}")

        totals = dict.fromkeys(
            ("covered_lines", "num_statements", "covered_branches", "num_branches"), 0
        )

        for name in METHODS:
            function = module["functions"][name]
            s = function["summary"]

            for key in totals:
                totals[key] += s[key]

            print(
                f"{name}: instrukcje {s['covered_lines']}/{s['num_statements']} "
                f"({100 * s['covered_lines'] / s['num_statements']:.2f}%), "
                f"galezie {s['covered_branches']}/{s['num_branches']} "
                f"({100 * s['covered_branches'] / s['num_branches']:.2f}%)"
            )

            print(
                f"  Brak linii: {function['missing_lines']}; brak galezi: {function['missing_branches']}"
            )

        print(
            f"Razem: instrukcje {totals['covered_lines']}/{totals['num_statements']} "
            f"({100 * totals['covered_lines'] / totals['num_statements']:.2f}%), "
            f"galezie {totals['covered_branches']}/{totals['num_branches']} "
            f"({100 * totals['covered_branches'] / totals['num_branches']:.2f}%)"
        )

        print(
            f"Laczne pokrycie wybranych metod: "
            f"{100 * (totals['covered_lines'] + totals['covered_branches']) / (totals['num_statements'] + totals['num_branches']):.2f}%"
        )

        s = module["summary"]
        print(
            f"Caly modul: instrukcje {100 * s['covered_lines'] / s['num_statements']:.2f}%, "
            f"galezie {100 * s['covered_branches'] / s['num_branches']:.2f}%"
        )


if __name__ == "__main__":
    main()

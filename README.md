# Uruchomienie testów

Z katalogu głównego repozytorium, Python 3.14:

```bash
uv run --with-requirements requirements-test.txt pytest
```

To samo po instalacji pakietów z `requirements-test.txt` (`pytest`, `pytest-cov`):

```bash
pip install -r requirements-test.txt
pytest
```

Testy P2 są w `tests/test_p2.py`. Logger zapisuje do katalogu tymczasowego.

Pomiar sprzed uzupełnienia testów (tylko nieistniejące konto):

```bash
pytest -m baseline --cov=zespol_A --cov-branch --cov-report=term-missing
```

Pełny zestaw z pokryciem instrukcji i gałęzi:

```bash
pytest --cov=zespol_A --cov-branch --cov-report=term-missing --cov-report=html
```

Zestawienie trzech metod (`wplac`, `wyplac`, `przelew`) z zapisanych pomiarów:

```bash
python3 scripts/pokrycie_p2.py
```

Dane są w `raport/p2/przed.json` i `raport/p2/po.json`. Raport HTML otwiera się w przeglądarce: `raport/p2/html_przed/index.html` oraz `raport/p2/html_po/index.html`.

mutation score = 28 / 66 = .42

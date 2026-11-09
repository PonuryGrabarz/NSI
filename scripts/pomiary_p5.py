"""Odtwórz pomiar do raportu P5 bez zmiany testów źródłowych ani SUT."""

import hashlib
import os
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory


root = Path(__file__).resolve().parents[1]
wyniki = root / "raport" / "p5"
wyniki.mkdir(exist_ok=True)
zrodlo = (root / "tests" / "test_p5.py").read_text()

# Kopia pomiarowa: 20 niezależnych przypadków z fixture bank, po 100 wątków.
# Nie próbujemy tworzyć 10 000 wątków systemowych z bieżącego testu.
assert zrodlo.count("liczba_watkow = 10000") == 1
assert zrodlo.count("def test_wplac_wspolbieznie_na_to_samo_konto(bank):") == 1
kopia = "import pytest\n" + zrodlo.replace("liczba_watkow = 10000", "liczba_watkow = 100")
kopia = kopia.replace(
    "def test_wplac_wspolbieznie_na_to_samo_konto(bank):",
    '@pytest.mark.parametrize("powtorzenie", range(1, 21))\n'
    "def test_wplac_wspolbieznie_na_to_samo_konto(bank, powtorzenie):",
)

with TemporaryDirectory(prefix="p5-", dir="/tmp/opencode") as katalog:
    katalog = Path(katalog)
    (katalog / "test_p5_pomiar.py").write_text(kopia)
    (katalog / "conftest.py").write_text((root / "tests" / "conftest.py").read_text())
    env = os.environ.copy()
    env["PYTHONPATH"] = str(root) + os.pathsep + env.get("PYTHONPATH", "")
    przebieg = subprocess.run(
        [sys.executable, "-m", "pytest", "-c", str(root / "pytest.ini"),
         str(katalog / "test_p5_pomiar.py"), "-v", "-s",
         f"--junitxml={wyniki / 'pomiary.xml'}"],
        cwd=root, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )

naglowek = (
    f"Środowisko: {platform.platform()}; Python {platform.python_version()}\n"
    f"GIL: {sys._is_gil_enabled()}\n"
    f"SHA256 tests/test_p5.py: {hashlib.sha256(zrodlo.encode()).hexdigest()}\n"
    "Konfiguracja kopii: 20 prób po 100 wątków; pozostałe dwa testy bez zmian.\n"
    "Saldo oczekiwane: 11000 (współbieżność), 110000 (obciążenie i porównanie).\n\n"
)
(wyniki / "pomiary.txt").write_text(naglowek + przebieg.stdout)
print(naglowek + przebieg.stdout)
sys.exit(przebieg.returncode)

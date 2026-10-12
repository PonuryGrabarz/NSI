import pytest
from zespol_A import BankSystem

A = "1234567895"
B = "1111111119"


@pytest.fixture
def bank(tmp_path, monkeypatch):
    # Logger zapisuje tylko w katalogu tymczasowym, zachowujac log z P1.
    monkeypatch.chdir(tmp_path)
    system = BankSystem()
    system.utworz_konto(A, "A", 10000)
    system.utworz_konto(B, "B", 200)
    return system

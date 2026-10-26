"""Testy czarnoskrzynkowe P4 według klas i granic opisanych w raporcie."""

from decimal import Decimal

import pytest

from conftest import A
from zespol_A import BankSystem, Konto, KontoNieIstnieje


@pytest.fixture
def pusty_bank(tmp_path, monkeypatch):
    # Logger nie może zmieniać istniejących plików projektu.
    monkeypatch.chdir(tmp_path)
    return BankSystem()


@pytest.mark.parametrize(
    "numer",
    [
        pytest.param(A, id="UK-N1-D5-dlugosc-10-kontrolna-5"),
        pytest.param("0000000000", id="UK-N1-kontrolna-0-zera-wiodace"),
        pytest.param("9000000009", id="UK-N1-kontrolna-9"),
    ],
)
def test_utworz_konto_poprawny_numer(pusty_bank, numer):
    konto = pusty_bank.utworz_konto(numer, "Jan Kowalski", 1000)

    assert isinstance(konto, Konto)
    assert pusty_bank.konta == {numer: konto}
    assert konto.numer == numer
    assert konto.wlasciciel == "Jan Kowalski"
    assert isinstance(konto.saldo, Decimal)
    assert konto.saldo == Decimal("1000")
    assert konto.status == "aktywne"
    assert konto.historia == []


@pytest.mark.parametrize(
    "numer",
    [
        pytest.param("", id="UK-N3-dlugosc-0"),
        pytest.param("12345", id="UK-N3-reprezentant"),
        pytest.param("123456789", id="UK-N3-D1-dlugosc-9"),
        pytest.param("12345678950", id="UK-N4-dlugosc-11"),
        pytest.param("123456789012", id="UK-N4-reprezentant"),
        pytest.param("A234567895", id="UK-N5-litera-poczatek"),
        pytest.param("12345A7895", id="UK-N5-D2-litera-srodek"),
        pytest.param("123456789A", id="UK-N5-litera-koniec"),
        pytest.param("1234567890", id="UK-N6-reprezentant"),
        pytest.param("1234567894", id="UK-N6-D3-kontrolna-4"),
        pytest.param("1234567896", id="UK-N6-kontrolna-6"),
    ],
)
def test_utworz_konto_niepoprawny_numer(pusty_bank, numer):
    with pytest.raises(ValueError):
        pusty_bank.utworz_konto(numer, "Jan Kowalski", 1000)

    assert pusty_bank.konta == {}


def test_utworz_konto_duplikat_uk_n2_d4(pusty_bank):
    konto = pusty_bank.utworz_konto(A, "Jan Kowalski", 1000)

    with pytest.raises(ValueError):
        pusty_bank.utworz_konto(A, "Inny właściciel", 2000)

    assert pusty_bank.konta == {A: konto}
    assert konto.wlasciciel == "Jan Kowalski"
    assert konto.saldo == Decimal("1000")
    assert konto.status == "aktywne"
    assert konto.historia == []


@pytest.mark.parametrize(
    "wlasciciel",
    ["Anna Nowak", "", "A", "   ", "Łukasz Żółć", "Firma Sp. z o.o."],
    ids=["reprezentant", "dlugosc-0", "dlugosc-1", "spacje", "unicode", "firma"],
)
def test_utworz_konto_wlasciciel_uk_w1(pusty_bank, wlasciciel):
    konto = pusty_bank.utworz_konto(A, wlasciciel, 1000)

    assert isinstance(konto, Konto)
    assert konto is pusty_bank.konta[A]
    assert konto.wlasciciel == wlasciciel


@pytest.mark.parametrize(
    "saldo",
    [1000, 1000.25, Decimal("1000"), Decimal("-0.01"), Decimal("0"), Decimal("0.01")],
    ids=["int", "float", "Decimal", "ujemne", "zero", "dodatnie"],
)
def test_utworz_konto_saldo_uk_s1(pusty_bank, saldo):
    konto = pusty_bank.utworz_konto(A, "Jan Kowalski", saldo)

    assert konto is pusty_bank.konta[A]
    assert isinstance(konto.saldo, Decimal)
    assert konto.saldo == Decimal(str(saldo))


def test_utworz_konto_saldo_domyslne_uk_s1(pusty_bank):
    konto = pusty_bank.utworz_konto(A, "Jan Kowalski")

    assert konto is pusty_bank.konta[A]
    assert isinstance(konto.saldo, Decimal)
    assert konto.saldo == Decimal("0")


@pytest.mark.parametrize(
    "metoda,status_poczatkowy,status_docelowy",
    [
        pytest.param("zablokuj_konto", "aktywne", "zablokowane", id="ZK-N3-N1-N2"),
        pytest.param("odblokuj_konto", "zablokowane", "aktywne", id="OK-N3-N1-N2"),
    ],
)
def test_zmiana_statusu_i_ponowienie(
    pusty_bank, metoda, status_poczatkowy, status_docelowy
):
    operacja = getattr(pusty_bank, metoda)

    with pytest.raises(KontoNieIstnieje):
        operacja(A)

    assert pusty_bank.konta == {}
    konto = pusty_bank.utworz_konto(A, "Jan Kowalski", 1000)
    if status_poczatkowy == "zablokowane":
        pusty_bank.zablokuj_konto(A)
    assert konto.status == status_poczatkowy

    for _ in range(2):
        operacja(A)

        assert pusty_bank.konta == {A: konto}
        assert konto.status == status_docelowy
        assert konto.saldo == Decimal("1000")
        assert konto.historia == []

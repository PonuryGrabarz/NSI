from datetime import date, timedelta
from decimal import Decimal

import pytest

from zespol_A import KontoNieIstnieje, KontoZablokowane
from conftest import A, B


def snapshot(bank):
    return {n: (k.saldo, list(k.historia), k.status) for n, k in bank.konta.items()}


def odmowa(bank, method, args, error):
    przed = snapshot(bank)
    with pytest.raises(error):
        getattr(bank, method)(*args)
    assert snapshot(bank) == przed, "Odrzucona operacja zmienila stan kont"


@pytest.mark.baseline
@pytest.mark.parametrize("method,typ", [("wplac", "wplata"), ("wyplac", "wyplata"), ("przelew", "przelew_wychodzacy")])
def test_poprawna_operacja(bank, method, typ):
    kwota = Decimal("25.25")
    args = (A, B, kwota) if method == "przelew" else (A, kwota)
    wynik = getattr(bank, method)(*args)
    oczekiwane = Decimal("10025.25") if method == "wplac" else Decimal("9974.75")
    assert wynik == bank.konta[A].saldo == oczekiwane
    assert isinstance(wynik, Decimal)
    assert bank.konta[A].historia == [(date.today(), typ, kwota)]
    assert bank.konta[B].saldo == (Decimal("225.25") if method == "przelew" else Decimal("200"))
    assert bank.konta[B].historia == ([(date.today(), "przelew_przychodzacy", kwota)] if method == "przelew" else [])


@pytest.mark.baseline
@pytest.mark.parametrize("method", ["wplac", "wyplac", "przelew"])
def test_zero(bank, method):
    args = (A, B, 0) if method == "przelew" else (A, 0)
    odmowa(bank, method, args, ValueError)


@pytest.mark.parametrize("method", ["wplac", "wyplac", "przelew"])
def test_kwota_ujemna(bank, method):
    args = (A, B, -1) if method == "przelew" else (A, -1)
    odmowa(bank, method, args, ValueError)


@pytest.mark.parametrize("kwota", ["10", None, [], {}])
def test_wplata_nieliczbowa(bank, kwota):
    odmowa(bank, "wplac", (A, kwota), TypeError)


@pytest.mark.parametrize("method", ["wplac", "wyplac", "przelew"])
def test_brak_konta(bank, method):
    args = ("9999999991", B, 1) if method == "przelew" else ("9999999991", 1)
    odmowa(bank, method, args, KontoNieIstnieje)


def test_przelew_brak_odbiorcy(bank):
    odmowa(bank, "przelew", (A, "9999999991", 1), KontoNieIstnieje)


@pytest.mark.parametrize("method", ["wyplac", "przelew"])
def test_zablokowane_zrodlo(bank, method):
    bank.zablokuj_konto(A)
    args = (A, B, 1) if method == "przelew" else (A, 1)
    odmowa(bank, method, args, KontoZablokowane)


def test_wplata_na_zablokowane_konto(bank):
    # Dokumentacja ogranicza blokade do operacji wychodzacych.
    bank.zablokuj_konto(A)
    assert bank.wplac(A, 1) == Decimal("10001")
    assert bank.konta[A].historia == [(date.today(), "wplata", Decimal("1"))]
    assert bank.konta[A].status == "zablokowane"


def test_przelew_brak_srodkow(bank):
    odmowa(bank, "przelew", (A, B, Decimal("10000.01")), ValueError)


def test_przelew_ponad_limit(bank):
    bank.konta[A].saldo = Decimal("2000000")
    odmowa(bank, "przelew", (A, B, Decimal("1000000.01")), ValueError)


def test_przelew_dokladnie_limit_i_saldo(bank):
    bank.konta[A].saldo = Decimal("1000000")
    assert bank.przelew(A, B, Decimal("1000000")) == 0
    assert bank.konta[B].saldo == Decimal("1000200")
    assert bank.konta[A].historia == [(date.today(), "przelew_wychodzacy", Decimal("1000000"))]
    assert bank.konta[B].historia == [(date.today(), "przelew_przychodzacy", Decimal("1000000"))]


@pytest.mark.parametrize("kwota", [1, 0.1])
def test_wplata_typy_liczbowe(bank, kwota):
    assert bank.wplac(A, kwota) == Decimal("10000") + Decimal(str(kwota))
    assert bank.konta[A].historia == [(date.today(), "wplata", Decimal(str(kwota)))]


def test_wyplata_dokladnie_saldo_i_limit(bank):
    bank.konta[A].saldo = Decimal("5000")
    assert bank.wyplac(A, 5000) == 0
    assert bank.konta[A].historia == [(date.today(), "wyplata", Decimal("5000"))]


@pytest.mark.xfail(strict=True, reason="P2-W1: brak kontroli dostepnego salda")
def test_wyplata_brak_srodkow(bank):
    bank.konta[A].saldo = Decimal("100")
    odmowa(bank, "wyplac", (A, Decimal("100.01")), ValueError)


@pytest.mark.xfail(strict=True, reason="P2-W2: brak kontroli limitu dziennego")
def test_wyplata_ponad_limit(bank):
    odmowa(bank, "wyplac", (A, Decimal("5000.01")), ValueError)


@pytest.mark.xfail(strict=True, reason="P2-W2: brak sumowania dzisiejszych wyplat i przelewow")
@pytest.mark.parametrize("typ", ["wyplata", "przelew_wychodzacy"])
def test_wyplata_limit_laczny(bank, typ):
    bank.konta[A].dodaj_wpis(typ, Decimal("4900"), date.today())
    odmowa(bank, "wyplac", (A, Decimal("100.01")), ValueError)


def test_wyplata_granica_limitu_z_historia(bank):
    bank.konta[A].dodaj_wpis("wyplata", Decimal("4900"), date.today())
    bank.konta[A].dodaj_wpis("wyplata", Decimal("5000"), date.today() - timedelta(days=1))
    bank.konta[A].dodaj_wpis("wplata", Decimal("5000"), date.today())
    historia = list(bank.konta[A].historia)
    assert bank.wyplac(A, 100) == Decimal("9900")
    assert bank.konta[A].historia == historia + [(date.today(), "wyplata", Decimal("100"))]

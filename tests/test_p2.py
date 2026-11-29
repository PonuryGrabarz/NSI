from decimal import Decimal
from datetime import date

import pytest

from conftest import A, B
from zespol_A import KontoNieIstnieje, KontoZablokowane


def snapshot(bank):
    return {n: (k.saldo, list(k.historia), k.status) for n, k in bank.konta.items()}


def odmowa(bank, method, args, error, match=None):
    przed = snapshot(bank)

    with pytest.raises(error, match=match):
        getattr(bank, method)(*args)

    assert snapshot(bank) == przed, "Odrzucona operacja zmienila stan kont"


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


@pytest.mark.parametrize("method", ["wplac", "wyplac", "przelew"])
def test_zero(bank, method):
    args = (A, B, 0) if method == "przelew" else (A, 0)
    
    odmowa(bank, method, args, ValueError)


@pytest.mark.baseline
@pytest.mark.parametrize("method", ["wplac", "wyplac", "przelew"])
def test_brak_konta(bank, method):
    args = ("9999999991", B, 1) if method == "przelew" else ("9999999991", 1)
    
    odmowa(bank, method, args, KontoNieIstnieje)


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


def test_wplata_nieliczbowa(bank):
    odmowa(bank, "wplac", (A, "sto"), TypeError, "Kwota musi byc liczba")


def test_wyplata_zablokowane(bank):
    bank.zablokuj_konto(A)

    odmowa(bank, "wyplac", (A, Decimal("1")), KontoZablokowane, f"Konto {A} jest zablokowane")


def test_przelew_zablokowane(bank):
    bank.zablokuj_konto(A)

    odmowa(bank, "przelew", (A, B, Decimal("1")), KontoZablokowane)


@pytest.mark.xfail(strict=True, reason="P2-W3: podwojne nawiasy w f-string, numer konta nie trafia do komunikatu")
def test_przelew_zablokowane_komunikat(bank):
    bank.zablokuj_konto(A)

    odmowa(bank, "przelew", (A, B, Decimal("1")), KontoZablokowane, f"Konto {A} jest zablokowane")


def test_przelew_brak_srodkow(bank):
    odmowa(
        bank,
        "przelew",
        (A, B, Decimal("10000.01")),
        ValueError,
        "Niewystarczajace srodki na koncie zrodlowym",
    )


def test_przelew_limit_systemowy(bank):
    bank.konta[A].saldo = Decimal("1000000.01")

    odmowa(
        bank,
        "przelew",
        (A, B, Decimal("1000000.01")),
        ValueError,
        "Przelew przekracza dzienny limit systemowy",
    )


def test_przelew_brak_konta_docelowego(bank):
    odmowa(bank, "przelew", (A, "9999999991", Decimal("1")), KontoNieIstnieje)


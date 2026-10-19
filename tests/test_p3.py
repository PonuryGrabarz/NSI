from datetime import date
from decimal import Decimal

import pytest
from conftest import A, B
from zespol_A import Konto


@pytest.mark.parametrize(
    "method,typ,saldo_a,saldo_b",
    [
        ("wplac", "wplata", "10000.01", "200"),
        ("wyplac", "wyplata", "9999.99", "200"),
        ("przelew", "przelew_wychodzacy", "9999.99", "200.01"),
    ],
)
def test_operacja_na_jeden_grosz(bank, method, typ, saldo_a, saldo_b):
    kwota = Decimal("0.01")
    dzis = date.today()
    args = (A, B, kwota) if method == "przelew" else (A, kwota)

    wynik = getattr(bank, method)(*args)

    assert isinstance(wynik, Decimal)

    assert wynik == bank.konta[A].saldo == Decimal(saldo_a)

    assert bank.konta[A].historia == [(dzis, typ, kwota)]
    assert bank.konta[B].saldo == Decimal(saldo_b)
    assert bank.konta[B].historia == (
        [(dzis, "przelew_przychodzacy", kwota)] if method == "przelew" else []
    )


def test_przelew_rowny_limitowi_systemowemu(bank):
    bank.konta[A].saldo = Decimal("1000001")
    kwota = Decimal("1000000")
    dzis = date.today()

    wynik = bank.przelew(A, B, kwota)

    assert isinstance(wynik, Decimal)
    assert wynik == bank.konta[A].saldo == Decimal("1")

    assert bank.konta[B].saldo == Decimal("1000200")
    assert bank.konta[A].historia == [(dzis, "przelew_wychodzacy", kwota)]
    assert bank.konta[B].historia == [(dzis, "przelew_przychodzacy", kwota)]


def test_utworz_konto_zwraca_zapisane_konto(bank):
    numer = "2222222228"
    wlasciciel = "Jan Kowalski"
    saldo = Decimal("123.45")

    wynik = bank.utworz_konto(numer, wlasciciel, saldo)

    assert wynik is bank.konta[numer]

    assert isinstance(wynik, Konto)

    assert wynik.numer == numer
    assert wynik.wlasciciel == wlasciciel

    assert isinstance(wynik.saldo, Decimal)

    assert wynik.saldo == saldo
    assert wynik.status == "aktywne"
    assert wynik.historia == []

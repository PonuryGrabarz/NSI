"""P5, punkt 1: równoczesne wpłaty na to samo konto."""

from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier

from conftest import A


def test_wplac_wspolbieznie_na_to_samo_konto(bank):
    liczba_watkow = 10000

    kwota = Decimal("10")

    konto = bank.konta[A]
    saldo_poczatkowe = konto.saldo
    liczba_wpisow = len(konto.historia)

    start = Barrier(liczba_watkow, timeout=10)

    def wykonaj_wplate():
        # Wszystkie wątki czekają, aż pozostałe będą gotowe do wpłaty.
        start.wait()
        bank.wplac(A, kwota)

    with ThreadPoolExecutor(max_workers=liczba_watkow) as executor:
        zadania = [executor.submit(wykonaj_wplate) for _ in range(liczba_watkow)]
        for zadanie in zadania:
            zadanie.result(timeout=15)

    oczekiwane_saldo = saldo_poczatkowe + liczba_watkow * kwota
    assert konto.saldo == oczekiwane_saldo, (
        f"Oczekiwano salda {oczekiwane_saldo}, otrzymano {konto.saldo} "
        f"po {liczba_watkow} równoczesnych wpłatach po {kwota}."
    )

    assert len(konto.historia) == liczba_wpisow + liczba_watkow

    assert all(
        typ == "wplata" and wpisana_kwota == kwota
        for _, typ, wpisana_kwota in konto.historia[liczba_wpisow:]
    )

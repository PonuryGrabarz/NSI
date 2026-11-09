"""P5: współbieżność, czas wykonania i przepustowość (punkty 1, 3–5)."""

from decimal import Decimal
from threading import Barrier
from statistics import median
from time import perf_counter
from concurrent.futures import ThreadPoolExecutor

from conftest import A
from zespol_A import BankSystem


def test_wplac_wspolbieznie_na_to_samo_konto(bank):
    liczba_watkow = 10000

    kwota = Decimal("10")

    konto = bank.konta[A]
    saldo_poczatkowe = konto.saldo
    liczba_wpisow = len(konto.historia)

    start = Barrier(liczba_watkow, timeout=10)

    def wykonaj_wplate():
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


def test_wplac_obciazenie_10000_operacji(bank):
    liczba_operacji = 10_000

    kwota = Decimal("10")
    konto = bank.konta[A]

    saldo_poczatkowe = konto.saldo
    liczba_wpisow = len(konto.historia)

    start = perf_counter()

    for _ in range(liczba_operacji):
        bank.wplac(A, kwota)

    czas_wykonania = perf_counter() - start

    assert konto.saldo == saldo_poczatkowe + liczba_operacji * kwota

    assert len(konto.historia) == liczba_wpisow + liczba_operacji

    assert all(
        typ == "wplata" and wpisana_kwota == kwota
        for _, typ, wpisana_kwota in konto.historia[liczba_wpisow:]
    )

    print(
        f"\nP5, punkt 3: {liczba_operacji} sekwencyjnych wpłat po {kwota}; "
        f"czas wykonania: {czas_wykonania:.6f} s "
        f"({czas_wykonania * 1000:.3f} ms); saldo końcowe: {konto.saldo}."
    )


def test_wplac_porownanie_sekwencyjnie_i_wielowatkowo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    liczba_operacji = 10_000
    liczba_watkow = 8
    liczba_powtorzen = 5

    kwota = Decimal("10")

    saldo_poczatkowe = Decimal("10000")

    czasy = {"sekwencyjnie": [], "wielowątkowo": []}

    def zmierz_wariant(wariant):
        system = BankSystem()

        konto = system.utworz_konto(A, "A", saldo_poczatkowe)

        start = perf_counter()

        if wariant == "sekwencyjnie":
            for _ in range(liczba_operacji):
                system.wplac(A, kwota)
        else:
            with ThreadPoolExecutor(max_workers=liczba_watkow) as executor:
                zadania = [
                    executor.submit(system.wplac, A, kwota)

                    for _ in range(liczba_operacji)
                ]

                for zadanie in zadania:
                    zadanie.result()

        czas = perf_counter() - start

        print(
            f"{wariant}: {czas:.6f} s; "
            f"przepustowość: {liczba_operacji / czas:.2f} operacji/s; "
            f"saldo: {konto.saldo}; wpisy historii: {len(konto.historia)}"
        )

        assert konto.saldo == saldo_poczatkowe + liczba_operacji * kwota, wariant

        assert len(konto.historia) == liczba_operacji, wariant

        assert all(
            typ == "wplata" and wpisana_kwota == kwota
            for _, typ, wpisana_kwota in konto.historia
        ), wariant

        return czas

    for proba in range(liczba_powtorzen):
        print(f"\nP5, punkty 4 i 5, próba {proba + 1}/{liczba_powtorzen}:")

        kolejnosc = list(czasy) if proba % 2 == 0 else list(reversed(czasy))

        for wariant in kolejnosc:
            czasy[wariant].append(zmierz_wariant(wariant))

    czas_sekwencyjny = median(czasy["sekwencyjnie"])
    czas_wielowatkowy = median(czasy["wielowątkowo"])

    print(
        f"\nMediany z {liczba_powtorzen} prób po {liczba_operacji} wpłat: "
        f"sekwencyjnie {czas_sekwencyjny:.6f} s; "
        f"wielowątkowo ({liczba_watkow} wątków) {czas_wielowatkowy:.6f} s. "
        f"Stosunek czasu wielowątkowego do sekwencyjnego: "
        f"{czas_wielowatkowy / czas_sekwencyjny:.2f}."
    )

    for wariant, pomiary in czasy.items():
        przepustowosc = median(liczba_operacji / czas for czas in pomiary)
        
        print(
            f"Mediana przepustowości, {wariant}: "
            f"{przepustowosc:.2f} operacji/s."
        )

"""Demonstracja na zaliczenie: przelew zewnętrzny naiwny, z retry i z circuit breakerem.

Uruchomienie z katalogu głównego repozytorium:
    python3 scripts/demo_p8.py

Odstępy retry (1 s, 2 s) są prawdziwe, żeby było je widać na żywo.
Zegar breakera jest symulowany, żeby nie czekać 30 s.
"""

import os
import random
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.chdir(tempfile.mkdtemp())  # ewentualne wpisy loggera nie trafią do awarie.jsonl z P1

from zespol_A import (  # noqa: E402
    BankSystem,
    CircuitBreaker,
    ObwodOtwarty,
    ProcesorNiedostepny,
    ZewnetrznyProcesor,
    przelew_z_ponawianiem,
)

A, CEL, KWOTA = "1234567895", "0000000000", 100


class LicznikProcesora(ZewnetrznyProcesor):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.wywolania = 0

    def wyslij_przelew(self, *args):
        self.wywolania += 1
        print(f"    procesor: próba {self.wywolania} ({time.strftime('%H:%M:%S')})")
        return super().wyslij_przelew(*args)


def nowy_bank():
    bank = BankSystem()
    bank.utworz_konto(A, "Klient A", 10000)
    return bank


def pokaz(tytul, operacja, bank):
    print(f"\n== {tytul}")
    try:
        wynik = operacja()
        print(f"    wynik: {wynik}")
    except ProcesorNiedostepny as blad:
        print(f"    wyjątek: {type(blad).__name__}: {blad}")
    print(f"    saldo A: {bank.konta[A].saldo}")


# 1. Ten sam procesor (p = 0,5, ziarno 1): pierwsza próba pada, druga przechodzi.
bank = nowy_bank()
proc = LicznikProcesora(0.5, generator=random.Random(1))
pokaz("Wersja naiwna, p = 0,5",
      lambda: bank.przelew_zewnetrzny(A, CEL, KWOTA, procesor=proc), bank)

bank = nowy_bank()
proc = LicznikProcesora(0.5, generator=random.Random(1))
pokaz("Retry, p = 0,5 (odstęp 1 s)",
      lambda: przelew_z_ponawianiem(bank, A, CEL, KWOTA, procesor=proc), bank)

bank = nowy_bank()
proc = LicznikProcesora(1.0, generator=random.Random(1))
pokaz("Retry, p = 1,0 (odstępy 1 s i 2 s, potem wyjątek)",
      lambda: przelew_z_ponawianiem(bank, A, CEL, KWOTA, procesor=proc), bank)

# 2. Circuit breaker przy trwałej awarii; zegar symulowany.
print("\n== Circuit breaker, p = 1,0, próg 3, czas otwarcia 30 s")
teraz = [0.0]
cb = CircuitBreaker(prog=3, czas_otwarcia=30, zegar=lambda: teraz[0])
bank = nowy_bank()
proc = LicznikProcesora(1.0, generator=random.Random(1))
for t in (0, 1, 2, 3, 31.9, 32, 33):  # obwód otwarty od t = 2 s
    teraz[0] = t
    try:
        cb.wywolaj(bank.przelew_zewnetrzny, A, CEL, KWOTA, procesor=proc)
    except ObwodOtwarty:
        print(f"  t = {t:>4} s: ObwodOtwarty, procesor NIE wywołany")
    except ProcesorNiedostepny:
        print(f"  t = {t:>4} s: ProcesorNiedostepny")
    print(f"           stan obwodu: {cb.stan}")
print(f"    wywołania procesora: {proc.wywolania}, saldo A: {bank.konta[A].saldo}")

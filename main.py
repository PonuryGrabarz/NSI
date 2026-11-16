from datetime import date
from decimal import Decimal
from pathlib import Path

from zespol_A import BankSystem, ZewnetrznyProcesor


def __main__():
    Path("awarie.jsonl").unlink(missing_ok=True)
    bank = BankSystem()
    numer1 = "1234567895"
    numer2 = "1111111119"
    dzis = date.today()
    # bank.utworz_konto(numer1, "Jan Kowalski", 100)
    # bank.utworz_konto(numer1, "Żaneta", 200)

    try:
        print(bank.utworz_konto(numer1, "Maciek", 200))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.utworz_konto(numer2, "Żaneta O'Connor <>& 😊", 300))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.utworz_konto("", "Jan", 0))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.utworz_konto("!@#$%^&*()", "Jan", 0))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.utworz_konto("1234567890", "Jan", 0))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.utworz_konto(numer1, "Inny właściciel", 999))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.utworz_konto("2222222228", "", 0))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.utworz_konto("3333333337", "Jan", -100))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.wplac(numer1, Decimal("50.25")))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.wplac(numer1, 0))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.wplac(numer1, -100))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.wplac(numer1, ""))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.wplac(numer1, None))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.wplac("9999999991", 100))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.wyplac(numer1, 50))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.wyplac(numer1, 250))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.wyplac(numer1, -1000))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.wyplac(numer1, Decimal("1E+100")))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.przelew(numer2, numer1, 25))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.przelew(numer2, numer1, -10))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.przelew(numer2, numer2, 10))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.zablokuj_konto(numer2))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.wyplac(numer2, 10))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.odblokuj_konto(numer2))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.nalicz_odsetki(numer2, 6, 12))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.nalicz_odsetki(numer2, 6, -1))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.historia_w_okresie(numer2, dzis, dzis))
    except Exception as blad:
        print(type(blad).__name__, blad)

    try:
        print(bank.wyciag_miesieczny(numer2, dzis.year, 13))
    except Exception as blad:
        print(type(blad).__name__, blad)

    procesor = ZewnetrznyProcesor(prawdopodobienstwo_awarii=1.0)
    try:
        print(bank.przelew_zewnetrzny(numer2, "0000000000", 10, procesor))
    except Exception as blad:
        print(type(blad).__name__, blad)


if __name__ == "__main__":
    __main__()

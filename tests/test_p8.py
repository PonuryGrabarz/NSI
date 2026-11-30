"""P8: retry z rosnącym odstępem wokół przelew_zewnetrzny."""

import random
from datetime import date
from decimal import Decimal

import pytest

from conftest import A
from zespol_A import ProcesorNiedostepny, ZewnetrznyProcesor, przelew_z_ponawianiem

DOCELOWY = "0000000000"
KWOTA = Decimal("10")


class KolejneLiczby:
    """Fixed sequence returned by random(), the processor's injection point."""

    def __init__(self, wartosci):
        self._wartosci = iter(wartosci)

    def random(self):
        return next(self._wartosci)


def _bez_czekania(monkeypatch):
    odstepy = []
    monkeypatch.setattr("zespol_A.time.sleep", odstepy.append)
    return odstepy


def test_trzecia_proba_ksieguje_raz_po_odstepach_1_i_2(bank, monkeypatch):
    odstepy = _bez_czekania(monkeypatch)
    saldo = bank.konta[A].saldo
    procesor = ZewnetrznyProcesor(
        prawdopodobienstwo_awarii=0.5,
        generator=KolejneLiczby([0.0, 0.0, 0.99]),
    )

    wynik = przelew_z_ponawianiem(
        bank, A, DOCELOWY, KWOTA, procesor=procesor
    )

    assert wynik == {"status": "zaksiegowano", "numer_referencyjny": "REF000003"}
    assert procesor.licznik_wywolan == 3
    assert odstepy == [1, 2]
    assert bank.konta[A].saldo == saldo - KWOTA
    assert bank.konta[A].historia == [
        (date.today(), "przelew_zewnetrzny", KWOTA)
    ]


def test_po_trzech_awariach_zglasza_wyjatek_i_nie_obciaza(bank, monkeypatch):
    odstepy = _bez_czekania(monkeypatch)
    saldo = bank.konta[A].saldo
    historia = list(bank.konta[A].historia)
    procesor = ZewnetrznyProcesor(
        prawdopodobienstwo_awarii=1.0,
        generator=KolejneLiczby([0.0, 0.0, 0.0]),
    )

    with pytest.raises(ProcesorNiedostepny):
        przelew_z_ponawianiem(bank, A, DOCELOWY, KWOTA, procesor=procesor)

    assert procesor.licznik_wywolan == 3
    assert odstepy == [1, 2]
    assert bank.konta[A].saldo == saldo
    assert bank.konta[A].historia == historia


def test_inny_blad_nie_jest_ponawiany(bank, monkeypatch):
    odstepy = _bez_czekania(monkeypatch)
    saldo = bank.konta[A].saldo
    procesor = ZewnetrznyProcesor(
        prawdopodobienstwo_awarii=1.0,
        generator=KolejneLiczby([0.0, 0.0, 0.0]),
    )

    with pytest.raises(ValueError):
        przelew_z_ponawianiem(bank, A, DOCELOWY, Decimal("0"), procesor=procesor)

    assert procesor.licznik_wywolan == 0
    assert odstepy == []
    assert bank.konta[A].saldo == saldo


def test_retry_na_procesorze_z_przykladu_dokumentacji(bank, monkeypatch):
    # sut_dokumentacja.pdf: p = 1.0 and random.Random(1) always fails.
    odstepy = _bez_czekania(monkeypatch)
    saldo = bank.konta[A].saldo
    historia = list(bank.konta[A].historia)
    procesor = ZewnetrznyProcesor(
        prawdopodobienstwo_awarii=1.0,
        generator=random.Random(1),
    )

    with pytest.raises(ProcesorNiedostepny):
        bank.przelew_zewnetrzny(A, DOCELOWY, 100, procesor=procesor)

    assert procesor.licznik_wywolan == 1
    assert bank.konta[A].saldo == saldo

    odstepy.clear()
    procesor = ZewnetrznyProcesor(
        prawdopodobienstwo_awarii=1.0,
        generator=random.Random(1),
    )
    with pytest.raises(ProcesorNiedostepny):
        przelew_z_ponawianiem(bank, A, DOCELOWY, 100, procesor=procesor)

    assert procesor.licznik_wywolan == 3
    assert odstepy == [1, 2]
    assert bank.konta[A].saldo == saldo
    assert bank.konta[A].historia == historia


def test_retry_ze_ziarnem_1_udaje_sie_za_drugim_razem(bank, monkeypatch):
    # Same seed at p = 0.5: the first attempt fails and the second is accepted.
    odstepy = _bez_czekania(monkeypatch)
    saldo = bank.konta[A].saldo
    procesor = ZewnetrznyProcesor(
        prawdopodobienstwo_awarii=0.5,
        generator=random.Random(1),
    )

    wynik = przelew_z_ponawianiem(bank, A, DOCELOWY, 100, procesor=procesor)

    assert wynik == {"status": "zaksiegowano", "numer_referencyjny": "REF000002"}
    assert procesor.licznik_wywolan == 2
    assert odstepy == [1]
    assert bank.konta[A].saldo == saldo - Decimal("100")
    assert bank.konta[A].historia == [
        (date.today(), "przelew_zewnetrzny", Decimal("100"))
    ]

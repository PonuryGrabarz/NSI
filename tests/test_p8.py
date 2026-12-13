"""P8: retry z rosnącym odstępem wokół przelew_zewnetrzny."""

import random
from datetime import date
from decimal import Decimal

import pytest

from conftest import A
from zespol_A import (
    CircuitBreaker,
    ObwodOtwarty,
    ProcesorNiedostepny,
    ZewnetrznyProcesor,
    przelew_z_ponawianiem,
)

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
    # materialy/sut_dokumentacja.pdf: p = 1.0 and random.Random(1) always fails.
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


class Zegar:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def _przelew(bank, cb, procesor):
    return cb.wywolaj(
        bank.przelew_zewnetrzny, A, DOCELOWY, KWOTA, procesor=procesor
    )


def test_circuit_breaker_otwiera_sie_i_nie_wola_procesora(bank):
    zegar = Zegar()
    cb = CircuitBreaker(prog=3, czas_otwarcia=30, zegar=zegar)
    saldo = bank.konta[A].saldo
    procesor = ZewnetrznyProcesor(
        prawdopodobienstwo_awarii=1.0, generator=random.Random(1)
    )

    for _ in range(3):
        with pytest.raises(ProcesorNiedostepny):
            _przelew(bank, cb, procesor)
    assert cb.stan == "otwarty"

    zegar.t = 29.9
    with pytest.raises(ObwodOtwarty):
        _przelew(bank, cb, procesor)
    assert procesor.licznik_wywolan == 3
    assert bank.konta[A].saldo == saldo


def test_circuit_breaker_polotwarty_porazka_otwiera_ponownie(bank):
    zegar = Zegar()
    cb = CircuitBreaker(prog=2, czas_otwarcia=30, zegar=zegar)
    procesor = ZewnetrznyProcesor(
        prawdopodobienstwo_awarii=1.0, generator=random.Random(1)
    )
    for _ in range(2):
        with pytest.raises(ProcesorNiedostepny):
            _przelew(bank, cb, procesor)

    zegar.t = 30
    assert cb.stan == "polotwarty"
    with pytest.raises(ProcesorNiedostepny) as blad:
        _przelew(bank, cb, procesor)
    assert not isinstance(blad.value, ObwodOtwarty)
    assert procesor.licznik_wywolan == 3
    assert cb.stan == "otwarty"

    zegar.t = 59
    with pytest.raises(ObwodOtwarty):
        _przelew(bank, cb, procesor)
    assert procesor.licznik_wywolan == 3


def test_circuit_breaker_polotwarty_sukces_zamyka(bank):
    zegar = Zegar()
    cb = CircuitBreaker(prog=2, czas_otwarcia=30, zegar=zegar)
    procesor = ZewnetrznyProcesor(
        prawdopodobienstwo_awarii=0.5,
        generator=KolejneLiczby([0.0, 0.0, 0.99, 0.0]),
    )
    for _ in range(2):
        with pytest.raises(ProcesorNiedostepny):
            _przelew(bank, cb, procesor)

    zegar.t = 30
    wynik = _przelew(bank, cb, procesor)
    assert wynik["status"] == "zaksiegowano"
    assert cb.stan == "zamkniety"
    assert cb.porazki == 0

    # After closing, a single failure does not reopen it (threshold 2).
    with pytest.raises(ProcesorNiedostepny):
        _przelew(bank, cb, procesor)
    assert cb.stan == "zamkniety"


def test_sukces_zeruje_licznik_kolejnych_porazek(bank):
    cb = CircuitBreaker(prog=2, czas_otwarcia=30, zegar=Zegar())
    procesor = ZewnetrznyProcesor(
        prawdopodobienstwo_awarii=0.5,
        generator=KolejneLiczby([0.0, 0.99, 0.0]),
    )
    with pytest.raises(ProcesorNiedostepny):
        _przelew(bank, cb, procesor)
    _przelew(bank, cb, procesor)
    with pytest.raises(ProcesorNiedostepny):
        _przelew(bank, cb, procesor)
    assert cb.stan == "zamkniety"

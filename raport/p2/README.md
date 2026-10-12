# P2 - testy strukturalne, 12.10.2026

## 1. Środowisko
Python 3.14.7, pytest 9.1.1, pytest-cov 7.1.0, coverage.py 7.16.2.
Instalacja w lokalnym `.venv`; wersje pytest i pytest-cov zapisano w `requirements-test.txt`.

```bash
uv venv .venv
uv pip install --python .venv/bin/python -r requirements-test.txt
```

Alternatywnie: `python3 -m venv .venv`, następnie `.venv/bin/python -m pip install -r requirements-test.txt`.

## 2. Wybór metod i przypadków
SUT: `zespol_A.py`, wariant A. Wybrano `wplac`, `wyplac`, `przelew`.
Początkowy zestaw (`-m baseline`) zawiera 6 przypadków: sukces i kwotę zero dla każdej metody.
Po analizie raportu zestaw uzupełniono o 25 przypadków (31 łącznie).

| Metoda | Przypadki przed | Przypadki po | Wynik po |
|---|---:|---:|---|
| wplac | 2 | 11 | 11 passed |
| wyplac | 2 | 11 | 7 passed, 4 xfailed |
| przelew | 2 | 9 | 9 passed |

Każdy test ma asercje: wynik i saldo, wpisy historii albo typ wyjątku i niezmienność stanu kont po odmowie.
Parametryzacja tworzy odrębne przypadki. Każdy przypadek otrzymuje świeży bank.
Logger działa w katalogu tymczasowym, dzięki czemu nie nadpisuje `awarie.jsonl` z P1.
Wpłata na zablokowane konto jest dozwolona zgodnie z dokumentacją, która ogranicza blokadę do operacji wychodzących.

## 3. Pomiar przed uzupełnieniem
```bash
.venv/bin/python -m pytest -m baseline --cov=zespol_A --cov-branch --cov-report=term-missing --cov-report=json:raport/p2/przed.json --cov-report=html:raport/p2/html_przed
```
Wynik: 6 passed, 25 deselected.

| Metoda | Instrukcje przed | Gałęzie przed | Instrukcje po | Gałęzie po |
|---|---:|---:|---:|---:|
| wplac | 8/9 = 88,89% | 3/4 = 75,00% | 9/9 = 100% | 4/4 = 100% |
| wyplac | 8/9 = 88,89% | 3/4 = 75,00% | 9/9 = 100% | 4/4 = 100% |
| przelew | 14/17 = 82,35% | 5/8 = 62,50% | 17/17 = 100% | 8/8 = 100% |
| Razem wybrane metody | 30/35 = 85,71% | 11/16 = 68,75% | 35/35 = 100% | 16/16 = 100% |
| Cały moduł | 96/161 = 59,63% | 16/54 = 29,63% | 104/161 = 64,60% | 23/54 = 42,59% |

Coverage.py mierzy wykonywalne linie jako przybliżenie pokrycia instrukcji. Wyniki metod obejmują ich ciała; kod dekoratora loggera jest w osobnym module.
Kolumna `Cover` w terminalu przy `--cov-branch` łączy linie i gałęzie: cały moduł ma przed 52,09%, po 59,07%. Nie jest to osobny procent instrukcji ani gałęzi.
Osobne wskaźniki odczytano z JSON. Suma jest ważona licznikami, a nie średnią procentów metod.

## 4. Znalezione braki
- `wplac`: linia 136, gałąź 135 → 136: nieliczbowa kwota.
- `wyplac`: linia 152, gałąź 151 → 152: zablokowane konto.
- `przelew`: linie 170, 178, 182; gałęzie 169 → 170, 177 → 178, 181 → 182: blokada źródła, brak środków, przekroczenie limitu systemowego.

Aby dotrzeć do limitu przelewu, saldo źródła ustawiono na 2 000 000 zł; w przeciwnym razie wcześniejsza kontrola salda zasłoniłaby tę gałąź.

## 5. Testy uzupełniające i ponowny pomiar
```bash
.venv/bin/python -m pytest --cov=zespol_A --cov-branch --cov-report=term-missing --cov-report=json:raport/p2/po.json --cov-report=html:raport/p2/html_po -rx
.venv/bin/python scripts/pokrycie_p2.py
```
Wynik: **27 passed, 4 xfailed**; w wybranych metodach brak niepokrytych linii i gałęzi.
Nie oznacza to, że SUT jest poprawny. `xfail(strict=True)` zachowuje prawidłowe oczekiwanie z dokumentacji, jawnie rejestruje znany defekt i zgłasza błąd XPASS, gdy test zacznie przechodzić po naprawie.

Potwierdzenie defektów bez `xfail`:
```bash
.venv/bin/python -m pytest --runxfail -k 'wyplata_brak_srodkow or wyplata_ponad_limit or wyplata_limit_laczny' -q
```
Wynik: **4 failed**, każde z powodu `DID NOT RAISE ValueError`.

| Defekt | Wejście | Oczekiwanie | Rzeczywiste zachowanie |
|---|---|---|---|
| P2-W1 | saldo 100 zł, wypłata 100,01 zł | ValueError, bez zmiany stanu | przyjęcie wypłaty, saldo -0,01 zł |
| P2-W2 | saldo 10 000 zł, wypłata 5000,01 zł | ValueError, bez zmiany stanu | przyjęcie wypłaty, saldo 4999,99 zł |
| P2-W2 | dzisiejsza wypłata 4900 zł, nowa 100,01 zł | odmowa: suma 5000,01 zł | przyjęcie wypłaty |
| P2-W2 | dzisiejszy przelew wychodzący 4900 zł, wypłata 100,01 zł | odmowa: suma 5000,01 zł | przyjęcie wypłaty |

To dwie przyczyny ujawnione czterema testami, potwierdzające problem wypłat opisany w P1. Nie naprawiano SUT w ramach ćwiczenia pokrycia.

## Świadomie pominięte fragmenty
Cały moduł pozostaje częściowo niepokryty. Pominięto procesor zewnętrzny (linie 41-52), negatywne ścieżki walidacji i tworzenia kont (86, 96, 99), odblokowanie (119-120), pomocnicze sumowanie wypłat (123-130), odsetki (194-207), historię w okresie (211-218), wyciąg miesięczny (222-233) i przelew zewnętrzny (246-263). Zakres zadania obejmuje trzy wybrane metody. Procesor i jego odporność należą do dalszego bloku P5.
Metody pomocniczej sumowania wypłat nie wywoływano bezpośrednio: testy kontraktu powinny sprawdzać, czy `wyplac` rzeczywiście egzekwuje limit, a aktualny kod jej nie używa. Bezpośredni test pomocnika mógłby ukryć problem integracji.
Pokrycie nie obejmuje analizy współbieżności ani wszystkich kombinacji warunków; nie zmierzono pokrycia warunków ani MC/DC.

## Odpowiedzi na pytania kontrolne
1. Pokrycie instrukcji mierzy wykonany kod, a gałęzi - obie ścieżki decyzji. Dla `if x > 0: y = 1` i `return y`, przy wcześniejszym `y = 0`, test `x=1` wykona wszystkie instrukcje, ale tylko jedną z dwóch gałęzi `if` (50% gałęzi tej decyzji). Potrzebny jest też `x=0`.
2. 100% pokrycia nie gwarantuje wykrycia usterek: nie dowodzi poprawności asercji, nie sprawdza wszystkich danych i nie wykrywa automatycznie brakującego kodu, np. walidacji salda w `wyplac`.
3. MC/DC wymaga wykazania niezależnego wpływu każdego warunku na decyzję. Dla `a and b`: pary `(True,True)`/`(False,True)` oraz `(True,True)`/`(True,False)` pokazują wpływ `a` i `b` na wynik logiczny. Przy krótkim spięciu trzeba odróżniać wartości wejściowe od faktycznie ocenionych warunków. PDF wskazuje oprogramowanie lotnicze i DO-178C jako kontekst stosowania.
4. Samo wywołanie zwiększa pokrycie. Test weryfikujący poprawność porównuje saldo, historię, wynik lub oczekiwany wyjątek z kontraktem i sprawdza brak zmian po odmowie.

Testy pozostają w repozytorium jako punkt wyjścia do testów mutacyjnych na kolejne zajęcia. JSON i HTML pokazują oddzielnie etap przed i po; uruchomienie obu poleceń odtwarza pomiary.

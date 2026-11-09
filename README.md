# Uruchomienie testów

## P5 — punkt 1: współbieżne wpłaty

Test `tests/test_p5.py::test_wplac_wspolbieznie_na_to_samo_konto` uruchamia
100 wątków, z których każdy wywołuje `wplac` dla konta A z kwotą `Decimal("10")`.
Bariera synchronizuje start wpłat, a zakończenie wszystkich zadań jest sprawdzane
przed asercjami. Wyjątki z wątków powodują niepowodzenie testu.

Oczekiwane saldo: **10 000 + 100 × 10 = 11 000**. Dodatkowo test sprawdza
liczbę i typ nowych wpisów historii oraz ich kwoty. Logger pozostaje włączony;
fixture `bank` izoluje ewentualne logi w katalogu tymczasowym.

```bash
uv run --with-requirements requirements-test.txt pytest tests/test_p5.py -v
```

Metoda `wplac` aktualizuje saldo bez blokady. Operacja `konto.saldo += kwota`
jest operacją odczytu, obliczenia i zapisu, więc może utracić aktualizację przy
niekorzystnym przeplocie wątków. Bariera nie wymusza takiego przeplotu wewnątrz
metody, dlatego poprawny wynik pojedynczego uruchomienia nie dowodzi jej
bezpieczeństwa współbieżnego. Nie zmieniono kodu SUT ani nie dodano blokady
w teście, która ukrywałaby ewentualny problem. Wielokrotne uruchomienia i pomiary
wydajności należą do kolejnych punktów zadania.

## P5 — punkt 2: wielokrotne uruchomienie

W `testy.log` zapisano wyniki 73 uruchomień testu: **72 zakończyły się
`PASSED`, a 1 — `FAILED`** (ostatnie ma status `PASSED`, bez końcowego
podsumowania pytest). We wszystkich poprawnie wykonanych próbach saldo
końcowe było zgodne z oczekiwaniem. Jedyna porażka wystąpiła przy 100 000
wątków: `RuntimeError: can't start new thread` oznacza wyczerpanie zasobów
lub limitu wątków środowiska, a nie wykrytą niespójność salda. Próby obejmowały
zmiany liczby wątków; log nie podaje jej dla udanych uruchomień. Nie wykryto
utraty aktualizacji, ale wyniki nie dowodzą braku błędów współbieżności.

## Wszystkie testy

Z katalogu głównego repozytorium, Python 3.14:

```bash
uv run --with-requirements requirements-test.txt pytest
```

To samo po instalacji pakietów z `requirements-test.txt` (`pytest`, `pytest-cov`, `pytest-gremlins`):

```bash
pip install -r requirements-test.txt
pytest
```

Testy P2 są w `tests/test_p2.py`. Logger zapisuje do katalogu tymczasowego.
Testy uzupełniające z P3 są w `tests/test_p3.py`.

Pomiar sprzed uzupełnienia testów (tylko nieistniejące konto):

```bash
pytest -m baseline --cov=zespol_A --cov-branch --cov-report=term-missing
```

Pełny zestaw z pokryciem instrukcji i gałęzi:

```bash
pytest --cov=zespol_A --cov-branch --cov-report=term-missing --cov-report=html
```

Zestawienie trzech metod (`wplac`, `wyplac`, `przelew`) z zapisanych pomiarów:

```bash
python3 scripts/pokrycie_p2.py
```

Dane są w `raport/p2/przed.json` i `raport/p2/po.json`. Raport HTML otwiera się w przeglądarce: `raport/p2/html_przed/index.html` oraz `raport/p2/html_po/index.html`.

Początkowy mutation score: **28 / 66 = 42,42%**.

## P3 — analiza pięciu przetrwałych mutantów

### 1. Wpłata — odrzucanie małych dodatnich kwot (linia 139)

- **Mutacja:** `kwota <= 0` → `kwota <= 1`.
- **Klasyfikacja:** brakujący przypadek testowy, nie equivalent mutant.
- **Uzasadnienie:** oryginał dopuszcza np. wpłatę `Decimal("0.01")`, natomiast mutant zgłasza `ValueError`. Wpłata jednego grosza jest poprawną operacją, a więc zmiana jest obserwowalna i merytorycznie istotna.
- **Dlaczego przetrwał:** testy sprawdzają odrzucenie zera oraz poprawną wpłatę `25.25`, ale nie poprawne kwoty z przedziału `(0, 1]`. Wywołania z kwotą `1` na nieistniejącym koncie kończą się wcześniej, podczas pobierania konta.
- **Brakujący test:** wpłacić `0.01` na aktywne konto A; sprawdzić zwrócone i zapisane saldo `10000.01` oraz wpis `wplata` na `0.01` w historii. Mutant zamiast tego zgłosi wyjątek.

### 2. Wypłata — odrzucanie małych dodatnich kwot (linia 155)

- **Mutacja:** `kwota <= 0` → `kwota <= 1`.
- **Klasyfikacja:** brakujący przypadek testowy, nie equivalent mutant.
- **Uzasadnienie:** wypłata `Decimal("0.01")` z aktywnego konta z wystarczającym saldem przechodzi w oryginale, ale zostaje odrzucona przez mutanta.
- **Dlaczego przetrwał:** poprawna wypłata w testach wynosi `25.25`. Przypadek wypłaty `1` dotyczy konta zablokowanego, więc kończy się przed sprawdzeniem kwoty. Test zera nie odróżnia obu warunków.
- **Brakujący test:** wypłacić `0.01` z aktywnego konta A; sprawdzić zwrócone i zapisane saldo `9999.99` oraz wpis `wyplata` na `0.01`. Mutant zgłosi `ValueError`.

### 3. Przelew — odrzucanie małych dodatnich kwot (linia 174)

- **Mutacja:** `kwota <= 0` → `kwota <= 1`.
- **Klasyfikacja:** brakujący przypadek testowy, nie equivalent mutant.
- **Uzasadnienie:** poprawny przelew jednego grosza między istniejącymi aktywnymi kontami jest możliwy w oryginale, natomiast mutant go odrzuca.
- **Dlaczego przetrwał:** poprawny przelew w testach wynosi `25.25`; przelewy `1` występują w scenariuszach blokady lub braku konta, które kończą się przed walidacją kwoty. Zero jest odrzucane przez obie wersje.
- **Brakujący test:** przelać `0.01` z A do B; sprawdzić zwrócone saldo A `9999.99`, salda obu kont (`9999.99` i `200.01`) oraz oba wpisy historii: `przelew_wychodzacy` i `przelew_przychodzacy`. Mutant zgłosi wyjątek zamiast wykonać operację.

### 4. Przelew — odrzucanie kwoty równej limitowi (linia 181)

- **Mutacja:** `kwota > Decimal("1000000")` → `kwota >= Decimal("1000000")`.
- **Klasyfikacja:** brakujący przypadek testowy, nie equivalent mutant.
- **Uzasadnienie:** oryginalny warunek odrzuca dopiero przekroczenie limitu, a mutant odrzuca również dokładnie `1000000`. Przy wystarczającym saldzie daje to różny wynik operacji.
- **Dlaczego przetrwał:** `test_przelew_limit_systemowy` sprawdza kwotę `1000000.01`, odrzucaną w obu wersjach; poprawny przelew `25.25` także ich nie rozróżnia. Brakuje testu dokładnej granicy.
- **Brakujący test:** ustawić saldo A na `1000001`, następnie przelać `1000000` do B. Oczekiwać powodzenia, zwróconego salda A `1`, salda B `1000200` i poprawnych wpisów historii. Saldo początkowe większe od kwoty pozwala oddzielić granicę limitu od granicy dostępnych środków. Mutant zgłosi `ValueError` o przekroczeniu limitu.

### 5. Tworzenie konta — brak zwracanego obiektu (linia 104)

- **Mutacja:** `return konto` → `return` (wynik `None`).
- **Klasyfikacja:** brakujący przypadek testowy / brakująca asercja, nie equivalent mutant.
- **Uzasadnienie:** konto nadal trafia do `self.konta`, ale wywołujący otrzymuje `None` zamiast obiektu `Konto`. Zmienia się publiczny wynik metody, więc mutant nie jest równoważny.
- **Dlaczego przetrwał:** fixture `bank` w `tests/conftest.py` tworzy konta, lecz ignoruje wartości zwracane przez `utworz_konto`. Późniejsze testy korzystają z `bank.konta`, więc nie wykrywają zmiany wyniku tworzenia konta.
- **Brakujący test:** utworzyć konto z poprawnym, nieużywanym numerem i zachować wynik. Sprawdzić `wynik is bank.konta[numer]`, numer, właściciela, saldo początkowe, status `aktywne` i pustą historię. Mutant zwróci `None`, więc asercja tożsamości nie przejdzie.

### Podsumowanie

Wśród tych pięciu przeanalizowanych mutantów: **0 equivalent, 5 brakujących przypadków testowych lub asercji**. Dla każdego wskazano poprawny scenariusz, w którym wynik mutanta różni się od oryginału.

### Dopisane testy i ponowne uruchomienie

Zgodnie z `P3 1.pdf` dodano pięć przypadków w `tests/test_p3.py`, bez zmian w kodzie SUT i dotychczasowych testach P2:

| Test                                      | Sprawdzany scenariusz                                             | Mutant z analizy                |
| ----------------------------------------- | ----------------------------------------------------------------- | ------------------------------- |
| `test_operacja_na_jeden_grosz[wplac-…]`   | Wpłata `0.01`, wynik, zapisane saldo i historia                   | nr 1: `kwota <= 1`              |
| `test_operacja_na_jeden_grosz[wyplac-…]`  | Wypłata `0.01`, wynik, zapisane saldo i historia                  | nr 2: `kwota <= 1`              |
| `test_operacja_na_jeden_grosz[przelew-…]` | Przelew `0.01`, wynik, oba salda i obie historie                  | nr 3: `kwota <= 1`              |
| `test_przelew_rowny_limitowi_systemowemu` | Przelew `1000000` przy saldzie `1000001`, wynik i księgowania     | nr 4: `>` → `>=`                |
| `test_utworz_konto_zwraca_zapisane_konto` | Tożsamość zwróconego i zapisanego konta oraz jego dane początkowe | nr 5: `return konto` → `return` |

Odtworzenie pomiaru przed rozszerzeniem testów:

```bash
uv run --with-requirements requirements-test.txt pytest --gremlins --gremlin-targets=zespol_A.py --gremlin-report=console,html,json --gremlins-html-dir=raport/p3/przed tests/test_p2.py
```

Pomiar po rozszerzeniu testów:

```bash
uv run --with-requirements requirements-test.txt pytest --gremlins --gremlin-targets=zespol_A.py --gremlin-report=console,html,json --gremlins-html-dir=raport/p3/po tests/test_p2.py tests/test_p3.py
```

W obu pomiarach mutowany jest cały moduł `zespol_A.py`, a nie tylko trzy metody operacji pieniężnych. Użyto Pythona 3.14.8, pytest 9.1.1 i pytest-gremlins 1.12.2, bez cache analizy przyrostowej.

Wyniki ponownej analizy:

| Pomiar           | Wszyscy mutanci | Zabici | Przetrwali | Mutation score |
| ---------------- | --------------: | -----: | ---------: | -------------: |
| Przed — tylko P2 |              66 |     28 |         38 |     **42,42%** |
| Po — P2 + P3     |              66 |     33 |         33 |     **50,00%** |

Wzrost wynosi **7,58 punktu procentowego**. Oba przebiegi zakończyły się bez timeoutów i błędów wykonania mutantów. Porównanie raportów JSON potwierdza zabicie dokładnie wszystkich pięciu opisanych mutantów: `g017` (linia 104), `g026` (139), `g032` (155), `g038` (174), `g041` (181); pełny prefiks identyfikatorów to `zespol_A_091d_`. Każdy zmienił status z `survived` na `zapped`.

### Wnioski

Pomiar `pytest --cov=zespol_A --cov-branch --cov-report=term-missing` przed i po rozszerzeniu pokazuje identyczne pokrycie całego modułu: **59%** (161 instrukcji, 57 niepokrytych, 54 gałęzie, 3 częściowo pokryte). Nowe testy nie wykonują nowych ścieżek, ale sprawdzają wcześniej pominięte granice kwot oraz wynik tworzenia konta. Testy mutacyjne ujawniły więc luki w danych testowych i asercjach niewidoczne w samym pokryciu kodu.

Klasyfikacja **0 equivalent** dotyczy wyłącznie pięciu ręcznie przeanalizowanych mutantów. Nie oznacza, że wszyscy pozostali przetrwali są równoważni; część dotyczy metod spoza obecnego zestawu testów. Nie wyłączano ich z mianownika mutation score.

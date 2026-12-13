# Uruchomienie testów

## Zaliczenie (P9)

- Sprawozdanie końcowe: [`raport/sprawozdanie_koncowe.pdf`](raport/sprawozdanie_koncowe.pdf),
  źródło `raport/sprawozdanie_koncowe.tex`.
- Prezentacja: [`raport/prezentacja.pdf`](raport/prezentacja.pdf), źródło
  `raport/prezentacja.tex` (`\pelnafalse` skraca ją o slajdy opcjonalne).
- P8: model Goel-Okumoto (`scripts/dopasowanie_p8.py`, wyniki w `raport/p8/`),
  retry i circuit breaker w `zespol_A.py`, testy `tests/test_p8.py`.
- Demonstracja wzorców odporności: `python3 scripts/demo_p8.py`.
- Cały zestaw: `pytest --cov=zespol_A --cov-branch` daje 62 passed, 5 xfailed.

## Projekt 6, punkt 1: metryki analizy statycznej

Wyniki dla `zespol_A.py` (16 listopada 2026 r., Radon 6.0.1),
bez uruchamiania ani modyfikowania kodu SUT:

| Metoda                                 | Złożoność cyklomatyczna |
| -------------------------------------- | ----------------------: |
| `ZewnetrznyProcesor.__init__`          |                       2 |
| `ZewnetrznyProcesor.wyslij_przelew`    |                       3 |
| `Konto.__init__`                       |                       1 |
| `Konto.dodaj_wpis`                     |                       2 |
| `BankSystem.__init__`                  |                       1 |
| `BankSystem._numer_poprawny`           |                       5 |
| `BankSystem.utworz_konto`              |                       3 |
| `BankSystem._pobierz_konto`            |                       2 |
| `BankSystem.zablokuj_konto`            |                       1 |
| `BankSystem.odblokuj_konto`            |                       1 |
| `BankSystem._suma_dzisiejszych_wyplat` |                       4 |
| `BankSystem.wplac`                     |                       3 |
| `BankSystem.wyplac`                    |                       3 |
| `BankSystem.przelew`                   |                       5 |
| `BankSystem.nalicz_odsetki`            |                       2 |
| `BankSystem.historia_w_okresie`        |                       3 |
| `BankSystem.wyciag_miesieczny`         |                       6 |
| `BankSystem.przelew_zewnetrzny`        |                       5 |

**Indeks utrzymywalności całego pliku (MI): 42,55/100, kategoria A Radona.**
Wszystkie metody mieszczą się w przedziale 1–10, ale niska złożoność nie dowodzi braku usterek.

Odtworzenie pomiaru:

```bash
uv tool run --from radon==6.0.1 radon cc zespol_A.py -s -a
uv tool run --from radon==6.0.1 radon mi zespol_A.py -s
```

## Projekt 6, punkt 2: metody o najwyższej złożoności

Na podstawie pomiaru Radon 6.0.1 i odczytu `zespol_A.py`:

| Metoda `BankSystem`  |  CC | Co konkretnie podnosi złożoność                                                                                                                          |
| -------------------- | --: | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `wyciag_miesieczny`  |   6 | Pętla po historii, `if` filtrujący rok i miesiąc z operatorem `and` oraz zagnieżdżone `if`/`elif` rozróżniające wpływy i wypływy: łącznie 5 decyzji + 1. |
| `_numer_poprawny`    |   5 | Jeden `if` z dwoma operatorami `or` (typ, długość, cyfry) oraz iteracja w wyrażeniu listowym konwertującym cyfry: 4 decyzje + 1.                         |
| `przelew`            |   5 | Cztery warunki `if`: blokada konta źródłowego, niedodatnia kwota, brak środków i przekroczenie limitu 1 000 000: 4 decyzje + 1.                          |
| `przelew_zewnetrzny` |   5 | Trzy warunki `if`: blokada konta źródłowego, niedodatnia kwota i brak środków, dodatkowo `or` przy wyborze procesora: 4 decyzje + 1.                     |

Najbardziej złożony jest `wyciag_miesieczny`: łączy filtrowanie historii
z klasyfikacją operacji wewnątrz pętli. Zagnieżdżenie utrudnia czytanie,
ale nie daje osobnych punktów CC poza policzonymi decyzjami. Wszystkie te
metody pozostają w przedziale 1–10.

## P5: aktualizacja wspólnego raportu

Raport zgodny z `materialy/P5.pdf`: [`raport/raport.pdf`](raport/raport.pdf),
źródło: `raport/raport.tex`. Nowe wyniki z 9 listopada 2026 r.:

- Kontrolowana seria: **20/20 prób współbieżności przeszło**, po 100 wątków.
- 10 000 sekwencyjnych wpłat: **0,034743 s**.
- Porównanie 10 000 wpłat, mediany 5 prób: sekwencyjnie **0,023891 s**
  i **418 571,73 op./s**, a 8 wątków: **0,192346 s** i **51 989,59 op./s**.
- Nie wykryto niespójności salda, a wielowątkowość nie przyspieszyła wpłat.

Odtworzenie: `python3 scripts/pomiary_p5.py`. Skrypt uruchamia tymczasową
kopię testu ze 100 wątkami i 20 powtórzeniami, bez zmiany testów źródłowych
ani SUT. Pozostałe dwa testy kopiuje bez zmian. Pełny zapis pomiarów,
SHA256 źródłowego testu i wyniki JUnit: `raport/p5/pomiary.txt`
i `raport/p5/pomiary.xml`. Kolejne uruchomienie nadpisuje te wyniki.
Wyniki historyczne poniżej dotyczą innych uruchomień, a `testy.log`
także innej wersji Pythona (3.12.15), więc nie łączymy ich w jedną serię.

## P5, punkt 1: współbieżne wpłaty

Test `tests/test_p5.py::test_wplac_wspolbieznie_na_to_samo_konto` uruchamia
100 wątków, z których każdy wywołuje `wplac` dla konta A
z kwotą `Decimal("10")`, tak jak w pomiarze raportowym. Wcześniejsza wersja
z 10 000 wątków przekraczała limit wątków runnera CI (`RuntimeError: can't
start new thread`), zob. sekcję P7.
Bariera synchronizuje start wpłat, a zakończenie wszystkich zadań jest sprawdzane
przed asercjami. Wyjątki z wątków powodują niepowodzenie testu.

Oczekiwane saldo bieżącego testu: **10 000 + 100 × 10 = 11 000**.
Dodatkowo test sprawdza
liczbę i typ nowych wpisów historii oraz ich kwoty. Logger pozostaje włączony,
a fixture `bank` izoluje ewentualne logi w katalogu tymczasowym.

```bash
uv run --with-requirements requirements-test.txt pytest tests/test_p5.py -v
```

Metoda `wplac` aktualizuje saldo bez blokady. Operacja `konto.saldo += kwota`
jest operacją odczytu, obliczenia i zapisu, więc może utracić aktualizację przy
niekorzystnym przeplocie wątków. Bariera nie wymusza takiego przeplotu wewnątrz
metody, dlatego poprawny wynik pojedynczego uruchomienia nie dowodzi jej
bezpieczeństwa współbieżnego. Nie zmieniono kodu SUT ani nie dodano blokady
w teście, która ukrywałaby ewentualny problem. Wielokrotne uruchomienia i pomiary
wydajności opisano w kolejnych punktach oraz w aktualizacji raportu powyżej.

## P5, punkt 2: wielokrotne uruchomienie

W `testy.log` zapisano wyniki 73 uruchomień testu: **72 zakończyły się
`PASSED`, a 1 `FAILED`** (ostatnie ma status `PASSED`, bez końcowego
podsumowania pytest). We wszystkich poprawnie wykonanych próbach saldo
końcowe było zgodne z oczekiwaniem. Jedyna porażka wystąpiła przy 100 000
wątków: `RuntimeError: can't start new thread` oznacza wyczerpanie zasobów
lub limitu wątków środowiska, a nie wykrytą niespójność salda. Próby obejmowały
zmiany liczby wątków, ale log nie podaje jej dla udanych uruchomień. Nie wykryto
utraty aktualizacji, ale wyniki nie dowodzą braku błędów współbieżności.

## P5, punkt 3: test obciążeniowy

Test `tests/test_p5.py::test_wplac_obciazenie_10000_operacji` wykonuje
**10 000 sekwencyjnych wpłat** po `Decimal("10")` na konto A. Czas mierzy
`time.perf_counter()` bezpośrednio przed pętlą i po niej. Pomiar obejmuje
wywołania metody `wplac` wraz z dekoratorem loggera, aktualizacją salda
i dodawaniem historii. Tworzenie banku i kont, asercje oraz wypisanie wyniku
są poza pomiarem. Logger pozostaje włączony, a poprawne wpłaty nie zapisują
awarii do pliku.

Test sprawdza saldo **10 000 + 10 000 × 10 = 110 000**, liczbę nowych
wpisów historii oraz ich typ i kwotę. Nie narzuca limitu czasu, ponieważ
zadanie wymaga pomiaru, a nie spełnienia określonego progu wydajności.

Uruchomienie samego punktu 3 z widocznym wynikiem (`-s` wyłącza przechwytywanie
komunikatów przez pytest):

```bash
uv run --with-requirements requirements-test.txt pytest tests/test_p5.py::test_wplac_obciazenie_10000_operacji -v -s
```

Przy zainstalowanych zależnościach można użyć `python3 -m pytest` zamiast
`uv run --with-requirements requirements-test.txt pytest`.

Pomiar kontrolny z 9 listopada 2026 r. (Linux, Python 3.14.8, pytest 9.1.1):
**0,051550 s (51,550 ms)** dla 10 000 wpłat. Test zakończył się `PASSED`,
saldo wyniosło `110000`, a historia zawierała 10 000 poprawnych wpłat.
Uzyskano go poleceniem:

```bash
.venv/bin/python -m pytest tests/test_p5.py::test_wplac_obciazenie_10000_operacji -v -s
```

Czas wypisany przez test dotyczy samej pętli operacji. Czas w końcowym
podsumowaniu pytest obejmuje również narzut uruchomienia testu i ma inny
zakres. Wynik zależy od środowiska i jego aktualnego obciążenia, a pojedynczy
pomiar nie określa maksymalnej wydajności systemu.

## P5, punkt 4: porównanie wykonania sekwencyjnego i wielowątkowego

Test `tests/test_p5.py::test_wplac_porownanie_sekwencyjnie_i_wielowatkowo`
porównuje **10 000 wpłat po `Decimal("10")`** wykonanych sekwencyjnie
i przez `ThreadPoolExecutor(max_workers=8)`. Każda wpłata jest osobnym
zadaniem puli, a liczba wątków jest ograniczona do 8.

Wykonywanych jest pięć prób każdego wariantu, z naprzemienną kolejnością.
Każdy pomiar korzysta z nowego banku i konta o saldzie `10000` oraz pustej
historii. Przygotowanie konta, asercje i wypisywanie wyników są poza pomiarem
`perf_counter()`. Wariant wielowątkowy obejmuje utworzenie puli, zlecenie
10 000 zadań, odebranie wyników oraz zamknięcie puli. Wyjątki z wątków
są przekazywane do testu przez `Future.result()`.

Uruchomienie:

```bash
.venv/bin/python -m pytest tests/test_p5.py::test_wplac_porownanie_sekwencyjnie_i_wielowatkowo -v -s
```

Wyniki pomiaru z 9 listopada 2026 r. (Linux, Python 3.14.8 z włączonym GIL,
pytest 9.1.1):

| Próba       | Sekwencyjnie [s] | Wielowątkowo, 8 wątków [s] |
| ----------- | ---------------: | -------------------------: |
| 1           |         0,047562 |                   0,164263 |
| 2           |         0,026527 |                   0,180133 |
| 3           |         0,023625 |                   0,158315 |
| 4           |         0,038357 |                   0,191505 |
| 5           |         0,034041 |                   0,160227 |
| **Mediana** |     **0,034041** |               **0,164263** |

Stosunek median `czas_wielowątkowy / czas_sekwencyjny` wyniósł **4,83**:
w tym pomiarze wariant wielowątkowy trwał około 4,83 razy dłużej.
Test zakończył się `PASSED`. W każdym z dziesięciu pomiarów saldo wyniosło
`110000`, a historia zawierała 10 000 wpisów o prawidłowym typie i kwocie.

Wniosek: zastosowanie 8 wątków w tym wariancie nie przyspieszyło wpłat.
Prawdopodobnym wyjaśnieniem jest narzut obsługi wielu krótkich zadań przez
pulę, choć sam pomiar nie rozdziela kosztów poszczególnych mechanizmów.
Wynik dotyczy podanej konfiguracji i zakresu pomiaru, a kolejne uruchomienia
mogą dać inne czasy. Test nie wymaga, aby którykolwiek wariant był szybszy.
Poprawne salda w tych próbach nie dowodzą bezpieczeństwa współbieżnego
metody `wplac`, która nadal nie ma blokady.

## P5, punkt 5: przepustowość obu wariantów

Test porównawczy z punktu 4 oblicza teraz również przepustowość:

```text
przepustowość [operacji/s] = liczba wykonanych operacji / czas wykonania [s]
```

Jedna operacja oznacza jedną wpłatę. Dla każdej próby test dzieli 10 000
przez zmierzony czas, zachowując pełną precyzję obliczeń, a dopiero wynik
wyświetla z dwoma miejscami po przecinku. Podsumowanie podaje medianę
przepustowości z pięciu prób osobno dla każdego wariantu.
Pomiar wielowątkowy obejmuje także obsługę puli i zadań, zgodnie z punktem 4.

Uruchomienie pomiaru czasu i przepustowości:

```bash
.venv/bin/python -m pytest tests/test_p5.py::test_wplac_porownanie_sekwencyjnie_i_wielowatkowo -v -s
```

Nowy pomiar z 9 listopada 2026 r. (Linux, Python 3.14.8, pytest 9.1.1,
10 000 wpłat w każdej próbie):

| Wariant                | Mediana czasu [s] | Mediana przepustowości [operacji/s] |
| ---------------------- | ----------------: | ----------------------------------: |
| Sekwencyjnie           |          0,030119 |                          332 020,68 |
| Wielowątkowo, 8 wątków |          0,189752 |                           52 700,30 |

W tym pomiarze wariant sekwencyjny miał około **6,30 razy większą
przepustowość**. Są to wyniki nowego uruchomienia, dlatego czasy różnią się
od zapisanych w punkcie 4. Test zakończył się `PASSED`. We wszystkich
dziesięciu pomiarach saldo wyniosło `110000`, a historia zawierała
10 000 poprawnych wpłat. Wyniki zależą od konfiguracji i obciążenia
środowiska i nie określają maksymalnej przepustowości systemu.

## P7: pipeline CI (GitHub Actions)

Konfiguracja: [`.github/workflows/testy.yml`](.github/workflows/testy.yml).
Pipeline uruchamia się przy każdym `push` i `pull_request`. Kroki, w kolejności:

1. `actions/checkout@v4`: pobranie kodu repozytorium.
2. `actions/setup-python@v5`: instalacja Pythona 3.14.
3. `pip install -r requirements-test.txt`: `pytest`, `pytest-cov`, `pytest-gremlins`.
4. `pytest --cov=zespol_A --cov-branch --cov-report=term-missing`: wszystkie testy
   z `tests/` (P2, P3, P4, P5) z pomiarem pokrycia instrukcji i gałęzi.

Krok z testami nie przechwytuje kodu wyjścia, więc niezaliczony test kończy
pipeline na czerwono. Oczekiwane niepowodzenia (`xfail(strict=True)`) nie psują
wyniku, ale nieoczekiwane przejście takiego testu już tak.

Weryfikacja:

- `de2440d`: dodanie pipeline'u: przebieg czerwony. Lokalnie wszystko
  przechodziło, ale na runnerze `test_wplac_wspolbieznie_na_to_samo_konto`
  padał z `RuntimeError: can't start new thread` (10 000 wątków przekracza
  limit maszyny CI). Pipeline od razu wykrył problem zależny od środowiska.
- `c7ef185`: celowo zmieniona oczekiwana wartość w `test_poprawna_operacja`
  (`10025.25` → `10025.26`): przebieg czerwony,
  `FAILED tests/test_p2.py::test_poprawna_operacja[wplac-wplata]`.
- `16d8682`, `4abdcac`: przywrócenie poprawnej wartości i dokumentacja:
  nadal czerwone z powodu testu P5.
- `4d38a48`: test P5 na 100 wątkach (jak w pomiarze raportowym): przebieg
  zielony (53 passed, 5 xfailed).
- `dc5ff7c`: ponownie zepsuta ta sama asercja: przebieg czerwony,
  tylko 1 failed (`test_poprawna_operacja[wplac-wplata]`).
- `ac81978`: przywrócenie poprawnej wartości: przebieg zielony.

![Przebiegi #5–#8 w GitHub Actions](raport/p7/przebiegi_ci.png)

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

## P3: analiza pięciu przetrwałych mutantów

### 1. Wpłata: odrzucanie małych dodatnich kwot (linia 139)

- **Mutacja:** `kwota <= 0` → `kwota <= 1`.
- **Klasyfikacja:** brakujący przypadek testowy, nie equivalent mutant.
- **Uzasadnienie:** oryginał dopuszcza np. wpłatę `Decimal("0.01")`, natomiast mutant zgłasza `ValueError`. Wpłata jednego grosza jest poprawną operacją, a więc zmiana jest obserwowalna i merytorycznie istotna.
- **Dlaczego przetrwał:** testy sprawdzają odrzucenie zera oraz poprawną wpłatę `25.25`, ale nie poprawne kwoty z przedziału `(0, 1]`. Wywołania z kwotą `1` na nieistniejącym koncie kończą się wcześniej, podczas pobierania konta.
- **Brakujący test:** wpłacić `0.01` na aktywne konto A i sprawdzić zwrócone i zapisane saldo `10000.01` oraz wpis `wplata` na `0.01` w historii. Mutant zamiast tego zgłosi wyjątek.

### 2. Wypłata: odrzucanie małych dodatnich kwot (linia 155)

- **Mutacja:** `kwota <= 0` → `kwota <= 1`.
- **Klasyfikacja:** brakujący przypadek testowy, nie equivalent mutant.
- **Uzasadnienie:** wypłata `Decimal("0.01")` z aktywnego konta z wystarczającym saldem przechodzi w oryginale, ale zostaje odrzucona przez mutanta.
- **Dlaczego przetrwał:** poprawna wypłata w testach wynosi `25.25`. Przypadek wypłaty `1` dotyczy konta zablokowanego, więc kończy się przed sprawdzeniem kwoty. Test zera nie odróżnia obu warunków.
- **Brakujący test:** wypłacić `0.01` z aktywnego konta A i sprawdzić zwrócone i zapisane saldo `9999.99` oraz wpis `wyplata` na `0.01`. Mutant zgłosi `ValueError`.

### 3. Przelew: odrzucanie małych dodatnich kwot (linia 174)

- **Mutacja:** `kwota <= 0` → `kwota <= 1`.
- **Klasyfikacja:** brakujący przypadek testowy, nie equivalent mutant.
- **Uzasadnienie:** poprawny przelew jednego grosza między istniejącymi aktywnymi kontami jest możliwy w oryginale, natomiast mutant go odrzuca.
- **Dlaczego przetrwał:** poprawny przelew w testach wynosi `25.25`, a przelewy `1` występują w scenariuszach blokady lub braku konta, które kończą się przed walidacją kwoty. Zero jest odrzucane przez obie wersje.
- **Brakujący test:** przelać `0.01` z A do B i sprawdzić zwrócone saldo A `9999.99`, salda obu kont (`9999.99` i `200.01`) oraz oba wpisy historii: `przelew_wychodzacy` i `przelew_przychodzacy`. Mutant zgłosi wyjątek zamiast wykonać operację.

### 4. Przelew: odrzucanie kwoty równej limitowi (linia 181)

- **Mutacja:** `kwota > Decimal("1000000")` → `kwota >= Decimal("1000000")`.
- **Klasyfikacja:** brakujący przypadek testowy, nie equivalent mutant.
- **Uzasadnienie:** oryginalny warunek odrzuca dopiero przekroczenie limitu, a mutant odrzuca również dokładnie `1000000`. Przy wystarczającym saldzie daje to różny wynik operacji.
- **Dlaczego przetrwał:** `test_przelew_limit_systemowy` sprawdza kwotę `1000000.01`, odrzucaną w obu wersjach, a poprawny przelew `25.25` także ich nie rozróżnia. Brakuje testu dokładnej granicy.
- **Brakujący test:** ustawić saldo A na `1000001`, następnie przelać `1000000` do B. Oczekiwać powodzenia, zwróconego salda A `1`, salda B `1000200` i poprawnych wpisów historii. Saldo początkowe większe od kwoty pozwala oddzielić granicę limitu od granicy dostępnych środków. Mutant zgłosi `ValueError` o przekroczeniu limitu.

### 5. Tworzenie konta: brak zwracanego obiektu (linia 104)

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
| Przed (tylko P2) |              66 |     28 |         38 |     **42,42%** |
| Po (P2 + P3)     |              66 |     33 |         33 |     **50,00%** |

Wzrost wynosi **7,58 punktu procentowego**. Oba przebiegi zakończyły się bez timeoutów i błędów wykonania mutantów. Porównanie raportów JSON potwierdza zabicie dokładnie wszystkich pięciu opisanych mutantów: `g017` (linia 104), `g026` (139), `g032` (155), `g038` (174), `g041` (181). Pełny prefiks identyfikatorów to `zespol_A_091d_`. Każdy zmienił status z `survived` na `zapped`.

### Wnioski

Pomiar `pytest --cov=zespol_A --cov-branch --cov-report=term-missing` przed i po rozszerzeniu pokazuje identyczne pokrycie całego modułu: **59%** (161 instrukcji, 57 niepokrytych, 54 gałęzie, 3 częściowo pokryte). Nowe testy nie wykonują nowych ścieżek, ale sprawdzają wcześniej pominięte granice kwot oraz wynik tworzenia konta. Testy mutacyjne ujawniły więc luki w danych testowych i asercjach niewidoczne w samym pokryciu kodu.

Klasyfikacja **0 equivalent** dotyczy wyłącznie pięciu ręcznie przeanalizowanych mutantów. Nie oznacza, że wszyscy pozostali przetrwali są równoważni. Część dotyczy metod spoza obecnego zestawu testów. Nie wyłączano ich z mianownika mutation score.

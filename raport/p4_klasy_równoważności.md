# P4 — punkty 2–6: klasy równoważności i testy funkcjonalne

## Zakres i podstawa analizy

Wybrane metody: `utworz_konto`, `zablokuj_konto`, `odblokuj_konto`.

Klasa równoważności grupuje dane, dla których dokumentacja przewiduje analogiczne zachowanie. Oprócz wartości parametrów uwzględniono stan systemu: istnienie konta i jego status. Ten sam numer może bowiem prowadzić do różnych wyników w zależności od tego stanu.

## 1. `utworz_konto(numer, wlasciciel, saldo_poczatkowe=0)`

Metoda tworzy konto i zwraca obiekt `Konto`. Numer musi być ciągiem 10 cyfr, a jego ostatnia cyfra musi być równa sumie pierwszych dziewięciu cyfr modulo 10. Nie można utworzyć drugiego konta z tym samym numerem.

### 1.1. Parametr `numer`

Przy analizowaniu tego parametru przyjmujemy `wlasciciel="Jan Kowalski"` i `saldo_poczatkowe=1000`.

| ID    | Klasa równoważności                                                       | Rodzaj                 | Reprezentant i stan początkowy            | Oczekiwany wynik                                               |
| ----- | ------------------------------------------------------------------------- | ---------------------- | ----------------------------------------- | -------------------------------------------------------------- |
| UK-N1 | Ciąg 10 cyfr z poprawną cyfrą kontrolną; konto o tym numerze nie istnieje | Poprawna               | `"1234567895"`, numer nieużywany          | Utworzenie konta i zwrócenie obiektu `Konto` o podanym numerze |
| UK-N2 | Ciąg 10 cyfr z poprawną cyfrą kontrolną; konto o tym numerze już istnieje | Niepoprawna — duplikat | `"1234567895"`, konto wcześniej utworzone | `ValueError`                                                   |
| UK-N3 | Ciąg znaków krótszy niż 10 znaków                                         | Niepoprawna            | `"12345"`                                 | `ValueError`                                                   |
| UK-N4 | Ciąg znaków dłuższy niż 10 znaków                                         | Niepoprawna            | `"123456789012"`                          | `ValueError`                                                   |
| UK-N5 | Ciąg dokładnie 10 znaków zawierający znak inny niż cyfra                  | Niepoprawna            | `"12345A7895"`                            | `ValueError`                                                   |
| UK-N6 | Ciąg dokładnie 10 cyfr z błędną cyfrą kontrolną                           | Niepoprawna            | `"1234567890"`, numer nieużywany          | `ValueError`                                                   |

Klasy są rozłączne: dla długości różnej od 10 nie analizujemy dodatkowo zawartości ani cyfry kontrolnej; poprawność cyfry kontrolnej rozpatrujemy wyłącznie dla ciągów 10 cyfr. W klasach UK-N1 i UK-N2 numer `"1234567895"` jest poprawny, ponieważ suma pierwszych dziewięciu cyfr wynosi 45, a `45 mod 10 = 5`.

### 1.2. Parametr `wlasciciel`

Przyjmujemy poprawny, nieużywany numer `"1234567895"` i saldo początkowe `1000`.

| ID    | Klasa równoważności                            | Rodzaj                                       | Reprezentant   | Oczekiwany wynik                                                                       |
| ----- | ---------------------------------------------- | -------------------------------------------- | -------------- | -------------------------------------------------------------------------------------- |
| UK-W1 | Wartość typu `str` — dowolna nazwa właściciela | Poprawna według zadeklarowanego typu i opisu | `"Anna Nowak"` | Utworzenie konta, zwrócenie `Konto` i zapisanie podanej nazwy w atrybucie `wlasciciel` |

Dokumentacja nie określa minimalnej ani maksymalnej długości nazwy, dozwolonego alfabetu ani zakazu pustego ciągu lub samych spacji. Nie ma zatem podstaw do ustanowienia dla nich osobnych klas z oczekiwanym `ValueError`. Pusty ciąg `""`, nazwa `"Łukasz Żółć"` czy nazwa firmy mogą służyć jako dodatkowe dane sprawdzające szeroko rozumiane „dowolna nazwa”; ewentualne ograniczenia wymagają doprecyzowania specyfikacji.

### 1.3. Parametr `saldo_poczatkowe`

Przyjmujemy poprawny, nieużywany numer `"1234567895"` i `wlasciciel="Jan Kowalski"`.

| ID    | Klasa równoważności                           | Rodzaj                          | Reprezentant | Oczekiwany wynik                                                                                             |
| ----- | --------------------------------------------- | ------------------------------- | ------------ | ------------------------------------------------------------------------------------------------------------ |
| UK-S1 | Wartość liczbowa określająca saldo początkowe | Poprawna według opisu parametru | `1000`       | Utworzenie konta i zwrócenie `Konto` z saldem odpowiadającym podanej wartości, przechowywanym jako `Decimal` |

Pominięcie argumentu jest udokumentowanym wariantem wywołania: powinno dać saldo `Decimal("0")`. Nie jest osobną klasą wartości parametru, ponieważ odpowiada użyciu wartości domyślnej `0`.

Opis metody nie ustanawia dolnego ani górnego limitu salda początkowego. Nie dzielimy więc liczb na ujemne, zero i dodatnie jako klasy o różnych oczekiwanych wynikach. W szczególności nie zakładamy odrzucenia ujemnego salda. Ogólna wzmianka o niedodatniej **kwocie operacji** w sekcji 4 nie określa jednoznacznie takiego ograniczenia dla **salda początkowego** w sekcji 6.1. Jeżeli ma ono obowiązywać, wymaga to doprecyzowania dokumentacji.

## 2. `zablokuj_konto(numer)`

Metoda ustawia status wskazanego konta na `"zablokowane"`. Jeżeli konto nie istnieje, zgłasza `KontoNieIstnieje`.

| ID    | Klasa równoważności parametru `numer` z uwzględnieniem stanu konta | Rodzaj                         | Reprezentant i stan początkowy         | Oczekiwany wynik                                                                     |
| ----- | ------------------------------------------------------------------ | ------------------------------ | -------------------------------------- | ------------------------------------------------------------------------------------ |
| ZK-N1 | Numer istniejącego konta aktywnego                                 | Poprawna                       | `"1234567895"`, status `"aktywne"`     | Po wywołaniu status wynosi `"zablokowane"`                                           |
| ZK-N2 | Numer istniejącego konta już zablokowanego                         | Poprawna — ponowienie operacji | `"1234567895"`, status `"zablokowane"` | Status pozostaje `"zablokowane"`; dokumentacja nie przewiduje błędu ponownej blokady |
| ZK-N3 | Numer konta nieistniejącego w systemie                             | Niepoprawna                    | `"9876543215"`, konto nieutworzone     | `KontoNieIstnieje`                                                                   |

UK-N1 i UK-N2 dotyczyły tworzenia konta, natomiast tutaj samo istnienie konta jest warunkiem powodzenia. Numer w ZK-N3 jest poprawny formalnie, aby sprawdzić brak konta niezależnie od ewentualnej walidacji formatu.

## 3. `odblokuj_konto(numer)`

Metoda ustawia status wskazanego konta na `"aktywne"`. Jeżeli konto nie istnieje, zgłasza `KontoNieIstnieje`.

| ID    | Klasa równoważności parametru `numer` z uwzględnieniem stanu konta | Rodzaj                         | Reprezentant i stan początkowy         | Oczekiwany wynik                                                                       |
| ----- | ------------------------------------------------------------------ | ------------------------------ | -------------------------------------- | -------------------------------------------------------------------------------------- |
| OK-N1 | Numer istniejącego konta zablokowanego                             | Poprawna                       | `"1234567895"`, status `"zablokowane"` | Po wywołaniu status wynosi `"aktywne"`                                                 |
| OK-N2 | Numer istniejącego konta już aktywnego                             | Poprawna — ponowienie operacji | `"1234567895"`, status `"aktywne"`     | Status pozostaje `"aktywne"`; dokumentacja nie przewiduje błędu ponownego odblokowania |
| OK-N3 | Numer konta nieistniejącego w systemie                             | Niepoprawna                    | `"9876543215"`, konto nieutworzone     | `KontoNieIstnieje`                                                                     |

## 4. Punkt 3 — wartości brzegowe

Podstawa: `materialy/P4.pdf` (sekcja 3, podpunkt 3) oraz `materialy/sut_dokumentacja.pdf` (sekcje 3, 6.1 i 6.2). Analiza nie korzysta z kodu źródłowego. Pozostałe parametry są poprawne, a numer nieużywany, chyba że wskazano inaczej.

| Klasy | Granica i dane do sprawdzenia | Oczekiwany wynik |
| --- | --- | --- |
| UK-N3, UK-N1, UK-N4 | Długość 9, 10 i 11: `"123456789"`, `"1234567895"`, `"12345678950"` | Kolejno: `ValueError`, utworzenie `Konto`, `ValueError` |
| UK-N3 | Minimalna długość ciągu: `""` | `ValueError` |
| UK-N5 | Zastąpienie jednej cyfry literą na początku, w środku i na końcu: `"A234567895"`, `"12345A7895"`, `"123456789A"` | Zawsze `ValueError`; sprawdzenie granic pozycji, nie granicy liczbowej |
| UK-N6, UK-N1 | Cyfra kontrolna tuż poniżej, poprawna i tuż powyżej: `"1234567894"`, `"1234567895"`, `"1234567896"` | Kolejno: `ValueError`, utworzenie `Konto`, `ValueError` |
| UK-N1 | Skrajne cyfry kontrolne: `"0000000000"` oraz `"9000000009"` | Oba numery poprawne; utworzenie `Konto`, również z zerami wiodącymi |
| UK-N1, UK-N2 | Pierwsze i drugie utworzenie konta `"1234567895"` w tym samym systemie | Najpierw utworzenie `Konto`, następnie `ValueError` |
| UK-W1 | Długość nazwy 0 i 1: `""`, `"A"` | Utworzenie konta z podaną nazwą według obecnego opisu; brak określonego maksimum długości |
| UK-S1 | Brak udokumentowanych granic salda; dane uzupełniające: `Decimal("-0.01")`, `Decimal("0")`, `Decimal("0.01")` oraz pominięcie argumentu | Zapis podanego salda jako `Decimal`; przy pominięciu `Decimal("0")`. Zero nie jest udokumentowaną granicą dopuszczalności |
| ZK-N3, ZK-N1, ZK-N2 | Ten sam poprawny numer: przed utworzeniem konta, po utworzeniu aktywnego konta i po jego zablokowaniu | Kolejno: `KontoNieIstnieje`, status `"zablokowane"`, status nadal `"zablokowane"` |
| OK-N3, OK-N1, OK-N2 | Ten sam poprawny numer: konto nie istnieje, istnieje zablokowane, jest już aktywne | Kolejno: `KontoNieIstnieje`, status `"aktywne"`, status nadal `"aktywne"` |

Dla istnienia konta i statusu sprawdzamy przejścia stanów oraz powtórzenie operacji, nie wartości „o jeden mniejsze/większe”. Dla właściciela i salda nie dopisujemy nieudokumentowanych limitów. Limit wypłat 5000 nie dotyczy analizowanych metod.

## 5. Punkt 4 — tablica decyzyjna dla `utworz_konto`

Stałe dane: `wlasciciel="Jan Kowalski"`, `saldo_poczatkowe=1000`. Powodzenie wymaga jednocześnie poprawnej długości, samych cyfr, zgodnej cyfry kontrolnej i braku istniejącego konta.

| Reguła | Długość = 10 | Same cyfry | Poprawna cyfra kontrolna | Konto już istnieje | Przykład numeru i stan | Oczekiwany wynik |
| --- | --- | --- | --- | --- | --- | --- |
| D1 | nie | — | — | — | `"123456789"`, brak konta | `ValueError` |
| D2 | tak | nie | — | — | `"12345A7895"`, brak konta | `ValueError` |
| D3 | tak | tak | nie | — | `"1234567894"`, brak konta | `ValueError` |
| D4 | tak | tak | tak | tak | `"1234567895"`, konto wcześniej utworzone | `ValueError` |
| D5 | tak | tak | tak | nie | `"1234567895"`, brak konta | Utworzenie i zwrócenie `Konto` z podanymi danymi |

„—” oznacza warunek nieistotny dla wyniku danej reguły. Tabela opisuje wymagane zachowanie, nie kolejność walidacji w implementacji. Każdy wiersz stanowi osobny przypadek do późniejszego pokrycia testem.

## 6. Punkt 5 — testy funkcjonalne

Dodano `tests/test_p4.py`: 30 przypadków opartych na dokumentacji, bez zmian w kodzie SUT. Każdy przypadek korzysta z osobnego systemu, a logger zapisuje w katalogu tymczasowym.

| Test | Pokrycie |
| --- | --- |
| `test_utworz_konto_poprawny_numer` | UK-N1, D5; długość 10, cyfry kontrolne 0, 5 i 9, zera wiodące; zwrócony obiekt i dane konta |
| `test_utworz_konto_niepoprawny_numer` | UK-N3–UK-N6, D1–D3; długości 0, 9 i 11, litery na trzech pozycjach, cyfry kontrolne 4 i 6 oraz reprezentanci klas |
| `test_utworz_konto_duplikat_uk_n2_d4` | UK-N2, D4; ponowne utworzenie tego samego numeru i zachowanie pierwotnego konta |
| `test_utworz_konto_wlasciciel_uk_w1` | UK-W1; nazwa typowa, pusta, jednoznakowa, same spacje, polskie znaki i nazwa firmy |
| `test_utworz_konto_saldo_uk_s1`, `test_utworz_konto_saldo_domyslne_uk_s1` | UK-S1; liczby typu `int`, `float`, `Decimal`, wartości −0,01 / 0 / 0,01 i pominięcie argumentu |
| `test_zmiana_statusu_i_ponowienie` | ZK-N1–ZK-N3 i OK-N1–OK-N3; brak konta, zmiana statusu i ponowienie operacji |

Uruchomienie: `python3 -m pytest tests/test_p4.py -q` — **30 passed**. Pokryto wszystkie 14 klas, wskazane wartości brzegowe i 5 reguł D1–D5.

Kontrola całego zestawu: `python3 -m pytest -q` — **50 passed, 5 xfailed**. Oczekiwane niepowodzenia dotyczą wcześniejszych testów P2, nie nowych testów P4.

## 7. Punkt 6 — rozbieżności w zakresie testów P4

nieujawniono

## Wnioski — porównanie z testami strukturalnymi

W badanym zakresie podejście czarnoskrzynkowe nie ujawniło nowych usterek niewykrytych w P2–P3. Uzupełniło jednak sprawdzenie kontraktu o błędne numery, granice długości i cyfry kontrolnej, dowolne nazwy właścicieli oraz ponawianie blokady i odblokowania. Samo wykonanie linii i gałęzi nie gwarantuje sprawdzenia tych kategorii danych.

Przyjęcie ujemnego salda początkowego nie stanowi tutaj potwierdzonej rozbieżności: dokumentacja nie ustanawia dla niego dolnej granicy. Wcześniejszą ocenę tego zachowania w P1 należy traktować jako hipotezę wymagającą doprecyzowania specyfikacji. Wynik 30 poprawnych testów dotyczy wyłącznie wybranych metod i danych, nie dowodzi poprawności całego systemu.

## Podsumowanie

Wyznaczono **8 klas dla parametrów `utworz_konto`** (6 dla numeru, 1 dla właściciela, 1 dla salda początkowego) oraz **po 3 klasy dla `zablokuj_konto` i `odblokuj_konto`**, uwzględniające stan wskazanego konta. Łącznie daje to **14 klas z określonym oczekiwaniem**. Kategorie o niepełnym kontrakcie typów opisano osobno jako wymagające doprecyzowania, bez wymyślania nieudokumentowanych wyników.

W punktach 3–4 wskazano wartości brzegowe lub przejścia stanów dla wszystkich 14 klas oraz 5 reguł decyzyjnych tworzenia konta. Testy z punktu 5 potwierdziły opisane oczekiwania w sprawdzonych przypadkach; nie ujawniły nowych rozbieżności względem dokumentacji.

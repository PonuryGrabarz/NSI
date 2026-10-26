# P4 — punkt 2: klasy równoważności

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

## Podsumowanie

Wyznaczono **8 klas dla parametrów `utworz_konto`** (6 dla numeru, 1 dla właściciela, 1 dla salda początkowego) oraz **po 3 klasy dla `zablokuj_konto` i `odblokuj_konto`**, uwzględniające stan wskazanego konta. Łącznie daje to **14 klas z określonym oczekiwaniem**. Kategorie o niepełnym kontrakcie typów opisano osobno jako wymagające doprecyzowania, bez wymyślania nieudokumentowanych wyników.

# Projekt 6 — punkt 4: obserwacje Marka

- **Wypłata (linie 148–161):** brak sprawdzenia dostępnego salda pozwala
  zejść poniżej zera. Stała `LIMIT_DZIENNY_WYPLAT` i metoda
  `_suma_dzisiejszych_wyplat` nie są wykorzystywane do kontroli limitu.
- **Przelew (164–190):** „dzienny limit” 1 000 000 jest sprawdzany tylko
  dla pojedynczej operacji, bez sumowania przelewów z danego dnia.
- **Wyciąg (221–233):** `saldo_koncowe` to saldo bieżące, a nie saldo
  na koniec wskazanego miesiąca. Zestawienie wypływów pomija wpisy
  `przelew_zewnetrzny`.
- **Komunikaty (99, 170):** podwójne klamry w f-stringach powodują
  wyświetlanie `{numer}` i `{numer_z}` zamiast rzeczywistych numerów kont.
- **Walidacja:** brak kontroli ujemnego salda początkowego i skończoności
  kwot; np. dodatnia nieskończoność może zostać dopisana do salda we wpłacie.

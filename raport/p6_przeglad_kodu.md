Metoda wyplac sprawdza blokadę konta i dodatnią kwotę, ale nie sprawdza dostępnych środków ani dziennego limitu wypłat. Można więc wypłacić więcej niż wynosi saldo i uzyskać saldo ujemne. Stała LIMIT_DZIENNY_WYPLAT i metoda _suma_dzisiejszych_wyplat istnieją, lecz nie są wykorzystywane przy wypłacie.

W metodzie nalicz_odsetki pętla używa range(miesiace - 1), przez co odsetki są naliczane o jeden raz za mało. Dla jednego miesiąca nie zostaną naliczone wcale, a dla dwunastu miesięcy wykonanych zostanie jedenaście naliczeń. Należy poprawić zakres pętli i sprawdzać poprawność liczby miesięcy.

Metoda wyciag_miesieczny filtruje operacje według miesiąca, ale jako saldo_koncowe zwraca aktualne saldo konta. Operacje wykonane po wskazanym miesiącu zmienią więc saldo prezentowane na historycznym wyciągu. Dodatkowo przelewy zewnętrzne mają typ przelew_zewnetrzny, którego metoda nie uwzględnia w sumie wypłat.

Blokada self._lock jest używana tylko w metodzie przelew. Metody wplac, wyplac i przelew_zewnetrzny również zmieniają saldo oraz historię, ale nie korzystają z tej blokady. Równoległe operacje mogą przez to prowadzić do utraty aktualizacji lub niespójności salda i historii. Wszystkie operacje zmieniające te dane powinny stosować wspólną synchronizację.

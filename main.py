from zespol_A import BankSystem, Konto


def __main__():
    bank = BankSystem()
    konto1 = bank.utworz_konto("1234567895", "Maciek", 200)
    konto2 = bank.utworz_konto("1111111119", "Wojtek", 300)

    ret = bank.wyplac(konto1.numer, 250)
    print(ret)


__main__()

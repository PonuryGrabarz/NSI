"""Dopasuj model Goel-Okumoto do usterki_historyczne.csv i zapisz wykres."""

import csv
import hashlib
import platform
from importlib.metadata import version
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit


def model_goel_okumoto(t, N, b):
    return N * (1 - np.exp(-b * t))


def wczytaj_czasy(sciezka):
    czasy = []
    with sciezka.open(encoding="utf-8") as plik:
        for wiersz in csv.DictReader(plik):
            czasy.append(float(wiersz["czas_wykrycia_h"]))
    czasy.sort()
    return czasy


def _przecinek(liczba, miejsca):
    return f"{liczba:.{miejsca}f}".replace(".", ",")


def zapisz_wykres(t_dane, m_dane, N_est, b_est, katalog):
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.labelsize": 12,
            "legend.fontsize": 10,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "axes.linewidth": 0.8,
        }
    )
    t_ostatnie = float(t_dane[-1])
    # Drugie tyle osi pokazuje wyhamowanie krzywej; za ostatnim pomiarem linia jest przerywana.
    t_koniec = t_ostatnie * 2
    t_os = np.linspace(0, t_ostatnie, 400)
    t_dalej = np.linspace(t_ostatnie, t_koniec, 200)

    fig, ax = plt.subplots(figsize=(6.7, 4.05))
    ax.scatter(
        t_dane,
        m_dane,
        s=32,
        facecolors="white",
        edgecolors="black",
        linewidths=0.9,
        zorder=3,
        label="usterki zaobserwowane",
    )
    ax.plot(
        t_os,
        model_goel_okumoto(t_os, N_est, b_est),
        color="black",
        linewidth=1.5,
        zorder=2,
        label="model Goel–Okumoto",
    )
    ax.plot(
        t_dalej,
        model_goel_okumoto(t_dalej, N_est, b_est),
        color="black",
        linewidth=1.5,
        linestyle=(0, (4, 2.2)),
        zorder=2,
        label="ekstrapolacja modelu",
    )
    ax.axhline(
        N_est,
        color="black",
        linewidth=0.9,
        linestyle=(0, (0.6, 1.8)),
        zorder=1,
        label=f"asymptota N = {_przecinek(N_est, 1)}",
    )
    ax.set_xlim(0, t_koniec)
    ax.set_ylim(0, max(54, N_est + 6))
    ax.set_xlabel("Czas wykrycia [h]")
    ax.set_ylabel("Skumulowana liczba usterek")
    ax.set_axisbelow(True)
    ax.grid(True, linestyle=":", linewidth=0.6, color="#d0d0d0")
    ax.legend(
        frameon=False,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.2),
        ncol=2,
        borderaxespad=0,
        handlelength=2.8,
    )
    fig.tight_layout()
    fig.savefig(katalog / "goel_okumoto.pdf", bbox_inches="tight")
    fig.savefig(katalog / "goel_okumoto.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def dopasuj(czasy):
    t_dane = np.array(czasy, dtype=float)
    m_dane = np.arange(1, len(czasy) + 1, dtype=float)
    parametry, kowariancja = curve_fit(
        model_goel_okumoto, t_dane, m_dane, p0=[50.0, 0.02]
    )
    return t_dane, m_dane, parametry, kowariancja


def main():
    root = Path(__file__).resolve().parents[1]
    zrodlo = root / "usterki_historyczne.csv"
    wyniki = root / "raport" / "p8"
    wyniki.mkdir(parents=True, exist_ok=True)

    czasy = wczytaj_czasy(zrodlo)
    t_dane, m_dane, parametry, kowariancja = dopasuj(czasy)
    N_est, b_est = (float(wartosc) for wartosc in parametry)
    znalezione = len(czasy)
    pozostale = N_est - znalezione
    m_model = model_goel_okumoto(t_dane, N_est, b_est)
    odchylenia = np.sqrt(np.diag(kowariancja))

    skrot = hashlib.sha256(zrodlo.read_bytes()).hexdigest()
    naglowek = [
        f"Środowisko: {platform.platform()}; Python {platform.python_version()}",
        f"NumPy {version('numpy')}, SciPy {version('scipy')}, Matplotlib {version('matplotlib')}",
        f"SHA256 usterki_historyczne.csv: {skrot}",
        "Model: Goel-Okumoto, m(t) = N * (1 - exp(-b * t))",
        "Metoda: nieliniowa metoda najmniejszych kwadratów, scipy.optimize.curve_fit",
        "Punkt startowy p0: N = 50, b = 0.02",
        "Dane: czas_wykrycia_h posortowany rosnąco; m = numer kolejnej usterki.",
        "",
        f"Oszacowane N = {N_est:.1f}, b = {b_est:.4f}",
        f"Usterki znalezione dotychczas: {znalezione}",
        f"Szacowana liczba pozostałych: {pozostale:.1f}",
        "",
        f"N (pełna precyzja) = {N_est:.10f}",
        f"b (pełna precyzja) = {b_est:.10f}",
        f"Niepewność standardowa N = {odchylenia[0]:.10f}",
        f"Niepewność standardowa b = {odchylenia[1]:.10f}",
        f"Ostatnia obserwacja: t = {t_dane[-1]:.2f} h, m = {znalezione}",
        f"m(t) w ostatniej obserwacji = {m_model[-1]:.4f}",
        "Wykres: raport/p8/goel_okumoto.pdf",
        "",
        "czas_h,m_obserwowane,m_model,reszta",
    ]
    zapisz_wykres(t_dane, m_dane, N_est, b_est, wyniki)
    wiersze = [
        f"{t:.2f},{int(m)},{model:.6f},{m - model:.6f}"
        for t, m, model in zip(t_dane, m_dane, m_model)
    ]
    tekst = "\n".join(naglowek + wiersze) + "\n"
    (wyniki / "dopasowanie.txt").write_text(tekst, encoding="utf-8")
    print(tekst, end="")


if __name__ == "__main__":
    main()

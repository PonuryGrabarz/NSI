import functools
import json
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path


def niezawodnosc_logger(log_path="awarie.jsonl", *, severity="powazna"):
    if severity not in {"krytyczna", "powazna", "drobna"}:
        raise ValueError("Nieznany poziom dotkliwosci awarii")

    sciezka = Path(log_path)

    def dekorator(funkcja):
        @functools.wraps(funkcja)
        def wrapper(*args, **kwargs):
            start = time.perf_counter()

            try:
                return funkcja(*args, **kwargs)
            except Exception as blad:
                czas_wykonania = time.perf_counter() - start
                teraz = datetime.now(timezone.utc)

                wpis = {
                    "timestamp": teraz.timestamp(),
                    "czas_utc": teraz.isoformat(),
                    "modul": funkcja.__module__,
                    "funkcja": funkcja.__qualname__,
                    "rodzaj_awarii": "wyjatek",
                    "severity": severity,
                    "args": repr(args),
                    "kwargs": repr(kwargs),
                    "typ_bledu": type(blad).__name__,
                    "komunikat": str(blad),
                    "czas_do_awarii_s": czas_wykonania,
                    "traceback": traceback.format_exc(),
                }

                try:
                    sciezka.parent.mkdir(parents=True, exist_ok=True)

                    with sciezka.open("a", encoding="utf-8") as plik:
                        plik.write(json.dumps(wpis, ensure_ascii=False) + "\n")

                except OSError as blad_zapisu:
                    raise blad from blad_zapisu
                raise

        return wrapper

    return dekorator

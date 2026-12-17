import copy
import json
from pathlib import Path

import pytest

EJEMPLOS = Path(__file__).resolve().parent.parent / "datos" / "ejemplos"


def _cargar(nombre: str) -> dict:
    return json.loads((EJEMPLOS / f"{nombre}.json").read_text(encoding="utf-8"))


@pytest.fixture
def cargar():
    return lambda nombre: copy.deepcopy(_cargar(nombre))


@pytest.fixture
def favorable(cargar):
    return cargar("solicitud_favorable")


@pytest.fixture
def reloj_fijo():
    contador = {"n": 0}

    def reloj():
        contador["n"] += 1
        return f"2026-12-01T10:00:{contador['n']:02d}+00:00"

    return reloj

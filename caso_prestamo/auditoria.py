"""Registro de auditoría en JSON con encadenamiento de huellas.

Cada evento incluye la huella (SHA-256) del evento anterior. Si alguien modifica,
borra o reordena un evento después de guardado, `verificar_integridad` lo detecta.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from . import VERSION_REGLAS, __version__

HUELLA_INICIAL = "0" * 64


def _ahora_utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def huella(obj: Any) -> str:
    """SHA-256 de una representación JSON canónica."""
    texto = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


class RegistroAuditoria:
    def __init__(self, id_solicitud: str, reloj: Callable[[], str] = _ahora_utc) -> None:
        self.id_solicitud = id_solicitud
        self._reloj = reloj
        self.eventos: list[dict[str, Any]] = []

    def registrar(self, actor: str, accion: str, detalle: dict[str, Any] | None = None,
                  entrada: Any = None) -> dict[str, Any]:
        anterior = self.eventos[-1]["huella"] if self.eventos else HUELLA_INICIAL
        evento: dict[str, Any] = {
            "secuencia": len(self.eventos) + 1,
            "momento": self._reloj(),
            "actor": actor,
            "accion": accion,
            "detalle": detalle or {},
            "huella_entrada": huella(entrada) if entrada is not None else None,
            "huella_anterior": anterior,
        }
        evento["huella"] = huella({k: v for k, v in evento.items() if k != "huella"})
        self.eventos.append(evento)
        return evento

    def a_dict(self) -> dict[str, Any]:
        return {
            "id_solicitud": self.id_solicitud,
            "version_prototipo": __version__,
            "version_reglas": VERSION_REGLAS,
            "aviso": "Registro de un caso FICTICIO generado por un prototipo de demostración.",
            "eventos": self.eventos,
        }

    def guardar(self, carpeta: Path | str) -> Path:
        carpeta = Path(carpeta)
        carpeta.mkdir(parents=True, exist_ok=True)
        ruta = carpeta / f"auditoria-{self.id_solicitud}.json"
        ruta.write_text(json.dumps(self.a_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        return ruta


def verificar_integridad(registro: dict[str, Any]) -> tuple[bool, str]:
    """Comprueba la cadena de huellas de un registro guardado."""
    anterior = HUELLA_INICIAL
    for i, evento in enumerate(registro.get("eventos", []), start=1):
        if evento.get("secuencia") != i:
            return False, f"Secuencia alterada en la posición {i}."
        if evento.get("huella_anterior") != anterior:
            return False, f"Cadena rota en el evento {i}."
        esperada = huella({k: v for k, v in evento.items() if k != "huella"})
        if evento.get("huella") != esperada:
            return False, f"Contenido alterado en el evento {i}."
        anterior = evento["huella"]
    return True, "Registro íntegro."

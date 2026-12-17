"""Estructuras de datos compartidas por los agentes."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class Severidad(str, Enum):
    BLOQUEANTE = "bloqueante"
    REVISION = "revision"


class EstadoRegla(str, Enum):
    CUMPLE = "cumple"
    INCUMPLE = "incumple"
    NO_EVALUABLE = "no_evaluable"


class Propuesta(str, Enum):
    APROBAR = "proponer_aprobacion"
    REVISION_REFORZADA = "revision_reforzada"
    DENEGAR = "proponer_denegacion"
    SOLICITAR_DOCUMENTACION = "solicitar_documentacion"


class DecisionHumana(str, Enum):
    APROBAR = "aprobar"
    DENEGAR = "denegar"
    DEVOLVER = "devolver_documentacion"


@dataclass
class Expediente:
    """Resultado del agente de recepción."""

    id_solicitud: str
    completo: bool
    faltantes: list[str]
    datos: dict[str, Any]

    def a_dict(self) -> dict[str, Any]:
        return {"id_solicitud": self.id_solicitud, "completo": self.completo, "faltantes": list(self.faltantes)}


@dataclass
class ResultadoRegla:
    id: str
    descripcion: str
    severidad: Severidad
    estado: EstadoRegla
    detalle: str
    valores: dict[str, Any] = field(default_factory=dict)

    def a_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["severidad"] = self.severidad.value
        d["estado"] = self.estado.value
        return d


@dataclass
class ResultadoValidacion:
    reglas: list[ResultadoRegla]

    def incumplidas(self, severidad: Severidad | None = None) -> list[ResultadoRegla]:
        return [
            r for r in self.reglas
            if r.estado == EstadoRegla.INCUMPLE and (severidad is None or r.severidad == severidad)
        ]

    def no_evaluables(self) -> list[ResultadoRegla]:
        return [r for r in self.reglas if r.estado == EstadoRegla.NO_EVALUABLE]

    def a_dict(self) -> dict[str, Any]:
        return {"reglas": [r.a_dict() for r in self.reglas]}


@dataclass
class PropuestaDecision:
    propuesta: Propuesta
    motivos: list[str]
    explicacion: str
    explicacion_generada_por: str

    def a_dict(self) -> dict[str, Any]:
        return {
            "propuesta": self.propuesta.value,
            "motivos": list(self.motivos),
            "explicacion": self.explicacion,
            "explicacion_generada_por": self.explicacion_generada_por,
        }


@dataclass
class DecisionFinal:
    decision: DecisionHumana
    revisor: str
    motivo: str
    coincide_con_propuesta: bool
    excepcion: bool
    estado_final: str

    def a_dict(self) -> dict[str, Any]:
        return {
            "decision": self.decision.value,
            "revisor": self.revisor,
            "motivo": self.motivo,
            "coincide_con_propuesta": self.coincide_con_propuesta,
            "excepcion": self.excepcion,
            "estado_final": self.estado_final,
        }

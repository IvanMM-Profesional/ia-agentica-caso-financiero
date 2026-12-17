"""Agente 3 — Propuesta de decisión.

La PROPUESTA se calcula con reglas fijas a partir del resultado de la validación.
El modelo de lenguaje (opcional) solo redacta la explicación para el analista y
nunca recibe datos identificativos del solicitante. La decisión final siempre es humana.
"""

from __future__ import annotations

from typing import Any

from ..llm import ProveedorLLM, ProveedorSimulado
from ..modelos import Expediente, Propuesta, PropuestaDecision, ResultadoValidacion, Severidad


def calcular_propuesta(validacion: ResultadoValidacion) -> tuple[Propuesta, list[str]]:
    bloqueantes = validacion.incumplidas(Severidad.BLOQUEANTE)
    if bloqueantes:
        return Propuesta.DENEGAR, [f"{r.id}: {r.detalle}" for r in bloqueantes]
    pendientes = validacion.incumplidas(Severidad.REVISION) + validacion.no_evaluables()
    if pendientes:
        return Propuesta.REVISION_REFORZADA, [f"{r.id}: {r.detalle}" for r in pendientes]
    return Propuesta.APROBAR, ["Todas las reglas se cumplen."]


def resumen_minimizado(id_solicitud: str, propuesta: Propuesta, motivos: list[str],
                       validacion: ResultadoValidacion | None) -> dict[str, Any]:
    """Lo único que puede ver el modelo de lenguaje: sin nombre, documento ni fecha de nacimiento."""
    return {
        "id_solicitud": id_solicitud,
        "propuesta": propuesta.value,
        "motivos": motivos,
        "reglas": [
            {"id": r.id, "descripcion": r.descripcion, "severidad": r.severidad.value,
             "estado": r.estado.value, "detalle": r.detalle}
            for r in (validacion.reglas if validacion else [])
        ],
    }


class AgentePropuesta:
    nombre = "agente_propuesta"

    def __init__(self, proveedor: ProveedorLLM | None = None) -> None:
        self.proveedor = proveedor or ProveedorSimulado()
        self.ultimo_error: str | None = None
        self.ultimo_resumen: dict[str, Any] | None = None

    def ejecutar(self, expediente: Expediente, validacion: ResultadoValidacion | None) -> PropuestaDecision:
        if not expediente.completo or validacion is None:
            propuesta, motivos = Propuesta.SOLICITAR_DOCUMENTACION, [f"Falta: {f}" for f in expediente.faltantes]
        else:
            propuesta, motivos = calcular_propuesta(validacion)

        resumen = resumen_minimizado(expediente.id_solicitud, propuesta, motivos, validacion)
        self.ultimo_resumen = resumen
        self.ultimo_error = None
        generado_por = self.proveedor.descripcion
        try:
            explicacion = self.proveedor.redactar_explicacion(resumen)
        except Exception as exc:  # el fallo del modelo no debe detener el proceso
            self.ultimo_error = f"{type(exc).__name__}: {exc}"
            explicacion = ProveedorSimulado().redactar_explicacion(resumen)
            generado_por = f"simulado (fallo del proveedor {self.proveedor.descripcion})"

        return PropuestaDecision(propuesta=propuesta, motivos=motivos, explicacion=explicacion,
                                 explicacion_generada_por=generado_por)


__all__ = ["AgentePropuesta", "calcular_propuesta", "resumen_minimizado"]

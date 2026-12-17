"""Orquestación del proceso TO-BE: recepción → validación → propuesta → decisión humana."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .agentes import AgentePropuesta, AgenteRecepcion, AgenteValidacion
from .auditoria import RegistroAuditoria
from .llm import ProveedorLLM
from .modelos import DecisionFinal, Expediente, PropuestaDecision, ResultadoValidacion
from .revision_humana import registrar_decision


@dataclass
class ResultadoFlujo:
    expediente: Expediente
    validacion: ResultadoValidacion | None
    propuesta: PropuestaDecision
    auditoria: RegistroAuditoria
    estado: str = "pendiente_decision_humana"
    decision: DecisionFinal | None = None


def procesar_solicitud(solicitud: dict[str, Any], proveedor: ProveedorLLM | None = None,
                       auditoria: RegistroAuditoria | None = None) -> ResultadoFlujo:
    recepcion, validador, proponente = AgenteRecepcion(), AgenteValidacion(), AgentePropuesta(proveedor)

    expediente = recepcion.ejecutar(solicitud)
    auditoria = auditoria or RegistroAuditoria(expediente.id_solicitud)
    auditoria.registrar(recepcion.nombre, "recepcion", expediente.a_dict(), entrada=solicitud)

    validacion = None
    if expediente.completo:
        validacion = validador.ejecutar(expediente)
        auditoria.registrar(validador.nombre, "validacion", validacion.a_dict(), entrada=solicitud)
    else:
        auditoria.registrar("sistema", "validacion_omitida", {"motivo": "expediente incompleto"})

    propuesta = proponente.ejecutar(expediente, validacion)
    detalle = propuesta.a_dict()
    if proponente.ultimo_error:
        detalle["error_proveedor"] = proponente.ultimo_error
    auditoria.registrar(proponente.nombre, "propuesta", detalle, entrada=proponente.ultimo_resumen)

    return ResultadoFlujo(expediente=expediente, validacion=validacion, propuesta=propuesta, auditoria=auditoria)


def decidir(resultado: ResultadoFlujo, decision: str, revisor: str, motivo: str = "") -> ResultadoFlujo:
    """Registra la decisión humana. Si la decisión no es válida, se audita el intento y se relanza el error."""
    try:
        final = registrar_decision(resultado.propuesta, decision, revisor, motivo)
    except ValueError as exc:
        resultado.auditoria.registrar("humano", "decision_rechazada",
                                      {"revisor": revisor, "decision": decision, "error": str(exc)})
        raise
    resultado.auditoria.registrar("humano", "decision_final", final.a_dict())
    resultado.decision = final
    resultado.estado = final.estado_final
    return resultado

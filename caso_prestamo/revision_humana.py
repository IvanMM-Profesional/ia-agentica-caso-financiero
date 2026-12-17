"""Punto de control humano final.

Ninguna solicitud cambia de estado sin una decisión registrada por una persona
identificada. Si la persona se aparta de la propuesta, el motivo es obligatorio
y la decisión queda marcada como excepción.
"""

from __future__ import annotations

from .modelos import DecisionFinal, DecisionHumana, Propuesta, PropuestaDecision

ESTADO_FINAL = {
    DecisionHumana.APROBAR: "aprobada",
    DecisionHumana.DENEGAR: "denegada",
    DecisionHumana.DEVOLVER: "pendiente_documentacion",
}

DECISION_ESPERADA = {
    Propuesta.APROBAR: DecisionHumana.APROBAR,
    Propuesta.DENEGAR: DecisionHumana.DENEGAR,
    Propuesta.SOLICITAR_DOCUMENTACION: DecisionHumana.DEVOLVER,
    Propuesta.REVISION_REFORZADA: None,  # no hay decisión "esperada": siempre exige motivo
}


class DecisionNoValida(ValueError):
    pass


def registrar_decision(propuesta: PropuestaDecision, decision: str | DecisionHumana, revisor: str,
                       motivo: str = "") -> DecisionFinal:
    try:
        decision = DecisionHumana(decision)
    except ValueError as exc:
        opciones = ", ".join(d.value for d in DecisionHumana)
        raise DecisionNoValida(f"Decisión desconocida: {decision!r}. Opciones: {opciones}.") from exc

    revisor = (revisor or "").strip()
    motivo = (motivo or "").strip()
    if not revisor:
        raise DecisionNoValida("La decisión debe identificar a la persona que la toma.")

    esperada = DECISION_ESPERADA[propuesta.propuesta]
    coincide = esperada is not None and decision == esperada
    if not coincide and not motivo:
        raise DecisionNoValida(
            "El motivo es obligatorio cuando la decisión no coincide con la propuesta "
            "o cuando la propuesta es de revisión reforzada."
        )

    excepcion = propuesta.propuesta == Propuesta.DENEGAR and decision == DecisionHumana.APROBAR
    return DecisionFinal(decision=decision, revisor=revisor, motivo=motivo,
                         coincide_con_propuesta=coincide, excepcion=excepcion,
                         estado_final=ESTADO_FINAL[decision])

import pytest

from caso_prestamo.modelos import DecisionHumana, Propuesta, PropuestaDecision
from caso_prestamo.revision_humana import DecisionNoValida, registrar_decision


def propuesta(tipo):
    return PropuestaDecision(propuesta=tipo, motivos=["x"], explicacion="x", explicacion_generada_por="simulado")


def test_decision_coincidente_sin_motivo():
    final = registrar_decision(propuesta(Propuesta.APROBAR), "aprobar", "ANALISTA-01")
    assert final.estado_final == "aprobada"
    assert final.coincide_con_propuesta and not final.excepcion


def test_revisor_obligatorio():
    with pytest.raises(DecisionNoValida):
        registrar_decision(propuesta(Propuesta.APROBAR), "aprobar", "  ")


def test_decision_desconocida():
    with pytest.raises(DecisionNoValida):
        registrar_decision(propuesta(Propuesta.APROBAR), "aprobar_automaticamente", "ANALISTA-01")


def test_apartarse_exige_motivo():
    with pytest.raises(DecisionNoValida):
        registrar_decision(propuesta(Propuesta.APROBAR), "denegar", "ANALISTA-01")


def test_revision_reforzada_siempre_exige_motivo():
    with pytest.raises(DecisionNoValida):
        registrar_decision(propuesta(Propuesta.REVISION_REFORZADA), "aprobar", "ANALISTA-01")
    final = registrar_decision(propuesta(Propuesta.REVISION_REFORZADA), "aprobar", "ANALISTA-01",
                               "Ingresos verificados con un segundo justificante (ficticio).")
    assert final.estado_final == "aprobada"


def test_aprobar_contra_denegacion_es_excepcion():
    final = registrar_decision(propuesta(Propuesta.DENEGAR), DecisionHumana.APROBAR, "RESPONSABLE-01",
                               "Garantía adicional aportada (ficticio).")
    assert final.excepcion
    assert not final.coincide_con_propuesta


def test_devolver_documentacion():
    final = registrar_decision(propuesta(Propuesta.SOLICITAR_DOCUMENTACION), "devolver_documentacion",
                               "ANALISTA-01")
    assert final.estado_final == "pendiente_documentacion"

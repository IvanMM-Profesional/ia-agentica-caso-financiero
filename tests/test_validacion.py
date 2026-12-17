import pytest

from caso_prestamo.agentes import AgenteRecepcion, AgenteValidacion
from caso_prestamo.agentes.validacion import cuota_mensual
from caso_prestamo.modelos import EstadoRegla, Severidad


def validar(solicitud):
    return AgenteValidacion().ejecutar(AgenteRecepcion().ejecutar(solicitud))


def regla(resultado, id_regla):
    return next(r for r in resultado.reglas if r.id == id_regla)


def test_caso_favorable_cumple_todo(favorable):
    res = validar(favorable)
    assert all(r.estado == EstadoRegla.CUMPLE for r in res.reglas)
    assert len(res.reglas) == 8


def test_cuota_amortizacion_francesa():
    assert cuota_mensual(12000, 12, 0) == pytest.approx(1000)
    assert cuota_mensual(15000, 60, 0.069) == pytest.approx(296.31, abs=0.05)


def test_documento_identidad_caducado(favorable):
    favorable["documentos"][0]["fecha_caducidad"] = "2026-01-01"
    r = regla(validar(favorable), "RV-01")
    assert r.estado == EstadoRegla.INCUMPLE and r.severidad == Severidad.BLOQUEANTE


def test_justificante_antiguo(favorable):
    favorable["documentos"][1]["fecha_emision"] = "2026-06-01"
    r = regla(validar(favorable), "RV-02")
    assert r.estado == EstadoRegla.INCUMPLE and r.severidad == Severidad.REVISION


def test_fecha_ilegible_es_no_evaluable(favorable):
    favorable["documentos"][2]["fecha_emision"] = "30/10/2026"
    assert regla(validar(favorable), "RV-03").estado == EstadoRegla.NO_EVALUABLE


def test_ingresos_incoherentes(cargar):
    r = regla(validar(cargar("solicitud_revision")), "RV-04")
    assert r.estado == EstadoRegla.INCUMPLE
    assert r.valores["diferencia_relativa"] > r.valores["tolerancia"]


def test_edad_al_vencimiento(favorable):
    favorable["solicitante"]["fecha_nacimiento"] = "1955-01-01"
    favorable["prestamo"]["plazo_meses"] = 96
    assert regla(validar(favorable), "RV-05").estado == EstadoRegla.INCUMPLE


def test_menor_de_edad(favorable):
    favorable["solicitante"]["fecha_nacimiento"] = "2010-01-01"
    assert regla(validar(favorable), "RV-05").estado == EstadoRegla.INCUMPLE


def test_endeudamiento_bloqueante(cargar):
    r = regla(validar(cargar("solicitud_desfavorable")), "RV-06")
    assert r.estado == EstadoRegla.INCUMPLE and r.severidad == Severidad.BLOQUEANTE
    assert r.valores["ratio"] > r.valores["maximo"]


def test_endeudamiento_en_franja_de_revision(favorable):
    favorable["solicitante"]["deudas_mensuales"] = 750.0  # ratio ≈ 0.375
    r = regla(validar(favorable), "RV-06")
    assert r.estado == EstadoRegla.INCUMPLE and r.severidad == Severidad.REVISION


def test_importe_fuera_de_limites(favorable):
    favorable["prestamo"]["importe"] = 100_000.0
    assert regla(validar(favorable), "RV-07").estado == EstadoRegla.INCUMPLE


def test_finalidad_no_catalogada(favorable):
    favorable["prestamo"]["finalidad"] = "viaje"
    assert regla(validar(favorable), "RV-08").estado == EstadoRegla.INCUMPLE


def test_validacion_reproducible(favorable):
    assert validar(favorable).a_dict() == validar(favorable).a_dict()

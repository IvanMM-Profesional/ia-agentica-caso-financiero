import json

import pytest

from caso_prestamo.__main__ import main
from caso_prestamo.auditoria import RegistroAuditoria, verificar_integridad
from caso_prestamo.flujo import decidir, procesar_solicitud
from caso_prestamo.revision_humana import DecisionNoValida


def test_flujo_completo_queda_pendiente_de_humano(favorable, reloj_fijo):
    res = procesar_solicitud(favorable, auditoria=RegistroAuditoria("SOL-FICT-0001", reloj_fijo))
    assert res.estado == "pendiente_decision_humana"
    assert res.decision is None
    acciones = [e["accion"] for e in res.auditoria.eventos]
    assert acciones == ["recepcion", "validacion", "propuesta"]


def test_decision_humana_cierra_el_expediente(favorable):
    res = decidir(procesar_solicitud(favorable), "aprobar", "ANALISTA-01")
    assert res.estado == "aprobada"
    ultimo = res.auditoria.eventos[-1]
    assert ultimo["actor"] == "humano" and ultimo["accion"] == "decision_final"


def test_decision_rechazada_queda_auditada(cargar):
    res = procesar_solicitud(cargar("solicitud_revision"))
    with pytest.raises(DecisionNoValida):
        decidir(res, "aprobar", "ANALISTA-01")  # sin motivo
    assert res.auditoria.eventos[-1]["accion"] == "decision_rechazada"
    assert res.estado == "pendiente_decision_humana"


def test_incompleta_omite_validacion(cargar):
    res = procesar_solicitud(cargar("solicitud_incompleta"))
    acciones = [e["accion"] for e in res.auditoria.eventos]
    assert "validacion_omitida" in acciones
    assert res.validacion is None


def test_auditoria_guardada_es_integra_y_detecta_manipulacion(favorable, tmp_path):
    res = decidir(procesar_solicitud(favorable), "aprobar", "ANALISTA-01")
    ruta = res.auditoria.guardar(tmp_path)
    registro = json.loads(ruta.read_text(encoding="utf-8"))
    assert verificar_integridad(registro) == (True, "Registro íntegro.")

    registro["eventos"][2]["detalle"]["propuesta"] = "proponer_denegacion"
    ok, mensaje = verificar_integridad(registro)
    assert not ok and "evento 3" in mensaje

    registro = json.loads(ruta.read_text(encoding="utf-8"))
    del registro["eventos"][1]
    assert not verificar_integridad(registro)[0]


def test_auditoria_reproducible_con_reloj_fijo(favorable, reloj_fijo):
    a = procesar_solicitud(favorable, auditoria=RegistroAuditoria("X", reloj_fijo)).auditoria.eventos
    b = procesar_solicitud(favorable, auditoria=RegistroAuditoria("X", lambda: "2026-12-01T10:00:01+00:00"))
    assert a[0]["huella_entrada"] == b.auditoria.eventos[0]["huella_entrada"]


def test_linea_de_ordenes(tmp_path, capsys):
    from pathlib import Path
    ejemplo = Path(__file__).resolve().parent.parent / "datos" / "ejemplos" / "solicitud_desfavorable.json"
    codigo = main([str(ejemplo), "--revisor", "ANALISTA-01", "--decision", "denegar", "--salida", str(tmp_path)])
    assert codigo == 0
    salida = capsys.readouterr().out
    assert "proponer_denegacion" in salida and "Estado final: denegada" in salida
    assert (tmp_path / "auditoria-SOL-FICT-0002.json").exists()

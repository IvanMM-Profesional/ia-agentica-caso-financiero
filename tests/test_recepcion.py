from caso_prestamo.agentes import AgenteRecepcion


def test_solicitud_completa(favorable):
    exp = AgenteRecepcion().ejecutar(favorable)
    assert exp.completo
    assert exp.faltantes == []
    assert exp.id_solicitud == "SOL-FICT-0001"


def test_falta_documento_obligatorio(cargar):
    exp = AgenteRecepcion().ejecutar(cargar("solicitud_incompleta"))
    assert not exp.completo
    assert "documento:extracto_bancario" in exp.faltantes


def test_falta_campo_obligatorio(favorable):
    del favorable["solicitante"]["fecha_nacimiento"]
    exp = AgenteRecepcion().ejecutar(favorable)
    assert "solicitante.fecha_nacimiento" in exp.faltantes


def test_importe_no_valido(favorable):
    favorable["prestamo"]["importe"] = -100
    exp = AgenteRecepcion().ejecutar(favorable)
    assert "prestamo.importe:valor_no_valido" in exp.faltantes


def test_sin_identificador(favorable):
    favorable["id_solicitud"] = ""
    exp = AgenteRecepcion().ejecutar(favorable)
    assert exp.id_solicitud == "SIN-ID"
    assert "id_solicitud" in exp.faltantes

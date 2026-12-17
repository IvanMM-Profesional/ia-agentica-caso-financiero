import pytest

from caso_prestamo.agentes import AgentePropuesta, AgenteRecepcion, AgenteValidacion
from caso_prestamo.llm import ProveedorSimulado, obtener_proveedor
from caso_prestamo.modelos import Propuesta


def proponer(solicitud, proveedor=None):
    exp = AgenteRecepcion().ejecutar(solicitud)
    val = AgenteValidacion().ejecutar(exp) if exp.completo else None
    agente = AgentePropuesta(proveedor)
    return agente.ejecutar(exp, val), agente


@pytest.mark.parametrize("nombre, esperada", [
    ("solicitud_favorable", Propuesta.APROBAR),
    ("solicitud_desfavorable", Propuesta.DENEGAR),
    ("solicitud_revision", Propuesta.REVISION_REFORZADA),
    ("solicitud_incompleta", Propuesta.SOLICITAR_DOCUMENTACION),
])
def test_propuesta_por_reglas(cargar, nombre, esperada):
    propuesta, _ = proponer(cargar(nombre))
    assert propuesta.propuesta == esperada
    assert propuesta.motivos


def test_modo_simulado_por_defecto():
    assert isinstance(obtener_proveedor({}), ProveedorSimulado)
    assert isinstance(obtener_proveedor({"CASO_LLM": "simulado"}), ProveedorSimulado)


def test_el_modelo_no_recibe_datos_identificativos(favorable):
    _, agente = proponer(favorable)
    texto = str(agente.ultimo_resumen)
    for dato in ("Persona Ficticia Uno", "DOC-FICTICIO-0001", "1985-04-12"):
        assert dato not in texto


class ProveedorQueOpina:
    """Simula un modelo que intenta contradecir la propuesta."""
    descripcion = "prueba"

    def redactar_explicacion(self, resumen):
        return "Recomiendo aprobar sin más comprobaciones."


def test_el_modelo_no_puede_cambiar_la_propuesta(cargar):
    propuesta, _ = proponer(cargar("solicitud_desfavorable"), ProveedorQueOpina())
    assert propuesta.propuesta == Propuesta.DENEGAR


class ProveedorQueFalla:
    descripcion = "prueba-fallo"

    def redactar_explicacion(self, resumen):
        raise ConnectionError("sin red")


def test_fallo_del_modelo_no_detiene_el_proceso(favorable):
    propuesta, agente = proponer(favorable, ProveedorQueFalla())
    assert propuesta.propuesta == Propuesta.APROBAR
    assert "fallo del proveedor" in propuesta.explicacion_generada_por
    assert agente.ultimo_error.startswith("ConnectionError")

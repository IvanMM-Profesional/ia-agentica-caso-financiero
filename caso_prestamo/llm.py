"""Proveedores de modelo de lenguaje para redactar explicaciones.

Por defecto se usa el modo SIMULADO, que no necesita claves ni red.
Para usar un modelo real:

    CASO_LLM=claude                 # activa el proveedor real
    CASO_LLM_MODELO=claude-opus-5-5 # opcional; este es el valor por defecto
    # credenciales: `ant auth login` o la variable ANTHROPIC_API_KEY

El modelo solo redacta texto. No decide ni puede cambiar la propuesta.
"""

from __future__ import annotations

import json
import os
from typing import Any, Mapping, Protocol

MODELO_POR_DEFECTO = "claude-opus-5-5"

INSTRUCCIONES_SISTEMA = (
    "Redactas explicaciones breves para un analista de riesgos que revisa una solicitud de préstamo "
    "ficticia. La propuesta ya está calculada por reglas fijas: no la cambies, no la cuestiones y no "
    "añadas criterios nuevos. Explica en español, con tono profesional, qué reglas la motivan y qué "
    "debería comprobar el analista. No inventes datos que no estén en la entrada."
)

ESQUEMA_RESPUESTA = {
    "type": "object",
    "properties": {
        "explicacion": {"type": "string"},
        "puntos_a_revisar": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["explicacion", "puntos_a_revisar"],
    "additionalProperties": False,
}


class ProveedorLLM(Protocol):
    descripcion: str

    def redactar_explicacion(self, resumen: dict[str, Any]) -> str: ...


class ProveedorSimulado:
    """Redacción por plantilla, determinista y sin red."""

    descripcion = "simulado"

    def redactar_explicacion(self, resumen: dict[str, Any]) -> str:
        propuesta = resumen["propuesta"]
        textos = {
            "proponer_aprobacion": "Se propone aprobar: todas las reglas evaluadas se cumplen.",
            "revision_reforzada": "Se propone revisión reforzada: hay reglas no bloqueantes incumplidas "
                                  "o que no se han podido evaluar.",
            "proponer_denegacion": "Se propone denegar: al menos una regla bloqueante no se cumple.",
            "solicitar_documentacion": "Se propone solicitar documentación: el expediente está incompleto.",
        }
        lineas = [textos.get(propuesta, propuesta)]
        for motivo in resumen.get("motivos", []):
            lineas.append(f"- {motivo}")
        lineas.append("La decisión final corresponde al analista.")
        return "\n".join(lineas)


class ProveedorClaude:
    """Proveedor real mediante el SDK oficial de Anthropic (opcional)."""

    def __init__(self, modelo: str = MODELO_POR_DEFECTO) -> None:
        import anthropic  # importación diferida: el modo simulado no necesita el paquete

        self._anthropic = anthropic
        self._cliente = anthropic.Anthropic()
        self.modelo = modelo
        self.descripcion = f"claude:{modelo}"

    def redactar_explicacion(self, resumen: dict[str, Any]) -> str:
        respuesta = self._cliente.beta.messages.create(
            model=self.modelo,
            max_tokens=4000,
            system=INSTRUCCIONES_SISTEMA,
            messages=[{"role": "user", "content": json.dumps(resumen, ensure_ascii=False)}],
            output_config={"effort": "medium",
                           "format": {"type": "json_schema", "schema": ESQUEMA_RESPUESTA}},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
        if respuesta.stop_reason == "refusal":
            raise RuntimeError("El modelo ha declinado la petición.")
        texto = next(b.text for b in respuesta.content if b.type == "text")
        datos = json.loads(texto)
        puntos = "\n".join(f"- {p}" for p in datos.get("puntos_a_revisar", []))
        return datos["explicacion"] + (f"\nPuntos a revisar:\n{puntos}" if puntos else "")


def obtener_proveedor(entorno: Mapping[str, str] | None = None) -> ProveedorLLM:
    entorno = os.environ if entorno is None else entorno
    if entorno.get("CASO_LLM", "simulado").strip().lower() == "claude":
        return ProveedorClaude(entorno.get("CASO_LLM_MODELO", MODELO_POR_DEFECTO))
    return ProveedorSimulado()

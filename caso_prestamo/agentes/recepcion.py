"""Agente 1 — Recepción.

Comprueba que la solicitud llega completa y bien formada antes de que nadie la valide.
No juzga la solicitud: solo decide si se puede pasar a validación.
"""

from __future__ import annotations

from typing import Any

from ..modelos import Expediente
from ..parametros import DOCUMENTOS_OBLIGATORIOS

CAMPOS_OBLIGATORIOS = {
    "solicitante": ("nombre", "id_documento", "fecha_nacimiento",
                    "ingresos_netos_mensuales_declarados", "deudas_mensuales"),
    "prestamo": ("importe", "plazo_meses", "finalidad", "tipo_interes_anual"),
}


class AgenteRecepcion:
    nombre = "agente_recepcion"

    def ejecutar(self, solicitud: dict[str, Any]) -> Expediente:
        faltantes: list[str] = []

        id_solicitud = str(solicitud.get("id_solicitud") or "").strip()
        if not id_solicitud:
            faltantes.append("id_solicitud")
            id_solicitud = "SIN-ID"
        if not solicitud.get("fecha_solicitud"):
            faltantes.append("fecha_solicitud")

        # RC-01: campos obligatorios
        for bloque, campos in CAMPOS_OBLIGATORIOS.items():
            datos_bloque = solicitud.get(bloque) or {}
            for campo in campos:
                if datos_bloque.get(campo) in (None, ""):
                    faltantes.append(f"{bloque}.{campo}")

        # RC-02: documentos obligatorios
        tipos = {d.get("tipo") for d in solicitud.get("documentos") or []}
        for tipo in DOCUMENTOS_OBLIGATORIOS:
            if tipo not in tipos:
                faltantes.append(f"documento:{tipo}")

        # RC-03: importes y plazos numéricos y positivos
        prestamo = solicitud.get("prestamo") or {}
        for campo in ("importe", "plazo_meses"):
            valor = prestamo.get(campo)
            if valor not in (None, "") and not (isinstance(valor, (int, float)) and valor > 0):
                faltantes.append(f"prestamo.{campo}:valor_no_valido")

        return Expediente(
            id_solicitud=id_solicitud,
            completo=not faltantes,
            faltantes=faltantes,
            datos=solicitud,
        )

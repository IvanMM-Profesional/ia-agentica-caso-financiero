"""Agente 2 — Validación documental y de reglas de negocio.

Aplica reglas deterministas y explícitas. Cada regla devuelve cumple, incumple o
no evaluable, con su severidad y los valores usados, para que el resultado se pueda
auditar y reproducir.
"""

from __future__ import annotations

from datetime import date
from typing import Any

from ..modelos import EstadoRegla, Expediente, ResultadoRegla, ResultadoValidacion, Severidad
from ..parametros import PARAMETROS, Parametros


def _fecha(valor: Any) -> date | None:
    try:
        return date.fromisoformat(str(valor))
    except (TypeError, ValueError):
        return None


def _edad(nacimiento: date, referencia: date) -> int:
    return referencia.year - nacimiento.year - ((referencia.month, referencia.day) < (nacimiento.month, nacimiento.day))


def cuota_mensual(importe: float, plazo_meses: int, tipo_anual: float) -> float:
    """Cuota de amortización francesa."""
    r = tipo_anual / 12
    if r == 0:
        return importe / plazo_meses
    return importe * r / (1 - (1 + r) ** -plazo_meses)


class AgenteValidacion:
    nombre = "agente_validacion"

    def __init__(self, parametros: Parametros = PARAMETROS) -> None:
        self.p = parametros

    def ejecutar(self, expediente: Expediente) -> ResultadoValidacion:
        s = expediente.datos
        referencia = _fecha(s.get("fecha_solicitud")) or date.today()
        sol = s["solicitante"]
        pre = s["prestamo"]
        docs = {d["tipo"]: d for d in s.get("documentos", [])}

        reglas = [
            self._rv01_identidad(docs.get("documento_identidad", {}), referencia),
            self._rv02_antiguedad(docs.get("justificante_ingresos", {}), referencia,
                                  "RV-02", "Justificante de ingresos con antigüedad máxima permitida",
                                  Severidad.REVISION),
            self._rv02_antiguedad(docs.get("extracto_bancario", {}), referencia,
                                  "RV-03", "Extracto bancario con antigüedad máxima permitida",
                                  Severidad.REVISION),
            self._rv04_ingresos(sol, docs.get("justificante_ingresos", {})),
            self._rv05_edad(sol, pre, referencia),
            self._rv06_endeudamiento(sol, pre, docs.get("justificante_ingresos", {})),
            self._rv07_limites(pre),
            self._rv08_finalidad(pre),
        ]
        return ResultadoValidacion(reglas=reglas)

    # --- reglas ---------------------------------------------------------------

    def _rv01_identidad(self, doc: dict[str, Any], ref: date) -> ResultadoRegla:
        caducidad = _fecha(doc.get("fecha_caducidad"))
        base = dict(id="RV-01", descripcion="Documento de identidad vigente en la fecha de solicitud",
                    severidad=Severidad.BLOQUEANTE)
        if caducidad is None:
            return ResultadoRegla(**base, estado=EstadoRegla.NO_EVALUABLE,
                                  detalle="Fecha de caducidad ausente o ilegible.")
        if caducidad < ref:
            return ResultadoRegla(**base, estado=EstadoRegla.INCUMPLE, detalle="Documento caducado.",
                                  valores={"fecha_caducidad": caducidad.isoformat()})
        return ResultadoRegla(**base, estado=EstadoRegla.CUMPLE, detalle="Documento vigente.",
                              valores={"fecha_caducidad": caducidad.isoformat()})

    def _rv02_antiguedad(self, doc: dict[str, Any], ref: date, id_regla: str, descripcion: str,
                         severidad: Severidad) -> ResultadoRegla:
        emision = _fecha(doc.get("fecha_emision"))
        base = dict(id=id_regla, descripcion=descripcion, severidad=severidad)
        if emision is None:
            return ResultadoRegla(**base, estado=EstadoRegla.NO_EVALUABLE,
                                  detalle="Fecha de emisión ausente o ilegible.")
        dias = (ref - emision).days
        valores = {"antiguedad_dias": dias, "maximo_dias": self.p.antiguedad_maxima_documento_dias}
        if dias < 0:
            return ResultadoRegla(**base, estado=EstadoRegla.NO_EVALUABLE,
                                  detalle="Fecha de emisión posterior a la solicitud.", valores=valores)
        if dias > self.p.antiguedad_maxima_documento_dias:
            return ResultadoRegla(**base, estado=EstadoRegla.INCUMPLE,
                                  detalle="Documento demasiado antiguo.", valores=valores)
        return ResultadoRegla(**base, estado=EstadoRegla.CUMPLE, detalle="Antigüedad correcta.", valores=valores)

    def _rv04_ingresos(self, sol: dict[str, Any], justificante: dict[str, Any]) -> ResultadoRegla:
        base = dict(id="RV-04", descripcion="Coherencia entre ingresos declarados y justificados",
                    severidad=Severidad.REVISION)
        justificados = justificante.get("ingresos_netos_mensuales")
        declarados = sol.get("ingresos_netos_mensuales_declarados")
        if not justificados or not declarados:
            return ResultadoRegla(**base, estado=EstadoRegla.NO_EVALUABLE,
                                  detalle="Falta el importe declarado o el justificado.")
        diferencia = abs(declarados - justificados) / justificados
        valores = {"diferencia_relativa": round(diferencia, 4), "tolerancia": self.p.tolerancia_ingresos}
        if diferencia > self.p.tolerancia_ingresos:
            return ResultadoRegla(**base, estado=EstadoRegla.INCUMPLE,
                                  detalle="Diferencia superior a la tolerancia.", valores=valores)
        return ResultadoRegla(**base, estado=EstadoRegla.CUMPLE, detalle="Ingresos coherentes.", valores=valores)

    def _rv05_edad(self, sol: dict[str, Any], pre: dict[str, Any], ref: date) -> ResultadoRegla:
        base = dict(id="RV-05", descripcion="Edad mínima en la solicitud y máxima al vencimiento",
                    severidad=Severidad.BLOQUEANTE)
        nacimiento = _fecha(sol.get("fecha_nacimiento"))
        if nacimiento is None:
            return ResultadoRegla(**base, estado=EstadoRegla.NO_EVALUABLE,
                                  detalle="Fecha de nacimiento ausente o ilegible.")
        edad = _edad(nacimiento, ref)
        edad_vencimiento = edad + (int(pre["plazo_meses"]) + 11) // 12
        valores = {"edad": edad, "edad_al_vencimiento": edad_vencimiento}
        if edad < self.p.edad_minima or edad_vencimiento > self.p.edad_maxima_al_vencimiento:
            return ResultadoRegla(**base, estado=EstadoRegla.INCUMPLE,
                                  detalle="Fuera del rango de edad del producto.", valores=valores)
        return ResultadoRegla(**base, estado=EstadoRegla.CUMPLE, detalle="Edad dentro del rango.", valores=valores)

    def _rv06_endeudamiento(self, sol: dict[str, Any], pre: dict[str, Any],
                            justificante: dict[str, Any]) -> ResultadoRegla:
        base = dict(id="RV-06", descripcion="Ratio de endeudamiento (cuota nueva + deudas) / ingresos justificados",
                    severidad=Severidad.BLOQUEANTE)
        ingresos = justificante.get("ingresos_netos_mensuales")
        if not ingresos:
            return ResultadoRegla(**base, estado=EstadoRegla.NO_EVALUABLE,
                                  detalle="Sin ingresos justificados no se puede calcular.")
        cuota = cuota_mensual(float(pre["importe"]), int(pre["plazo_meses"]), float(pre["tipo_interes_anual"]))
        ratio = (cuota + float(sol.get("deudas_mensuales") or 0)) / float(ingresos)
        valores = {"cuota_estimada": round(cuota, 2), "ratio": round(ratio, 4),
                   "objetivo": self.p.ratio_endeudamiento_objetivo, "maximo": self.p.ratio_endeudamiento_maximo}
        if ratio > self.p.ratio_endeudamiento_maximo:
            return ResultadoRegla(**base, estado=EstadoRegla.INCUMPLE,
                                  detalle="Ratio por encima del máximo admitido.", valores=valores)
        if ratio > self.p.ratio_endeudamiento_objetivo:
            return ResultadoRegla(id=base["id"], descripcion=base["descripcion"], severidad=Severidad.REVISION,
                                  estado=EstadoRegla.INCUMPLE,
                                  detalle="Ratio en la franja de revisión.", valores=valores)
        return ResultadoRegla(**base, estado=EstadoRegla.CUMPLE, detalle="Ratio dentro del objetivo.", valores=valores)

    def _rv07_limites(self, pre: dict[str, Any]) -> ResultadoRegla:
        base = dict(id="RV-07", descripcion="Importe y plazo dentro de los límites del producto",
                    severidad=Severidad.BLOQUEANTE)
        importe, plazo = float(pre["importe"]), int(pre["plazo_meses"])
        valores = {"importe": importe, "plazo_meses": plazo}
        dentro = (self.p.importe_minimo <= importe <= self.p.importe_maximo
                  and self.p.plazo_minimo_meses <= plazo <= self.p.plazo_maximo_meses)
        if not dentro:
            return ResultadoRegla(**base, estado=EstadoRegla.INCUMPLE,
                                  detalle="Fuera de los límites del producto.", valores=valores)
        return ResultadoRegla(**base, estado=EstadoRegla.CUMPLE, detalle="Dentro de los límites.", valores=valores)

    def _rv08_finalidad(self, pre: dict[str, Any]) -> ResultadoRegla:
        base = dict(id="RV-08", descripcion="Finalidad incluida en el catálogo del producto",
                    severidad=Severidad.REVISION)
        finalidad = pre.get("finalidad")
        if finalidad not in self.p.finalidades_admitidas:
            return ResultadoRegla(**base, estado=EstadoRegla.INCUMPLE,
                                  detalle="Finalidad no catalogada.", valores={"finalidad": finalidad})
        return ResultadoRegla(**base, estado=EstadoRegla.CUMPLE, detalle="Finalidad catalogada.",
                              valores={"finalidad": finalidad})

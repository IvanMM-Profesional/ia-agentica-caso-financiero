"""Parámetros de negocio del caso. Todos los valores son FICTICIOS y solo ilustrativos."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Parametros:
    importe_minimo: float = 3_000.0
    importe_maximo: float = 60_000.0
    plazo_minimo_meses: int = 12
    plazo_maximo_meses: int = 96
    edad_minima: int = 18
    edad_maxima_al_vencimiento: int = 75
    antiguedad_maxima_documento_dias: int = 90
    tolerancia_ingresos: float = 0.10          # diferencia admitida entre ingresos declarados y justificados
    ratio_endeudamiento_objetivo: float = 0.35  # hasta aquí, cumple
    ratio_endeudamiento_maximo: float = 0.40    # por encima, bloqueante; entre ambos, revisión
    finalidades_admitidas: tuple = ("vehiculo", "reforma_vivienda", "estudios", "consumo_general")


DOCUMENTOS_OBLIGATORIOS = ("documento_identidad", "justificante_ingresos", "extracto_bancario")

PARAMETROS = Parametros()

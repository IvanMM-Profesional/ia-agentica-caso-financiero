"""Uso:

    python -m caso_prestamo datos/ejemplos/solicitud_favorable.json
    python -m caso_prestamo datos/ejemplos/solicitud_desfavorable.json --revisor ANALISTA-01 --decision denegar

Sin --decision, el programa pide la decisión por teclado.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .flujo import decidir, procesar_solicitud
from .llm import obtener_proveedor
from .modelos import DecisionHumana
from .revision_humana import DecisionNoValida


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="caso_prestamo", description="Prototipo ficticio de solicitud de préstamo.")
    parser.add_argument("solicitud", type=Path, help="Archivo JSON con la solicitud ficticia")
    parser.add_argument("--revisor", help="Identificador de la persona que decide")
    parser.add_argument("--decision", choices=[d.value for d in DecisionHumana])
    parser.add_argument("--motivo", default="")
    parser.add_argument("--salida", type=Path, default=Path("salidas"), help="Carpeta del registro de auditoría")
    args = parser.parse_args(argv)

    solicitud = json.loads(args.solicitud.read_text(encoding="utf-8"))
    resultado = procesar_solicitud(solicitud, proveedor=obtener_proveedor())

    print(f"Solicitud: {resultado.expediente.id_solicitud}  (caso ficticio)")
    if resultado.validacion:
        for r in resultado.validacion.reglas:
            print(f"  [{r.estado.value:<12}] {r.id} ({r.severidad.value}) {r.descripcion}")
    print(f"\nPropuesta: {resultado.propuesta.propuesta.value}")
    print(resultado.propuesta.explicacion)
    print(f"(explicación generada por: {resultado.propuesta.explicacion_generada_por})\n")

    revisor = args.revisor or input("Identificador del revisor: ")
    decision = args.decision or input(f"Decisión ({', '.join(d.value for d in DecisionHumana)}): ")
    motivo = args.motivo if args.decision else (args.motivo or input("Motivo (obligatorio si se aparta de la propuesta): "))

    try:
        decidir(resultado, decision, revisor, motivo)
    except DecisionNoValida as exc:
        ruta = resultado.auditoria.guardar(args.salida)
        print(f"Decisión no registrada: {exc}\nAuditoría: {ruta}", file=sys.stderr)
        return 2

    ruta = resultado.auditoria.guardar(args.salida)
    print(f"Estado final: {resultado.estado}")
    print(f"Auditoría: {ruta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

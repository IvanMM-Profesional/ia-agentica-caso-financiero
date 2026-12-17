# 4. Puntos de control humano, auditoría y trazabilidad

## Puntos de control humano

| Punto | Qué decide la persona | Qué impide el sistema |
|---|---|---|
| Decisión final | Aprobar, denegar o devolver. | Cambiar el estado sin una persona identificada. |
| Apartarse de la propuesta | Puede hacerlo. | Hacerlo sin motivo escrito. |
| Revisión reforzada | Valora las reglas no bloqueantes incumplidas. | Cerrar sin motivo. |
| Excepción (aprobar frente a denegación) | Puede hacerlo con motivo. | Que pase desapercibida: queda marcada como `excepcion`. |
| Cambio de reglas | Lo aprueba el responsable del producto (fuera del prototipo). | Reglas implícitas: todas son código versionado con identificador. |

## Registro de auditoría

Cada solicitud genera `salidas/auditoria-<id>.json` con:

- **Cabecera:** identificador de la solicitud, versión del prototipo y versión del conjunto de reglas.
- **Eventos en orden.** Cada evento incluye:
  - `secuencia` y `momento` (UTC);
  - `actor`: agente, sistema o humano;
  - `accion` y `detalle`;
  - `huella_entrada`: SHA-256 de la entrada procesada. Permite demostrar qué datos se usaron sin copiarlos.
- **Encadenamiento:** cada evento guarda la huella del anterior (`huella_anterior`) y la suya (`huella`). La función `verificar_integridad` detecta eventos alterados, eliminados o reordenados.
- **Intentos rechazados:** las decisiones humanas no válidas también se registran (`decision_rechazada`).

Ejemplo abreviado:

```json
{
  "id_solicitud": "SOL-FICT-0003",
  "version_reglas": "RG-2026.12-ficticio",
  "eventos": [
    {"secuencia": 1, "actor": "agente_recepcion", "accion": "recepcion", "...": "..."},
    {"secuencia": 2, "actor": "agente_validacion", "accion": "validacion", "...": "..."},
    {"secuencia": 3, "actor": "agente_propuesta", "accion": "propuesta",
     "detalle": {"propuesta": "revision_reforzada", "explicacion_generada_por": "simulado"}},
    {"secuencia": 4, "actor": "humano", "accion": "decision_final",
     "detalle": {"decision": "aprobar", "revisor": "ANALISTA-01", "coincide_con_propuesta": false}}
  ]
}
```

## Trazabilidad

| Pregunta de auditoría | Dónde se responde |
|---|---|
| ¿Qué reglas se aplicaron y con qué versión? | Evento `validacion` y `version_reglas`. |
| ¿Qué valores produjeron cada resultado? | `valores` de cada regla. |
| ¿Quién decidió y por qué? | Evento `decision_final`. |
| ¿Intervino un modelo de lenguaje? ¿Cuál? | `explicacion_generada_por` del evento `propuesta`. |
| ¿Qué vio el modelo? | `huella_entrada` del evento `propuesta`: huella del resumen minimizado. |
| ¿Se ha modificado el registro? | `verificar_integridad`. |

## Limitaciones del prototipo

- **Almacenamiento:** el registro se guarda en archivo local. En producción iría a un almacén de solo anexado con control de acceso y retención definida.
- **Autenticación:** la identidad del revisor es un texto libre. En producción vendría del sistema de identidades.
- **Sellado de tiempo:** el encadenamiento detecta manipulaciones, pero no las impide ni sustituye a un sellado de tiempo cualificado.

# 3. Agentes: responsabilidades, entradas, reglas y resultados

> Todos los parámetros son **ficticios** y se definen en `caso_prestamo/parametros.py`.

## Agente 1 — Recepción

| Aspecto | Detalle |
|---|---|
| Responsabilidad | Comprobar que la solicitud está completa y bien formada. No valora la solicitud. |
| Entradas | Solicitud en JSON: solicitante, préstamo y lista de documentos. |
| Condición de ejecución | Siempre, al recibir una solicitud. |
| Reglas | **RC-01:** campos obligatorios presentes. **RC-02:** documentos obligatorios presentes (identidad, justificante de ingresos, extracto bancario). **RC-03:** importe y plazo numéricos y positivos. |
| Resultado esperado | Expediente `completo` o `incompleto`, con la lista de faltantes. |
| Si falla | La solicitud no pasa a validación; se propone solicitar documentación. |

## Agente 2 — Validación

| Aspecto | Detalle |
|---|---|
| Responsabilidad | Aplicar las reglas de negocio y documentales de forma determinista. |
| Entradas | Expediente completo del agente 1. |
| Condición de ejecución | Solo si el expediente está completo. |
| Resultado esperado | Una lista de reglas. Cada regla tiene estado (`cumple`, `incumple`, `no_evaluable`), severidad (`bloqueante`, `revision`), detalle y valores usados. |

| Regla | Descripción | Severidad | Parámetro (ficticio) |
|---|---|---|---|
| RV-01 | Documento de identidad vigente en la fecha de solicitud. | Bloqueante | — |
| RV-02 | Antigüedad del justificante de ingresos. | Revisión | ≤ 90 días |
| RV-03 | Antigüedad del extracto bancario. | Revisión | ≤ 90 días |
| RV-04 | Coherencia entre ingresos declarados y justificados. | Revisión | Diferencia ≤ 10 % |
| RV-05 | Edad mínima en la solicitud y máxima al vencimiento. | Bloqueante | 18 / 75 años |
| RV-06 | (Cuota nueva + deudas) / ingresos justificados. | Bloqueante si > 40 %; revisión si está entre 35 % y 40 % | 35 % / 40 % |
| RV-07 | Importe y plazo dentro de los límites del producto. | Bloqueante | 3.000–60.000; 12–96 meses |
| RV-08 | Finalidad incluida en el catálogo. | Revisión | Lista cerrada |

Una fecha ilegible o ausente da `no_evaluable`; el agente nunca supone el valor.

## Agente 3 — Propuesta de decisión

| Aspecto | Detalle |
|---|---|
| Responsabilidad | Calcular la propuesta con reglas fijas y preparar una explicación para el analista. |
| Entradas | Expediente y resultado de validación. |
| Condición de ejecución | Siempre, tras la recepción y la validación. |
| Regla de propuesta | 1. Algún bloqueante incumplido → `proponer_denegacion`. 2. Si no, alguna regla de revisión incumplida o no evaluable → `revision_reforzada`. 3. Si no → `proponer_aprobacion`. 4. Expediente incompleto → `solicitar_documentacion`. |
| Uso del modelo de lenguaje | Opcional y solo para **redactar** la explicación. Recibe un resumen sin nombre, documento ni fecha de nacimiento. No puede cambiar la propuesta. |
| Resultado esperado | Propuesta, motivos, explicación y origen de la explicación (simulado o modelo). |
| Si falla el modelo | Explicación por plantilla. Se audita el error y el proceso no se detiene. |

## Control humano final

| Aspecto | Detalle |
|---|---|
| Responsabilidad | Decidir: `aprobar`, `denegar` o `devolver_documentacion`. |
| Requisitos | Revisor identificado. Motivo obligatorio si la decisión se aparta de la propuesta o si la propuesta es de revisión reforzada. |
| Marcas | `coincide_con_propuesta`; `excepcion` cuando se aprueba frente a una propuesta de denegación. |
| Resultado esperado | Estado final: `aprobada`, `denegada` o `pendiente_documentacion`. |

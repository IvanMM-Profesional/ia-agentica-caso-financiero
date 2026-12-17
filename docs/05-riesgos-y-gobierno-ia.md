# 5. Riesgos y gobierno de la IA

## Mapa de riesgos

| Riesgo | Ejemplo | Mitigación en el diseño |
|---|---|---|
| Decisión automatizada sin supervisión | El sistema deniega sin intervención humana. | La decisión final es siempre humana y queda identificada. |
| Opacidad del criterio | No se sabe por qué se propuso denegar. | Reglas explícitas con identificador, severidad y valores usados. |
| Alucinación del modelo | El modelo inventa un dato o una norma. | El modelo solo redacta. La propuesta la calculan reglas fijas y la explicación se marca con su origen. |
| El modelo contradice la propuesta | La explicación recomienda lo contrario. | La propuesta no depende del texto; una prueba automática lo verifica. |
| Exposición de datos personales | Envío de identificación a un proveedor externo. | Resumen minimizado sin nombre, documento ni fecha de nacimiento, verificado con una prueba. Modo simulado por defecto. |
| Dependencia del proveedor | Caída o cambio del modelo. | Degradación a plantilla. Modelo configurable por variable de entorno. Origen auditado. |
| Sesgo en reglas | Un umbral perjudica a un colectivo. | Reglas versionadas y revisables. Las variables y umbrales son visibles para validación por negocio y cumplimiento. |
| Deriva del proceso | Los analistas aceptan siempre la propuesta. | Indicador de coincidencia (`coincide_con_propuesta`) para seguimiento y muestreo. |
| Manipulación del registro | Edición posterior de una decisión. | Encadenamiento de huellas y verificación de integridad. |

## Gobierno

- **Propiedad:**
  - las reglas pertenecen a negocio;
  - el prototipo, a tecnología;
  - la validación de umbrales, a riesgos y cumplimiento.
- **Cambio controlado:** toda modificación de reglas cambia `VERSION_REGLAS` y debe superar la batería de pruebas.
- **Seguimiento recomendado:**
  - tasa de coincidencia entre propuesta y decisión;
  - número de excepciones;
  - motivos más frecuentes;
  - tasa de explicaciones generadas por plantilla (fallo del modelo).
- **Revisión periódica:** muestreo de expedientes cerrados por una segunda persona.

## Reglamento Europeo de Inteligencia Artificial

> Sección **descriptiva**. No constituye asesoramiento ni opinión legal. Se debe consultar siempre el texto vigente y a los equipos jurídicos y de cumplimiento.

El Reglamento (UE) 2024/1689, conocido como Reglamento de Inteligencia Artificial, establece obligaciones según el nivel de riesgo de los sistemas de IA.

- **Sistemas de alto riesgo:** el anexo III incluye los sistemas destinados a evaluar la solvencia de personas físicas o a establecer su calificación crediticia, con excepciones como la detección de fraude financiero. Un sistema que puntuara o decidiera la concesión de este préstamo podría quedar en esa categoría.
- **Obligaciones para los sistemas de alto riesgo**, entre otras:
  - gestión de riesgos;
  - gobernanza de los datos;
  - documentación técnica;
  - registro automático de eventos;
  - transparencia hacia quien los despliega;
  - **supervisión humana**;
  - precisión, solidez y ciberseguridad.
- **Responsables del despliegue:** asumen obligaciones propias, como el uso conforme a las instrucciones, la supervisión humana por personas competentes y la conservación de registros. En determinados casos, incluidos ciertos usos de evaluación de solvencia, deben hacer una evaluación de impacto en los derechos fundamentales.
- **Calendario:** el Reglamento se aplica de forma escalonada desde su entrada en vigor en 2024. Las fechas de las obligaciones de alto riesgo han sido objeto de propuestas de ajuste, por lo que se debe verificar el calendario vigente.

### Cómo se refleja en este caso

| Elemento del Reglamento | Reflejo en el prototipo |
|---|---|
| Supervisión humana | Decisión final humana obligatoria, con motivo cuando se aparta de la propuesta. |
| Registro de eventos | Auditoría JSON encadenada por solicitud. |
| Transparencia y documentación | Reglas documentadas (`docs/03`) y origen de cada explicación. |
| Gobernanza de datos | Minimización de los datos enviados al modelo. |
| Solidez | Degradación segura ante fallos del modelo y batería de pruebas automáticas. |

El prototipo **no puntúa ni decide** con IA: el modelo de lenguaje solo redacta. Aun así, el proceso pertenece a un ámbito sensible y se ha diseñado aplicando los mismos controles que exigiría un sistema de alto riesgo.

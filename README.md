# IA agéntica en un proceso financiero: caso de estudio

> *Caso de consultoría: rediseño de un proceso ficticio de solicitud de préstamo con tres agentes de IA y una decisión humana final obligatoria.*
> *Incluye los mapas del proceso actual y del rediseñado, las reglas de negocio, notas de gobierno de la IA y un prototipo en Python probado, con un registro de auditoría en JSON que delata cualquier manipulación.*

**Caso ficticio.** El proceso, la entidad, las personas, los documentos y los parámetros de negocio son inventados y solo sirven para ilustrar el enfoque.

---

## Resumen

Este caso rediseña la tramitación de una solicitud de préstamo personal con revisión documental. Tres agentes hacen el trabajo mecánico:
- **Recepción:** comprueba que la solicitud está completa;
- **Validación:** aplica las reglas de negocio;
- **Propuesta:** calcula la propuesta de decisión.

**La decisión final la toma siempre una persona identificada**, y cada paso queda en un registro de auditoría verificable.

El repositorio incluye la documentación de consultoría y un prototipo en Python funcional y probado.

## Problema

En el proceso actual (ficticio):
- un analista revisa a mano la documentación, calcula el endeudamiento en una hoja de cálculo y aplica las normas del producto de memoria;
- la documentación incompleta se detecta tarde;
- el criterio varía entre analistas;
- la justificación de las decisiones es débil ante una auditoría.

Detalle en [docs/01-proceso-actual-as-is.md](docs/01-proceso-actual-as-is.md).

## Solución

- **Separación de responsabilidades:** los agentes comprueban y proponen; la persona decide.
- **Reglas explícitas y deterministas** (RC-01 a RC-03, RV-01 a RV-08), con severidad y valores usados en cada resultado.
- **El modelo de lenguaje es opcional y solo redacta la explicación.** No decide, no puede cambiar la propuesta y no recibe datos identificativos.
- **Registro de auditoría JSON encadenado con huellas SHA-256**, que detecta cualquier manipulación posterior.
- **Funciona sin claves:** el modo simulado está activo por defecto.

Detalle en [docs/02-proceso-redisenado-to-be.md](docs/02-proceso-redisenado-to-be.md) y [docs/03-agentes-y-reglas.md](docs/03-agentes-y-reglas.md).

## Arquitectura

```mermaid
flowchart LR
    S[Solicitud JSON] --> R[Agente Recepción]
    R -->|completa| V[Agente Validación<br/>reglas RV-01..RV-08]
    R -->|incompleta| P
    V --> P[Agente Propuesta<br/>reglas fijas]
    P -. resumen sin<br/>identificación .-> M[Modelo de lenguaje<br/>opcional, solo redacta]
    M -. explicación .-> P
    P --> H{Decisión humana}
    H --> E[Estado final]
    R & V & P & H -. eventos .-> A[(Auditoría JSON<br/>encadenada)]
```

| Módulo | Función |
|---|---|
| `caso_prestamo/agentes/recepcion.py` | Completitud y formato (RC-01 a RC-03). |
| `caso_prestamo/agentes/validacion.py` | Reglas de negocio y documentales (RV-01 a RV-08). |
| `caso_prestamo/agentes/propuesta.py` | Propuesta por reglas fijas y resumen minimizado para el modelo. |
| `caso_prestamo/llm.py` | Proveedor simulado (por defecto) y proveedor real opcional. |
| `caso_prestamo/revision_humana.py` | Validación de la decisión humana. |
| `caso_prestamo/auditoria.py` | Registro encadenado y verificación de integridad. |
| `caso_prestamo/flujo.py` | Orquestación del proceso. |

## Supervisión humana y control

- **Decisión final humana:** ninguna solicitud cambia de estado sin una decisión registrada por una persona identificada.
- **Motivo obligatorio** cuando la persona se aparta de la propuesta o cuando la propuesta es de revisión reforzada.
- **Marca de excepción:** las aprobaciones frente a una propuesta de denegación quedan marcadas como excepción.
- **Intentos rechazados:** los intentos de decisión no válidos también se auditan.
- **Verificación del registro:** `verificar_integridad` detecta eventos alterados, eliminados o reordenados.

Detalle en [docs/04-control-humano-auditoria.md](docs/04-control-humano-auditoria.md). Riesgos, gobierno y una nota descriptiva sobre el Reglamento Europeo de IA en [docs/05-riesgos-y-gobierno-ia.md](docs/05-riesgos-y-gobierno-ia.md).

## Calidad y pruebas

```powershell
python -m pip install pytest
python -m pytest
```

40 pruebas automáticas, todas en verde:

| Archivo | Qué cubre |
|---|---|
| `test_recepcion.py` | Completitud, documentos, campos y valores no válidos. |
| `test_validacion.py` | Cada regla RV, cálculo de cuota y reproducibilidad. |
| `test_propuesta.py` | Propuesta por reglas, modo simulado por defecto, minimización de datos, que el modelo no pueda cambiar la propuesta y degradación ante fallos del modelo. |
| `test_revision_humana.py` | Revisor obligatorio, motivo obligatorio y marca de excepción. |
| `test_flujo_auditoria.py` | Flujo completo, auditoría de intentos rechazados, detección de manipulación y línea de órdenes. |

## Uso

```powershell
# Modo simulado (sin claves ni red)
python -m caso_prestamo datos/ejemplos/solicitud_favorable.json
python -m caso_prestamo datos/ejemplos/solicitud_desfavorable.json --revisor ANALISTA-01 --decision denegar
```

Ejemplos incluidos, todos ficticios:

| Archivo | Propuesta esperada |
|---|---|
| `solicitud_favorable.json` | Aprobación |
| `solicitud_desfavorable.json` | Denegación por endeudamiento |
| `solicitud_revision.json` | Revisión reforzada por ingresos incoherentes |
| `solicitud_incompleta.json` | Solicitar documentación |

### Modelo de lenguaje real (opcional)

```powershell
python -m pip install anthropic
$env:CASO_LLM = "claude"
# Opcional: $env:CASO_LLM_MODELO = "claude-opus-5-5"
# Credenciales: inicio de sesión con `ant auth login` o la variable ANTHROPIC_API_KEY
python -m caso_prestamo datos/ejemplos/solicitud_revision.json
```

El repositorio no incluye ninguna clave. Sin la variable `CASO_LLM=claude`, el prototipo no hace ninguna llamada de red.

## Tecnología

- Python 3.10 o superior, solo con la biblioteca estándar en modo simulado.
- pytest.
- SDK oficial de Anthropic, opcional.
- Mermaid para los diagramas.

## Estado

**Versión 1.0.0:**
- prototipo completo para el caso ficticio;
- 40 pruebas en verde en modo simulado;
- el proveedor de modelo real está implementado pero no se ha ejecutado contra la API en este repositorio.

No es un sistema de concesión de crédito y no debe usarse con datos reales.

## Contacto

Iván Miura Márquez · Barcelona
[LinkedIn](https://www.linkedin.com/in/iv%C3%A1n-miura-m%C3%A1rquez-92314843b) · ivanmiuramarquez@gmail.com

Licencia: [MIT](LICENSE).

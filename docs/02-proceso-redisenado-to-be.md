# 2. Proceso rediseñado con agentes (TO-BE)

> Proceso **ficticio**. Los parámetros de negocio son ilustrativos.

## Principios de diseño

1. **Las comprobaciones mecánicas las hacen agentes; la decisión la toma una persona.**
2. **Las reglas son explícitas, versionadas y deterministas.** El modelo de lenguaje no decide ni puntúa.
3. **Todo queda registrado** en un registro de auditoría a prueba de manipulación.
4. **Minimización de datos:** el modelo de lenguaje, cuando se usa, no recibe datos identificativos.
5. **Degradación segura:** si el modelo de lenguaje falla, el proceso continúa con una explicación por plantilla.

## Flujo

```mermaid
flowchart TD
    A[Solicitud y documentos] --> R[Agente 1: Recepción<br/>completitud y formato]
    R --> C{¿Completa?}
    C -- No --> P0[Agente 3: Propuesta<br/>«solicitar documentación»]
    C -- Sí --> V[Agente 2: Validación<br/>reglas RV-01 a RV-08]
    V --> P[Agente 3: Propuesta<br/>reglas fijas + explicación]
    P0 --> H
    P --> H{Control humano<br/>analista identificado}
    H -- Coincide con la propuesta --> F[Estado final]
    H -- Se aparta --> M[Motivo obligatorio<br/>y marca de excepción]
    M --> F
    R -. evento .-> L[(Registro de auditoría<br/>JSON encadenado)]
    V -. evento .-> L
    P -. evento .-> L
    H -. evento .-> L
```

## Secuencia entre agentes

```mermaid
sequenceDiagram
    participant S as Solicitud
    participant R as Agente Recepción
    participant V as Agente Validación
    participant P as Agente Propuesta
    participant M as Modelo de lenguaje (opcional)
    participant A as Analista
    participant L as Auditoría
    S->>R: datos y documentos
    R->>L: expediente (completo / faltantes)
    R->>V: expediente completo
    V->>L: resultado por regla
    V->>P: resultado de validación
    P->>P: propuesta por reglas fijas
    P->>M: resumen minimizado (sin identificación)
    M-->>P: explicación redactada
    P->>L: propuesta y explicación
    P->>A: propuesta, motivos y explicación
    A->>L: decisión, revisor y motivo
```

## Indicadores objetivo (ilustrativos)

| Indicador | AS-IS | Objetivo TO-BE |
|---|---|---|
| Devoluciones por documentación detectadas en la entrada | Tardía | 100 % en la recepción |
| Decisiones con justificación estructurada | 20 % | 100 % |
| Tiempo del analista en comprobaciones mecánicas | 60 % | < 20 % |
| Decisiones apartadas de la propuesta sin motivo | Sin medición | 0 (bloqueado por diseño) |

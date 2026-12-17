# 1. Proceso actual (AS-IS)

> Proceso **ficticio**, construido con fines ilustrativos. No describe el procedimiento de ninguna entidad concreta.

## Descripción

Una entidad financiera ficticia recibe solicitudes de préstamo personal por canal digital y en oficina. Un equipo de analistas revisa cada solicitud a mano y decide.

```mermaid
flowchart TD
    A[Cliente presenta solicitud<br/>y documentos] --> B[Gestor registra la solicitud<br/>en el sistema]
    B --> C{¿Documentación<br/>completa?}
    C -- No --> D[Gestor reclama documentos<br/>por correo o teléfono]
    D --> A
    C -- Sí --> E[Analista revisa documentos<br/>uno a uno]
    E --> F[Analista calcula endeudamiento<br/>en hoja de cálculo]
    F --> G[Analista consulta normas<br/>del producto]
    G --> H{Decisión}
    H -- Aprobar --> I[Comunicación al cliente]
    H -- Denegar --> I
    H -- Dudas --> J[Escalado a responsable]
    J --> H
```

## Problemas observados (hipótesis del caso)

| Problema | Efecto |
|---|---|
| La completitud se comprueba al final de la cadena | Idas y vueltas con el cliente; plazos largos. |
| Las reglas se aplican de memoria o con hojas de cálculo personales | Resultados distintos según el analista. |
| El cálculo del endeudamiento es manual | Errores de transcripción. |
| La justificación de la decisión queda en notas libres | Trazabilidad débil ante auditoría interna o reclamaciones. |
| No hay separación entre comprobación objetiva y juicio experto | El analista dedica la mayor parte del tiempo a tareas mecánicas. |

## Indicadores de partida (valores ficticios para el caso)

| Indicador | Valor ilustrativo |
|---|---|
| Tiempo medio desde la recepción hasta la decisión | 4 días hábiles |
| Solicitudes devueltas por documentación incompleta | 30 % |
| Tiempo del analista dedicado a comprobaciones mecánicas | 60 % |
| Decisiones con justificación estructurada | 20 % |

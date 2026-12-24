# Listas de espera no GES · Del informe al indicador

[Inicio](../README.md) · [Informes](../fuentes.txt) · [SQL](../analisis.sql) · [Pruebas](../tests/test_datos.py)

## Flujo de datos

```mermaid
flowchart LR
    A[Cinco informes del MINSAL] --> B[Verificar SHA-256]
    B --> C[Extraer tablas 12 y 18]
    C --> D[Normalizar nombres y validar totales]
    D --> E[SQLite]
    E --> F[espera.csv]
    E --> G[anual.csv]
    E --> H[datos.js]
    H --> I[Panel]
```

El archivo fuentes.txt sigue el mismo orden cronológico que sha256.txt y FECHAS en generar.py. Se conservan cinco cortes entre junio de 2025 y junio de 2026. Cada combinación de fecha y prestación contiene 29 servicios y una fila nacional.

## Diccionario

| Archivo | Campo | Definición |
|---|---|---|
| espera.csv | fecha | Día de corte en formato AAAA-MM-DD. No corresponde a la fecha de descarga. |
| Ambos CSV | tipo | CNE para consultas nuevas de especialidad e IQ para intervenciones quirúrgicas. |
| Ambos CSV | servicio | Nombre normalizado del Servicio de Salud. Chile identifica la fila nacional publicada. |
| Ambos CSV | registros | Número entero de solicitudes pendientes al corte. Una persona puede tener varias. |
| Ambos CSV | dias | Mediana publicada de los días de espera de las solicitudes pendientes. |
| anual.csv | variacion, porcentaje | Registros de junio de 2026 menos junio de 2025, en solicitudes y como porcentaje del valor inicial redondeado a un decimal. |
| anual.csv | cambio_dias | Mediana final menos mediana inicial, en días. |
| anual.csv | diferencia_chile | Mediana local menos mediana nacional de la misma prestación en junio de 2026. |

Los saldos trimestrales no se suman entre sí. El total de Chile se excluye al sumar servicios. Para la mediana nacional se conserva el valor del informe porque las medianas locales no se pueden agregar de esa forma.

## Verificación

Desde la raíz, con Python 3.11, ejecuta `python3 -m unittest discover -s tests -v`. GitHub Actions usa los datos versionados y una tabla sintética para probar la extracción sin conexión al MINSAL. Verifica los diez totales, las claves, las medianas no negativas, el contenido del panel y las 60 comparaciones de SQLite.

Para repetir la extracción completa, instala curl y pdftotext de Poppler y ejecuta `python3 generar.py`. Revisa las diferencias con `git diff -- espera.csv anual.csv datos.js`. Si una huella cambia, compara primero el informe, su fecha y las tablas. Un cambio de diseño puede partir nombres de servicios entre líneas. Un corte nuevo requiere revisar también la comparación anual, los rótulos y los textos del panel.

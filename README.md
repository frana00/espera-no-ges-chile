# Listas de espera no GES en Chile

[![Calidad de datos](https://github.com/frana00/espera-no-ges-chile/actions/workflows/calidad.yml/badge.svg?branch=main)](https://github.com/frana00/espera-no-ges-chile/actions/workflows/calidad.yml) · [Arquitectura y diccionario](docs/guia.md) · [Pruebas](tests/)

**Si baja la mediana de espera, ¿la lista de cirugías va mejor?**

No basta con ese dato. Entre junio de 2025 y junio de 2026, la mediana nacional bajó de 297 a 277 días, pero las solicitudes quirúrgicas pendientes aumentaron un **15,3 %**.

**[Abrir el panel interactivo](https://frana00.github.io/espera-no-ges-chile/)** · [Python](generar.py) · [SQL](analisis.sql) · [Serie trimestral](espera.csv) · [Comparación anual](anual.csv)

[![Panel de Chile. El volumen de cirugías pendientes aumenta en los cinco cortes y la mediana de espera alcanza su mínimo en diciembre de 2025.](panel.png)](https://frana00.github.io/espera-no-ges-chile/)

## Las preguntas y lo que encontré

| Prestación | Pendientes en junio 2025 | Pendientes en junio 2026 | Cambio anual | Mediana en días |
|---|---:|---:|---:|---:|
| Cirugías | 412.596 | 475.553 | +62.957 | 297 → 277 |
| Consultas nuevas de especialidad | 2.699.409 | 2.513.508 | −185.901 | 264 → 237 |

### ¿La mejora fue constante?

No. La mediana quirúrgica llegó a 251 días en diciembre de 2025 y volvió a subir 26 días en el último semestre. Con solo los extremos del año se pierde ese repunte.

### ¿En qué servicios empeoraron las dos medidas?

En **9 de los 29 Servicios de Salud** aumentaron las solicitudes quirúrgicas pendientes y la mediana. En otros 14 aumentaron las solicitudes y bajó la mediana. Para ver los nueve casos, elige *Cirugías → Mostrar → Más registros y mayor mediana* en el panel.

**Coquimbo** tuvo el mayor incremento en la mediana quirúrgica, de 280 a 340 días. Al cierre quedó 63 días por encima del país.

### ¿Qué servicio investigaría primero?

**Los Ríos** pasó de 7.949 a 17.418 registros quirúrgicos (+119,1 %). La mediana bajó hasta 189 días en diciembre y luego llegó a 279 en junio. Mirar solo los dos días de diferencia frente a Chile ocultaría el cambio local.

## Mi conclusión

Miraría siempre las dos medidas juntas, cuántas solicitudes quedan y cuánto llevan esperando. Empezaría por los nueve servicios donde ambas aumentaron. En Los Ríos revisaría las entradas y salidas por especialidad y posibles cambios de registro.

**Lo que no puedo afirmar.** Estos cortes muestran lo que quedaba pendiente. Por sí solos no permiten atribuir el cambio a demanda, capacidad o depuración administrativa.

## Reproducir el análisis

Con Python 3.10 o superior, curl y pdftotext de Poppler, desde la raíz del repositorio:

```sh
python3 generar.py
python3 -m unittest
```

El script descarga los cinco PDF a una caché local, verifica las huellas SHA-256 y extrae las tablas 12 y 18. Normaliza nombres partidos entre líneas, espacios y la abreviatura Valparaíso-SA. Comprueba que los mismos 29 servicios estén presentes y que sus registros sumen el total publicado en cada tabla. SQLite compara cada corte con el de doce meses antes. Abre index.html en tu navegador para explorar el resultado sin servidor.

**Unidad de análisis.** Cada fila de espera.csv representa una combinación de fecha de corte, tipo de atención (IQ o CNE) y Servicio de Salud o Chile. Son 300 filas, incluidas 10 nacionales. Hay que excluir Chile al sumar servicios. Una persona puede tener varias solicitudes y la misma solicitud puede aparecer en distintos cortes. Los servicios son redes asistenciales, no necesariamente regiones.

**Indicadores.** registros cuenta solicitudes pendientes y dias es la mediana de días transcurridos al corte. La mediana nacional se toma directamente del MINSAL. No predice la espera de una persona nueva. En anual.csv, variacion y cambio_dias son diferencias frente a junio de 2025, porcentaje divide la variación por los registros iniciales y diferencia_chile compara la mediana local con la nacional en junio de 2026.

## Fuentes

Ministerio de Salud de Chile, Subsecretaría de Redes Asistenciales. Informes Glosa 06, SIGTE. Tabla 12 para consultas nuevas de especialidad y tabla 18 para intervenciones quirúrgicas. Análisis independiente de información pública agregada.

- [Junio 2025 · PDF](https://www.minsal.cl/wp-content/uploads/2021/05/Glosa-6-letra-a-b-c-d-i-j-comun-a-la-partida-2do-trimestre.pdf)
- [Septiembre 2025 · PDF](https://www.minsal.cl/wp-content/uploads/2025/11/1764018133827_Glosa-06-LE-III-trimestre-2025.pdf)
- [Diciembre 2025 · PDF](https://www.minsal.cl/wp-content/uploads/2026/02/Glosa-06-LE-IV-trimestre.pdf)
- [Marzo 2026 · PDF](https://www.minsal.cl/wp-content/uploads/2026/07/Glosa-06-letra-a-b-c-i-j-k-comun-a-la-partida-1er-trimestre-1.pdf)
- [Junio 2026 · PDF](https://www.minsal.cl/wp-content/uploads/2026/08/Glosa-06-LE-II-trimestre.pdf)

El [catálogo del Observatorio Público](https://observatoriopublico.cl/salud/lista-espera/) facilitó la localización de los informes. Los datos se extrajeron de los PDF del MINSAL.

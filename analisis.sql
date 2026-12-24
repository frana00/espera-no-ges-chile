-- Cada fila es un corte. No sumar saldos de distintos trimestres.
CREATE TABLE espera (
  fecha TEXT NOT NULL, tipo TEXT NOT NULL, servicio TEXT NOT NULL,
  registros INTEGER CHECK(registros > 0), dias INTEGER CHECK(dias >= 0),
  PRIMARY KEY(fecha, tipo, servicio)
);

CREATE VIEW anual AS
SELECT b.tipo, b.servicio, b.registros, b.dias,
       b.registros - a.registros AS variacion,
       ROUND(100.0 * (b.registros - a.registros) / a.registros, 1) AS porcentaje,
       b.dias - a.dias AS cambio_dias,
       b.dias - pais.dias AS diferencia_chile
FROM espera b
JOIN espera a ON a.tipo=b.tipo AND a.servicio=b.servicio
             AND a.fecha=date(b.fecha,'-1 year')
JOIN espera pais ON pais.tipo=b.tipo AND pais.fecha=b.fecha AND pais.servicio='Chile'
WHERE b.fecha='2026-06-30';

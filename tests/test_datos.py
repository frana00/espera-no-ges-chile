import csv
import json
import sqlite3
from generar import FECHAS, ROOT, tabla
import unittest



def leer(nombre):
    with (ROOT / nombre).open(encoding='utf8') as archivo:
        return list(csv.DictReader(archivo))


class Datos(unittest.TestCase):
    def test_cortes(self):
        filas = leer('espera.csv')
        self.assertEqual(len(filas), 300)
        self.assertEqual(len({(r['fecha'],r['tipo'],r['servicio']) for r in filas}),300)
        for tipo in ['IQ','CNE']:
            for fecha in {r['fecha'] for r in filas}:
                corte = {r['servicio']:int(r['registros']) for r in filas
                         if r['tipo']==tipo and r['fecha']==fecha}
                total = corte.pop('Chile')
                self.assertEqual(len(corte),29)
                self.assertEqual(sum(corte.values()),total)

    def test_resultados(self):
        filas = leer('anual.csv')
        self.assertEqual(len(filas),60)
        for tipo, delta, dias, ambos in [('IQ',62957,-20,9),('CNE',-185901,-27,3)]:
            serie = [r for r in filas if r['tipo']==tipo]
            chile = next(r for r in serie if r['servicio']=='Chile')
            self.assertEqual(int(chile['variacion']),delta)
            self.assertEqual(int(chile['cambio_dias']),dias)
            self.assertEqual(sum(int(r['variacion'])>0 and int(r['cambio_dias'])>0
                                 for r in serie if r['servicio']!='Chile'),ambos)

    def test_serie_y_panel(self):
        publicado = (ROOT / 'datos.js').read_text().split('const datos = ', 1)[1]
        serie, resto = publicado.split(';\nconst fuentes = ')
        self.assertEqual(json.loads(resto.strip().rstrip(';')), (ROOT / 'fuentes.txt').read_text().splitlines())
        filas = leer('espera.csv')
        self.assertEqual(sorted({r['fecha'] for r in filas}), FECHAS)
        servicios = {r['servicio'] for r in filas}
        self.assertEqual(len(servicios), 30)
        for r in filas:
            r['dias'], r['registros'] = int(r['dias']), int(r['registros'])
            self.assertGreaterEqual(r['dias'], 0)
            self.assertGreater(r['registros'], 0)
        self.assertEqual(json.loads(serie), filas)

    def test_sql_reproduce_comparacion(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.row_factory = sqlite3.Row
        db.executescript((ROOT / 'analisis.sql').read_text())
        db.executemany('INSERT INTO espera VALUES (:fecha,:tipo,:servicio,:registros,:dias)', leer('espera.csv'))
        calculo = db.execute('SELECT * FROM anual ORDER BY tipo,servicio')
        self.assertEqual([{k:str(r[k]) for k in r.keys()} for r in calculo],
                         sorted(leer('anual.csv'), key=lambda r:(r['tipo'],r['servicio'])))

    def test_extraccion_y_errores(self):
        # Muestra sintética con un rótulo partido como en la tabla de marzo.
        lineas = [f'Servicio {i} 1.000 900 1,11 110 100' for i in range(28)]
        lineas.append('Valparaíso - San\n 1.000 900 1,11 110 100\nAntonio')
        lineas.append('Total General 29.000 26100 1,11 110 100')
        texto = 'Tabla 18.\n' + '\n'.join(lineas) + '\nFuente: ejemplo'
        self.assertEqual(tabla(texto,18)['Valparaíso-San Antonio'], (1000,100))
        for error in [texto.replace('29.000','28.000'), texto.replace('Servicio 2 ', 'Servicio 1 ')]:
            with self.assertRaises(ValueError):
                tabla(error,18)

import csv
import unittest
from pathlib import Path


def leer(nombre):
    with Path(__file__).with_name(nombre).open(encoding='utf8') as archivo:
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

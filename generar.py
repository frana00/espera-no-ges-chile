"""Ejecutar con Python 3.10+ y pdftotext (Poppler)."""
import csv
import hashlib
import json
import re
import sqlite3
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / '.cache'
FECHAS = ['2025-06-30','2025-09-30','2025-12-31','2026-03-31','2026-06-30']
FILA = re.compile(r'(.+?) ([\d.]+) [\d.]+ \d,\d+ \d+ (\d+)$')


def tabla(texto, numero):
    bloque = texto.split(f'Tabla {numero}.')[-1].split('Fuente:')[0]
    # En marzo de 2026 dos rótulos de la tabla 18 quedan en tres líneas.
    for inicio, fin in [('Valparaíso - San','Antonio'),('Viña del Mar -','Quillota')]:
        bloque = re.sub(inicio + r'\s*\n\s*([\d., ]+)\n\s*' + fin,
                        inicio + ' ' + fin + r' \1', bloque)
    datos = {}
    for linea in bloque.splitlines():
        m = FILA.fullmatch(' '.join(linea.split()))
        if not m:
            continue
        nombre, n, dias = m.groups()
        nombre = nombre.replace(' - ', '-').replace('Valparaíso-SA', 'Valparaíso-San Antonio')
        if nombre.startswith('Total'):
            nombre = 'Chile'
        if nombre in datos:
            raise ValueError(f'Duplicado: {nombre}')
        datos[nombre] = (int(n.replace('.', '')), int(dias))
    if len(datos) != 30 or sum(v[0] for k,v in datos.items() if k != 'Chile') != datos['Chile'][0]:
        raise ValueError(f'Revisar tabla {numero}: {len(datos)} filas, {datos.get("Chile")}')
    return datos


def guardar(consulta, archivo):
    with (ROOT / archivo).open('w', encoding='utf8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow([c[0] for c in consulta.description])
        w.writerows(consulta)


def main():
    CACHE.mkdir(exist_ok=True)
    db = sqlite3.connect(':memory:')
    db.executescript((ROOT/'analisis.sql').read_text())
    urls = (ROOT/'fuentes.txt').read_text().splitlines()
    hashes = (ROOT/'sha256.txt').read_text().splitlines()
    servicios = None
    for i,(fecha,url,sha) in enumerate(zip(FECHAS,urls,hashes,strict=True),1):
        pdf = CACHE/f'{i}.pdf'
        if not pdf.exists():
            subprocess.run(['curl','-fsSL','--retry','2',url,'-o',str(pdf)],check=True)
        if hashlib.sha256(pdf.read_bytes()).hexdigest() != sha:
            raise ValueError(f'El PDF de {fecha} cambió. Revisar antes de actualizar.')
        texto = subprocess.check_output(['pdftotext','-layout',str(pdf),'-']).decode()
        for numero,tipo in [(12,'CNE'),(18,'IQ')]:
            filas = tabla(texto, numero)
            servicios = servicios or set(filas)
            if set(filas) != servicios:
                raise ValueError(f'Servicios inconsistentes: {fecha}, tabla {numero}')
            db.executemany('INSERT INTO espera VALUES (?,?,?,?,?)',
                           [(fecha,tipo,s,*v) for s,v in filas.items()])
    guardar(db.execute('SELECT * FROM espera ORDER BY fecha,tipo,servicio'),'espera.csv')
    guardar(db.execute('SELECT * FROM anual ORDER BY tipo,cambio_dias DESC'),'anual.csv')
    db.row_factory = sqlite3.Row
    series = [dict(r) for r in db.execute('SELECT * FROM espera ORDER BY fecha,tipo,servicio')]
    (ROOT/'datos.js').write_text('const datos = ' + json.dumps(series,ensure_ascii=False)
                                 + ';\nconst fuentes = ' + json.dumps(urls) + ';\n')
    for r in db.execute("""SELECT tipo, count(*), sum(variacion>0 AND cambio_dias<0),
                          sum(variacion>0 AND cambio_dias>0) FROM anual
                          WHERE servicio!='Chile' GROUP BY tipo"""):
        print('Tipo, servicios, más registros con menor mediana, ambos al alza:', tuple(r))


if __name__ == '__main__':
    main()

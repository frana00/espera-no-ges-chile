const $ = s => document.querySelector(s)
const formato = n => n.toLocaleString('es-CL')
const signo = n => (n > 0 ? '+' : '') + formato(n)
const meses = ['Jun 25','Sep 25','Dic 25','Mar 26','Jun 26']
const servicios = [...new Set(datos.map(d => d.servicio))].filter(s => s !== 'Chile').sort((a,b)=>a.localeCompare(b,'es'))
let tipo = 'IQ'
for (const s of ['Chile', ...servicios]) $('#servicio').add(new Option(s,s))
fuentes.forEach((url,i) => {
  const a = document.createElement('a')
  a.href = url
  a.textContent = meses[i] + ' ↗'
  $('#informes').append(a)
})

function resumen(s) {
  const serie = datos.filter(d => d.tipo === tipo && d.servicio === s)
  const inicio = serie[0], fin = serie.at(-1)
  const cambio = fin.registros - inicio.registros
  return {...fin, serie, cambio, porcentaje:100*cambio/inicio.registros, dif:fin.dias-inicio.dias}
}

function grafico(fila, clave, titulo, cambio, color) {
  const v = fila.serie.map(d => d[clave])
  const min = Math.min(...v), max = Math.max(...v)
  const puntos = v.map((n,i) => [38+i*96,116-80*(n-min)/(max-min||1)])
  const desc = v.map((n,i)=>meses[i]+' · '+formato(n)).join(', ')
  return `<article><h3>${titulo}</h3>
    <b class="numero">${formato(v[4])}</b><span class="delta" style="color:${color}">${cambio} anual</span>
    <svg viewBox="0 0 460 162" role="img" aria-label="${desc}">
    <path d="M8 36H452 M8 76H452 M8 116H452" stroke="#dbe3df" stroke-dasharray="3 4"/>
    <polyline points="${puntos.join(' ')}" fill="none" stroke="${color}" stroke-width="3" stroke-linejoin="round"/>
    ${puntos.map(([x,y],i)=>`<circle cx="${x}" cy="${y}" r="5" stroke="white" stroke-width="2" fill="${color}"/>
      <text x="${x}" y="${y-12}" text-anchor="middle" font-size="15" fill="#152e3b" font-weight="600">${formato(v[i])}</text>
      <text x="${x}" y="150" text-anchor="middle" font-size="14" fill="#435963">${meses[i]}</text>`).join('')}</svg></article>`
}

function render() {
  const s = $('#servicio').value
  const fila = resumen(s), pais = resumen('Chile')
  const filas = servicios.map(resumen)
  $('#nombre').textContent = s
  $('#graficos').innerHTML = grafico(fila,'registros','Solicitudes pendientes',signo(+fila.porcentaje.toFixed(1))+' %','#00675d')
    + grafico(fila,'dias','Mediana de espera en días',signo(fila.dif)+' días','#aa4224')
  const ambas = filas.filter(x=>x.cambio>0 && x.dif>0).length
  const brecha = fila.dias-pais.dias
  $('#lectura').textContent = s === 'Chile'
    ? (tipo==='IQ' ? 'En un año se sumaron 62.957 cirugías pendientes y la mediana bajó 20 días. Desde diciembre, sin embargo, volvió a subir de 251 a 277 días.' :
       'En un año hubo 185.901 consultas pendientes menos y la mediana bajó 27 días. Desde diciembre volvió a subir de 226 a 237 días.')
       + ' En '+ambas+' de 29 servicios subieron ambos indicadores en un año.'
    : 'En junio de 2026, la mediana de '+s+(brecha?' quedó '+Math.abs(brecha)+' días por '+(brecha>0?'encima':'debajo')+' de la nacional':' coincidió con la nacional')+' ('+pais.dias+' días).'
  const filtrar = {
    todos:()=>true, suben:x=>x.cambio>0 && x.dif>0, mixto:x=>x.cambio>0 && x.dif<0,
    bajan:x=>x.cambio<0 && x.dif<0, inverso:x=>x.cambio<0 && x.dif>0
  }
  const orden = $('#orden').value
  const visibles = filas.filter(filtrar[$('#grupo').value]).sort((a,b)=>b[orden]-a[orden])
  $('#cantidad').textContent = visibles.length+' de 29'
  $('tbody').replaceChildren()
  for(const x of visibles) {
    const tr = $('tbody').insertRow()
    if(x.servicio===s) tr.className='activo'
    const boton = document.createElement('button')
    boton.textContent=x.servicio
    boton.onclick=()=>{
      $('#servicio').value=x.servicio
      render()
      $('#servicio').focus({preventScroll:true})
      $('.controles').scrollIntoView()
    }
    tr.insertCell().append(boton)
    tr.insertCell().textContent=formato(x.registros)
    tr.insertCell().textContent=signo(+x.porcentaje.toFixed(1))+' %'
    tr.insertCell().textContent=x.dias
    const delta=tr.insertCell()
    delta.textContent=signo(x.dif)
    delta.className=x.dif>0?'pos':'neg'
  }
  $('.scroll').scrollTop=0
}
for(const boton of document.querySelectorAll('.tabs button')) boton.onclick=()=>{
  tipo=boton.id
  for(const b of document.querySelectorAll('.tabs button')) b.setAttribute('aria-pressed',b===boton)
  render()
}
for(const control of document.querySelectorAll('select')) control.onchange=render
render()

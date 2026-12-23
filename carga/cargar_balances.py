# -*- coding: utf-8 -*-
"""Carga los balances de Costura desde el Excel «Tarifado balance» del sistema (Cambio de estilo).
Decision de Christian, 23/12/2026: ya no hay boton «Subir balance» en la pantalla; lo carga Claude con «actualiza reportes».

Lee el archivo con las MISMAS funciones de la pantalla (ventana abrirSubirBalance de index.html, en un navegador oculto),
asi que las reglas no se duplican: solo estilos del programa de PCP y los que ya tienen balance; de cada estilo y variante,
la ultima revision, sea Provisional o Revisado; tiene que cuadrar con su cuadro de maquinas.

Uso (lo corre Claude en la PC; el Excel nunca va a GitHub):
  python -I cargar_balances.py                    -> toma el Tarifado_balance_*.xlsx mas reciente de Descargas; solo revisa
  python -I cargar_balances.py "<ruta .xlsx>"     -> un archivo puntual; solo revisa
  ... --enviar                                    -> ademas guarda los nuevos y los que cambiaron (accion subir_balance)
Sin --enviar no se escribe nada: el programa bloquea cualquier guardado.
Los que salen «Mas antiguo que el guardado» o con error nunca se guardan. El balance anterior queda en la base, no vigente.
Despues de --enviar se vuelve a correr sin --enviar: todo debe salir «Igual al guardado».
"""
import sys, os, glob, json, datetime
from playwright.sync_api import sync_playwright

INDEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')
LEE = {'inicio', 'semana', 'checklist', 'estilos', 'balances', 'balance', 'linea', 'cambio', 'resumen',
       'historial', 'personal', 'por_programar'}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    enviar = '--enviar' in sys.argv
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if a:
        ruta = a[0]
    else:
        xs = glob.glob(os.path.join(os.path.expanduser('~'), 'Downloads', 'Tarifado_balance*.xlsx'))
        if not xs:
            raise SystemExit('No hay «Tarifado_balance…xlsx» en Descargas.')
        ruta = max(xs, key=os.path.getmtime)
    dia = datetime.datetime.fromtimestamp(os.path.getmtime(ruta))
    print('Archivo:', os.path.basename(ruta), '·', dia.strftime('%d/%m/%Y %H:%M'))
    if dia.date() != datetime.date.today():
        print('AVISO: el archivo NO es de hoy.')
    guardados, bloqueados, errores = [], [], []

    def ruteo(r):
        u = r.request.url
        if u.startswith('http://carga.local/index.html'):
            return r.fulfill(body=open(INDEX, encoding='utf-8').read(), content_type='text/html; charset=utf-8')
        if 'cdn.jsdelivr.net/npm/xlsx' in u:
            return r.continue_()
        if '/rpc/cest_api' in u and r.request.method == 'POST':
            d = json.loads(r.request.post_data)
            if d['p_accion'] in LEE:
                return r.continue_()
            if enviar and d['p_accion'] == 'subir_balance':
                q = r.fetch()
                guardados.append((d['p']['estilo'] + ' variante ' + d['p'].get('variante', '1'), q.json()))
                return r.fulfill(response=q)
            bloqueados.append(d['p_accion'])
            return r.fulfill(body='{"ok":false,"error":"bloqueado"}', content_type='application/json')
        if 'supabase.co' in u:      # permisos, uso de botones y demas: no hacen falta para la carga
            return r.fulfill(body='[]', content_type='application/json')
        return r.abort()

    with sync_playwright() as p:
        nav = p.chromium.launch(headless=True)
        g = nav.new_page(viewport={'width': 1366, 'height': 900})
        g.on('pageerror', lambda e: errores.append(str(e)))
        g.route('**/*', ruteo)
        g.goto('http://carga.local/index.html?vista=bal&usuario=ctalepcio')
        g.wait_for_function('typeof S!=="undefined" && S.ini && S.ini.tipos', timeout=30000)
        g.evaluate('abrirSubirBalance()')
        g.wait_for_selector('#balDrop', timeout=10000)
        g.set_input_files('#balFile', ruta)
        g.wait_for_selector('#balPrev table, #balPrev .msg', timeout=120000)
        if not g.query_selector('#balPrev table'):
            raise SystemExit('NO SE LEYO: ' + g.inner_text('#balPrev'))
        for f in g.eval_on_selector_all('#balPrev tbody tr', "t=>t.map(r=>[...r.cells].slice(1).map(c=>c.innerText.trim().replace(/\\s+/g,' ')))"):
            print('  ' + ' | '.join(f[:7]) + (' | sin grupo: ' + f[7] if len(f) > 7 and f[7] else ''))
        print(g.inner_text('#balPrev .fijo').replace('\n', ' · '))
        for m in g.query_selector_all('#balPrev .msg'):
            if m.inner_text().strip():
                print(m.inner_text().strip())
        if enviar:
            # nunca se guarda lo que venga mas antiguo: la ventana no lo marca
            n = len(g.query_selector_all('.mvCk:checked'))
            if n:
                g.click('#mvOk')
                for _ in range(240):
                    if len(guardados) >= n:
                        break
                    g.wait_for_timeout(250)
                g.wait_for_timeout(500)
            mal = [(e, r) for e, r in guardados if not r.get('ok')]
            print('GUARDADOS: %d de %d' % (len(guardados) - len(mal), n))
            for e, r in mal:
                print('  NO SE GUARDO', e, json.dumps(r, ensure_ascii=False))
        else:
            print('Solo revision: no se guardo nada.')
        nav.close()
    if errores:
        print('ERRORES de la pantalla:', errores)


if __name__ == '__main__':
    main()

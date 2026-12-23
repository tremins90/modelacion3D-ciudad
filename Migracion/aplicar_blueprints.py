"""Escribe juego/*.dsl en los Blueprints usando el servidor MCP del editor abierto (http://127.0.0.1:8000/mcp).

Uso: python aplicar_blueprints.py [nombre ...]
"""
import json
import sys
import urllib.request
from pathlib import Path

URL, DSL = 'http://127.0.0.1:8000/mcp', 'BlueprintToolsets.BlueprintDslToolset'
AQUI = Path(__file__).resolve().parent / 'juego'
ORDEN = ('ABP_LS_Cazador', 'ABP_LS_Zombi', 'BP_LS_Particulas', 'BP_LS_Auto', 'BP_LS_Peaton', 'BP_LS_Cazador', 'BP_LS_Zombi', 'BP_LS_Oleadas', 'BP_LS_HUD', 'BP_LS_Modo')


def enviar(d, sid=None):
    h = {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream'}
    if sid:
        h['Mcp-Session-Id'] = sid
    r = urllib.request.urlopen(urllib.request.Request(URL, json.dumps(d).encode(), h), timeout=300)
    b = r.read().decode('utf8')
    if 'event-stream' in (r.headers.get('content-type') or ''):
        b = next((x[5:] for x in b.splitlines() if x.startswith('data:') and ('"result"' in x or '"error"' in x)), '')
    return (json.loads(b) if b.strip() else None), r.headers.get('Mcp-Session-Id')


def main():
    _, sid = enviar(dict(jsonrpc='2.0', id=1, method='initialize', params=dict(
        protocolVersion='2025-11-25', capabilities={}, clientInfo=dict(name='client', version='1'))))
    enviar(dict(jsonrpc='2.0', method='notifications/initialized'), sid)

    def tool(ts, n, **a):
        r, _ = enviar(dict(jsonrpc='2.0', id=2, method='tools/call', params=dict(
            name='call_tool', arguments=dict(toolset_name=ts, tool_name=n, arguments=a))), sid)
        return '\n'.join(c.get('text', '') for c in r.get('result', {}).get('content', [])) or json.dumps(r)
    for n in sys.argv[1:] or ORDEN:
        p = '/Game/LaSerena/Juego/' + n
        r = tool('AnimBlueprintToolset.AnimBlueprintDslToolset' if n.startswith('ABP') else DSL, 'Write', assetPath=p, dsl=(AQUI / (n + '.dsl')).read_text(encoding='utf8'))
        if '"dsl"' in r or '"revision"' in r:
            r = 'escrito'
            c = tool('BlueprintToolsets.BlueprintToolset', 'CompileBlueprint', blueprint=dict(refPath=p + '.' + n))
            r += ' | compilar: ' + c[:1500]
        print('##', n, r[:3500].replace('\\n', '\n'))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    main()

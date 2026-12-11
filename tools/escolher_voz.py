#!/usr/bin/env python3
"""Procura na Voice Library da ElevenLabs vozes brasileiras com cara de locutor de premiacao.

A chave vem do segredo de rede do ambiente (api.elevenlabs.io, cabecalho xi-api-key).
Uso: python3 tools/escolher_voz.py            -> lista candidatas
     python3 tools/escolher_voz.py add ID USER -> adiciona a voz a conta (precisa para usar no TTS)
Depois: python3 tools/gerar_convite.py VOICE_ID
"""
import json, os, sys, urllib.parse, urllib.request
H = {'xi-api-key': os.environ.get('XI_KEY', 'injetada-pelo-proxy'), 'Accept': 'application/json'}
def get(path, **q):
    url = 'https://api.elevenlabs.io' + path + ('?' + urllib.parse.urlencode(q) if q else '')
    with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=30) as r:
        return json.load(r)
if len(sys.argv) > 1 and sys.argv[1] == 'add':
    vid, uid = sys.argv[2], sys.argv[3]
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/voices/add/{uid}/{vid}', method='POST',
                                 data=json.dumps({'new_name': 'Locutor ZFORCE'}).encode(), headers={**H, 'Content-Type': 'application/json'})
    print(urllib.request.urlopen(req, timeout=30).read().decode()); sys.exit()
vistos = {}
for termo in ['locutor', 'announcer', 'narrador', 'trailer', 'radio']:
    for v in get('/v1/shared-voices', language='pt', gender='male', search=termo, page_size=30).get('voices', []):
        vistos[v['voice_id']] = v
for v in sorted(vistos.values(), key=lambda v: -(v.get('usage_character_count_1y') or v.get('cloned_by_count') or 0))[:15]:
    print(v['voice_id'], v.get('public_owner_id'), '|', v.get('name'), '|', v.get('accent'), '|', v.get('use_case'), '|', (v.get('description') or '')[:80], '|', v.get('preview_url'))

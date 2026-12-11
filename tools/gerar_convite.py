#!/usr/bin/env python3
"""Gera sons/convite/<voz>/*.mp3 com as vozes clonadas da equipe (tools/vozes.json)
a partir de tools/convite_textos.json. O telao sorteia uma voz por categoria.

Chave: segredo de rede do ambiente (api.elevenlabs.io, xi-api-key) ou variavel XI_KEY.
Uso: python3 tools/gerar_convite.py [voz1,voz2] [arquivo1,arquivo2]
"""
import json, os, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOZES = json.load(open(os.path.join(RAIZ, 'tools', 'vozes.json'), encoding='utf8'))
SO_V = set(sys.argv[1].split(',')) if len(sys.argv) > 1 and sys.argv[1] else None
SO_A = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
TEXTOS = json.load(open(os.path.join(RAIZ, 'tools', 'convite_textos.json'), encoding='utf8'))
KEY = os.environ.get('XI_KEY', 'injetada-pelo-proxy')

def um(job):
    vk, vid, t = job
    dest = os.path.join(RAIZ, 'sons', 'convite', vk, t['arquivo'])
    # modelo v3 travado em portugues: sem sotaque nas vozes clonadas (aprovado pelo Be)
    corpo = json.dumps({'text': t['texto'], 'model_id': 'eleven_v3', 'language_code': 'pt',
                        'voice_settings': {'stability': 0.5, 'similarity_boost': 0.8}}).encode()
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_96', data=corpo,
                                 headers={'Content-Type': 'application/json', 'Accept': 'audio/mpeg', 'xi-api-key': KEY})
    for tent in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                open(dest, 'wb').write(r.read()); return f'ok {vk}/{t["arquivo"]}'
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and tent < 3:
                import time; time.sleep(2 + tent * 3); continue
            return f'ERRO {vk}/{t["arquivo"]} {e.code} {e.read()[:120]}'

jobs = []
for vk, (nome, vid) in VOZES.items():
    if SO_V and vk not in SO_V: continue
    os.makedirs(os.path.join(RAIZ, 'sons', 'convite', vk), exist_ok=True)
    for t in TEXTOS:
        if SO_A and t['arquivo'] not in SO_A: continue
        jobs.append((vk, vid, t))
with ThreadPoolExecutor(4) as ex:
    for msg in ex.map(um, jobs):
        if msg.startswith('ERRO'): print(msg)
print('feito', len(jobs))

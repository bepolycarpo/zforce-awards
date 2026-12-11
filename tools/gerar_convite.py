#!/usr/bin/env python3
"""Gera sons/convite/NN.mp3 com a ElevenLabs a partir de tools/convite_textos.json.

A chave NAO fica no codigo: ela e salva como segredo de rede do ambiente
(host api.elevenlabs.io, cabecalho xi-api-key) e o proxy a injeta na requisicao.
Uso: python3 tools/gerar_convite.py [VOICE_ID] [so_estes: cat-01.mp3,nome-be.mp3]
Gera 26 frases de categoria + 2 trechos por pessoa; o telao junta a dupla sorteada.
"""
import json, os, sys, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOZ = sys.argv[1] if len(sys.argv) > 1 else 'nPczCjzI2devNBz1zQrb'  # "Brian", voz grave de locutor
SO = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
textos = json.load(open(os.path.join(RAIZ, 'tools', 'convite_textos.json'), encoding='utf8'))
os.makedirs(os.path.join(RAIZ, 'sons', 'convite'), exist_ok=True)
for t in textos:
    if SO and t['arquivo'] not in SO:
        continue
    corpo = json.dumps({'text': t['texto'], 'model_id': 'eleven_multilingual_v2',
                        'voice_settings': {'stability': 0.35, 'similarity_boost': 0.8, 'style': 0.6, 'use_speaker_boost': True}}).encode()
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOZ}?output_format=mp3_44100_128', data=corpo,
                                 headers={'Content-Type': 'application/json', 'Accept': 'audio/mpeg', 'xi-api-key': os.environ.get('XI_KEY', 'injetada-pelo-proxy')})
    with urllib.request.urlopen(req, timeout=60) as r:
        open(os.path.join(RAIZ, 'sons', 'convite', t['arquivo']), 'wb').write(r.read())
    print('ok', t['arquivo'], t['texto'])

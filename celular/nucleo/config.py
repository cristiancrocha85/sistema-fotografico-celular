"""Configurações do app do celular do Sistema Fotográfico."""

import json
import os
from pathlib import Path

# ---------------------------------------------------------------------------
# VERSÃO: True = app de teste ("Sistema Fotográfico Teste"), False = oficial.
# O GitHub gera os dois APKs: para o oficial ele troca esta linha sozinho.
# ---------------------------------------------------------------------------
TESTE = True

NOME_APP = "Sistema Fotográfico Teste" if TESTE else "Sistema Fotográfico"

# Pasta na nuvem onde o celular deixa os pedidos e lê o resumo do PC.
# O PC usa a MESMA pasta (dentro da pasta do Dropbox/OneDrive no computador).
# Teste e oficial usam pastas separadas, para um nunca mexer no outro.
PASTA_REMOTA = "Sistema Fotografico/celular_teste" if TESTE else "Sistema Fotografico/celular"

# Serviço usado na primeira vez que o app abre (dá para trocar nos Ajustes)
SERVICO_PADRAO = "dropbox" if TESTE else "onedrive"

# ---------------------------------------------------------------------------
# Chaves dos serviços. São públicas, não são senha.
# São as mesmas do Ganhos App e do Controle Financeiro (o cadastro na Microsoft
# e no Dropbox é seu). Se quiser um cadastro só do Sistema Fotográfico, troque aqui.
# ---------------------------------------------------------------------------
ONEDRIVE_CLIENT_ID = "a93b8217-1a1d-476c-8055-9f0624b89dd1"
DROPBOX_APP_KEY = "hj1iguvqo7i4v57"

SERVICOS = ("onedrive", "dropbox", "nenhum")
NOMES_SERVICO = {"onedrive": "OneDrive", "dropbox": "Dropbox", "nenhum": "Nenhum"}

TEMAS = ("automatico", "claro", "escuro")
NOMES_TEMA = {"automatico": "Automático", "claro": "Claro", "escuro": "Escuro"}

# Listas usadas enquanto o PC ainda não mandou as dele no resumo.json
TIPOS_EVENTO_PADRAO = ["Corrida", "Trail Run", "Triathlon", "Bike", "Treinos"]
PRAZO_ENTREGA_PADRAO = 30


class Config:
    """Guarda serviço escolhido, tema e tokens num JSON dentro do app."""

    def __init__(self, pasta_dados):
        self.pasta = Path(pasta_dados)
        self.pasta.mkdir(parents=True, exist_ok=True)
        self.arquivo = self.pasta / "config.json"
        self.dados = {"servico": SERVICO_PADRAO, "tema": "automatico", "tokens": {}}
        try:
            self.dados.update(json.loads(self.arquivo.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass

    def salvar(self):
        temp = self.arquivo.with_suffix(".tmp")
        temp.write_text(json.dumps(self.dados, ensure_ascii=False), encoding="utf-8")
        os.replace(temp, self.arquivo)

    @property
    def servico(self):
        s = self.dados.get("servico", SERVICO_PADRAO)
        return s if s in SERVICOS else "nenhum"

    @servico.setter
    def servico(self, valor):
        self.dados["servico"] = valor if valor in SERVICOS else "nenhum"
        self.salvar()

    @property
    def tema(self):
        t = self.dados.get("tema", "automatico")
        return t if t in TEMAS else "automatico"

    @tema.setter
    def tema(self, valor):
        self.dados["tema"] = valor if valor in TEMAS else "automatico"
        self.salvar()

    def tokens(self, servico):
        return dict(self.dados.setdefault("tokens", {}).get(servico, {}))

    def guardar_tokens(self, servico, tokens):
        self.dados.setdefault("tokens", {})[servico] = dict(tokens)
        self.salvar()

    def apagar_tokens(self, servico):
        self.dados.setdefault("tokens", {}).pop(servico, None)
        self.dados.pop("marcou_pasta_" + servico, None)       # outra conta: grava o celular.json de novo
        self.salvar()

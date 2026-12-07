"""
Pedidos do celular para o PC (trabalho novo, cliente novo, mudar situação...).

Caminho de cada pedido:
  1. Fila       -> guardado no celular, ainda não enviado (sem internet, por exemplo)
  2. Enviados   -> já está na pasta 'pendentes' da nuvem, esperando o PC aplicar
  3. Confirmado -> o PC aplicou (o id aparece em "app_confirmados" no resumo.json)

Enquanto não é confirmado, o celular já mostra o pedido (em âmbar, "aguardando o PC").
Se o PC recusar (id em "app_erros"), aparece em vermelho com o motivo.

O formato dos arquivos está em PROTOCOLO.md.
"""

import json
import os
import uuid
from datetime import date, datetime
from pathlib import Path

from .valores import ler_data, ler_horario, somente_numeros

VERSAO = 1
SITUACOES = {
    "remarcar": "Remarcar",
    "aguardando": "Aguardando nova data",
    "cancelado": "Evento cancelado",
    "nao_compareci": "Não compareci",
    "normal": "Voltar ao normal",
}
DESCRICAO_ACAO = {"novo_trabalho": "Trabalho novo", "novo_cliente": "Cliente novo",
                  "situacao": "Situação", "alterar_trabalho": "Alteração"}


def _agora():
    return datetime.now().isoformat(timespec="seconds")


def _base(acao: str) -> dict:
    return {"versao": VERSAO, "acao": acao, "id": uuid.uuid4().hex, "criado_em": _agora(),
            "dispositivo": "celular"}


# ---------------------------------------------------------------------------
# Criar pedidos (validação igual à do PC, para o erro aparecer já no celular)
# ---------------------------------------------------------------------------
def criar_trabalho(evento, tipo, data_texto, horario_texto, local, particular, plataforma="",
                   cliente_id=0, cliente_nome="", prazo_texto="", observacao="") -> dict:
    evento = (evento or "").strip()
    if not evento:
        raise ValueError("Digite o nome do evento")
    if not tipo:
        raise ValueError("Escolha o tipo de evento")
    try:
        data = ler_data(data_texto)
    except ValueError:
        raise ValueError("Data inválida. Use dd/mm/aaaa") from None
    try:
        horario = ler_horario(horario_texto)
    except ValueError:
        raise ValueError("Horário inválido. Use hh:mm") from None
    if not (local or "").strip():
        raise ValueError("Digite o local")
    p = _base("novo_trabalho")
    p.update(evento=evento[:150], tipo=tipo, data=data.isoformat(), horario=horario,
             local=local.strip()[:150], particular=bool(particular), observacao=(observacao or "").strip()[:500])
    if particular:
        if not cliente_id and not (cliente_nome or "").strip():
            raise ValueError("Escolha o cliente")
        prazo = somente_numeros(prazo_texto)
        if prazo and not 0 < int(prazo) <= 365:
            raise ValueError("Prazo de entrega entre 1 e 365 dias")
        p.update(cliente_id=int(cliente_id or 0), cliente=(cliente_nome or "").strip(),
                 prazo_entrega=int(prazo) if prazo else 0)
    else:
        if not plataforma:
            raise ValueError("Escolha a plataforma")
        p.update(plataforma=plataforma)
    return p


def criar_cliente(nome, tipo_pessoa, documento, telefone, email="", endereco="", observacao="") -> dict:
    nome = (nome or "").strip()
    if not nome:
        raise ValueError("Digite o nome do cliente")
    juridica = tipo_pessoa == "Pessoa Jurídica"
    doc = somente_numeros(documento)
    if not doc:
        raise ValueError("Digite o CNPJ" if juridica else "Digite o CPF (o sistema exige um por cliente)")
    if len(doc) != (14 if juridica else 11):
        raise ValueError("CNPJ com 14 números" if juridica else "CPF com 11 números")
    tel = somente_numeros(telefone)
    if tel and len(tel) not in (10, 11):
        raise ValueError("Telefone com DDD (10 ou 11 números)")
    email = (email or "").strip()
    if email and ("@" not in email or "." not in email.split("@")[-1]):
        raise ValueError("E-mail inválido")
    p = _base("novo_cliente")
    p.update(nome=nome[:150], tipo_pessoa="Pessoa Jurídica" if juridica else "Pessoa Física",
             documento=doc, telefone=tel, tipo_telefone="Fixo" if len(tel) == 10 else "Celular",
             email=email, endereco=(endereco or "").strip()[:200], observacao=(observacao or "").strip()[:500])
    return p


def criar_situacao(trabalho: dict, situacao: str, nova_data_texto="", novo_horario_texto="", motivo="") -> dict:
    if situacao not in SITUACOES:
        raise ValueError("Situação inválida")
    p = _base("situacao")
    p.update(trabalho_id=int(trabalho["id"]), data_atual=trabalho.get("data", ""), situacao=situacao,
             motivo=(motivo or "").strip()[:300], evento=trabalho.get("evento", ""))
    if situacao == "remarcar":
        try:
            nova = ler_data(nova_data_texto)
        except ValueError:
            raise ValueError("Nova data inválida. Use dd/mm/aaaa") from None
        p["nova_data"] = nova.isoformat()
        if (novo_horario_texto or "").strip():
            try:
                p["novo_horario"] = ler_horario(novo_horario_texto)
            except ValueError:
                raise ValueError("Horário inválido. Use hh:mm") from None
    return p


def criar_alteracao(trabalho: dict, horario_texto="", local="", evento="", observacao="") -> dict:
    p = _base("alterar_trabalho")
    p.update(trabalho_id=int(trabalho["id"]), data_atual=trabalho.get("data", ""),
             evento_atual=trabalho.get("evento", ""))
    mudou = False
    if (horario_texto or "").strip():
        try:
            h = ler_horario(horario_texto)
        except ValueError:
            raise ValueError("Horário inválido. Use hh:mm") from None
        if h != trabalho.get("horario"):
            p["horario"] = h
            mudou = True
    for campo, valor in (("local", local), ("evento", evento)):
        valor = (valor or "").strip()
        if valor and valor != trabalho.get(campo, ""):
            p[campo] = valor[:150]
            mudou = True
    if (observacao or "").strip():
        p["observacao"] = observacao.strip()[:500]
        mudou = True
    if not mudou:
        raise ValueError("Nada mudou")
    return p


# ---------------------------------------------------------------------------
def _gravar_json(caminho: Path, dados):
    temp = caminho.with_name(caminho.name + ".tmp")
    temp.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(temp, caminho)


class Fila:
    def __init__(self, pasta_dados):
        self.pasta = Path(pasta_dados) / "fila"
        self.pasta.mkdir(parents=True, exist_ok=True)
        self.enviados = Enviados(pasta_dados)

    @staticmethod
    def nome_arquivo(item: dict) -> str:
        quando = item.get("criado_em", _agora()).replace("-", "").replace(":", "").replace("T", "_")
        return f"{quando}_{item['id'][:8]}.json"

    def adicionar(self, item: dict) -> str:
        nome = self.nome_arquivo(item)
        _gravar_json(self.pasta / nome, item)
        return nome

    def arquivos(self):
        return sorted(self.pasta.glob("*.json"))

    def itens(self):
        saida = []
        for a in self.arquivos():
            try:
                saida.append(json.loads(a.read_text(encoding="utf-8")))
            except (OSError, ValueError):
                pass
        return saida

    def quantidade(self) -> int:
        return len(self.arquivos())

    def remover(self, id_) -> bool:
        for a in self.arquivos():
            if id_[:8] in a.name:
                try:
                    if json.loads(a.read_text(encoding="utf-8")).get("id") == id_:
                        a.unlink()
                        return True
                except (OSError, ValueError):
                    pass
        return False

    def enviar_todos(self, armazenamento) -> int:
        """Envia o que estiver na fila. Para no primeiro erro (tenta de novo depois)."""
        enviados = 0
        for a in self.arquivos():
            conteudo = a.read_bytes()
            armazenamento.enviar(f"pendentes/{a.name}", conteudo)
            try:
                self.enviados.registrar(json.loads(conteudo.decode("utf-8")))
            except ValueError:
                pass
            a.unlink()
            enviados += 1
        return enviados

    def descartar_todos(self) -> int:
        n = 0
        for a in self.arquivos():
            a.unlink()
            n += 1
        return n


class Enviados:
    """Já estão na nuvem, mas o PC ainda não aplicou."""

    def __init__(self, pasta_dados):
        self.arquivo = Path(pasta_dados) / "enviados.json"

    def _ler(self) -> dict:
        try:
            return json.loads(self.arquivo.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def registrar(self, item: dict):
        dados = self._ler()
        item = dict(item)
        item["enviado_em"] = _agora()
        dados[item["id"]] = item
        _gravar_json(self.arquivo, dados)

    def itens(self):
        return list(self._ler().values())

    def quantidade(self) -> int:
        return len(self._ler())

    def limpar_confirmados(self, resumo) -> None:
        """Tira os que o PC já aplicou. Os recusados ficam (aparecem em vermelho até você apagar)."""
        if not resumo:
            return
        dados = self._ler()
        if not dados:
            return
        ok = set(resumo.get("app_confirmados") or [])
        novos = {k: v for k, v in dados.items() if k not in ok}
        if novos != dados:
            _gravar_json(self.arquivo, novos)

    def esquecer(self, id_):
        dados = self._ler()
        if dados.pop(id_, None) is not None:
            _gravar_json(self.arquivo, dados)


class Resumo:
    """Último resumo.json baixado, guardado para mostrar mesmo sem internet."""

    def __init__(self, pasta_dados):
        self.arquivo = Path(pasta_dados) / "resumo_cache.json"

    def ler(self):
        try:
            return json.loads(self.arquivo.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    def atualizar(self, armazenamento):
        conteudo = armazenamento.baixar("resumo.json")
        if conteudo is None:
            return None
        dados = json.loads(conteudo.decode("utf-8-sig"))
        _gravar_json(self.arquivo, dados)
        return dados

    def apagar(self):
        try:
            self.arquivo.unlink()
        except OSError:
            pass


def hoje() -> date:
    return date.today()

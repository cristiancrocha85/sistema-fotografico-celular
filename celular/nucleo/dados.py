"""
Junta o que o PC mandou (resumo.json) com os pedidos do celular que o PC ainda não aplicou,
e calcula o que as telas mostram (hoje, próximo, dias livres...). Sem Kivy: dá para testar no PC.
"""

import calendar
from datetime import date, timedelta

from .fila import SITUACOES
from .valores import MESES, data_curta, data_iso

PARADOS = ("Cancelado", "Não Compareci", "Aguardando Remarcação")
REALIZADO = "Realizado"


def _situacao_texto(p: dict) -> str:
    s = p.get("situacao")
    if s == "remarcar":
        d = data_iso(p.get("nova_data"))
        return f"Remarcar para {data_curta(d)}" + (f" {p['novo_horario']}" if p.get("novo_horario") else "")
    return SITUACOES.get(s, s or "")


def montar(resumo, fila_itens, enviados_itens, hoje: date | None = None) -> dict:
    hoje = hoje or date.today()
    r = resumo or {}
    erros = {e.get("id"): e.get("motivo", "") for e in (r.get("app_erros") or []) if isinstance(e, dict)}
    pedidos = []
    for origem, lista in (("enviado", enviados_itens or []), ("fila", fila_itens or [])):
        for p in lista:
            q = dict(p)
            q["origem"] = origem
            q["erro"] = erros.get(p.get("id"), "")
            pedidos.append(q)
    pedidos.sort(key=lambda p: p.get("criado_em", ""))

    trabalhos = [dict(t) for t in (r.get("trabalhos") or [])]
    por_id = {t.get("id"): t for t in trabalhos}
    clientes = [dict(c) for c in (r.get("clientes") or [])]

    for p in pedidos:
        if p["erro"]:
            continue
        acao = p.get("acao")
        if acao == "novo_trabalho":
            trabalhos.append({
                "id": "app-" + p["id"][:8], "data": p["data"], "horario": p["horario"], "evento": p["evento"],
                "tipo": p["tipo"], "particular": p.get("particular", False), "plataforma": p.get("plataforma", ""),
                "cliente": p.get("cliente", "") or _nome_cliente(clientes, p.get("cliente_id")),
                "cliente_id": p.get("cliente_id", 0), "local": p.get("local", ""), "status": "Agendado",
                "observacao": p.get("observacao", ""), "prazo_entrega": p.get("prazo_entrega", 0),
                "pendente": "Aguardando o PC", "novo_do_celular": True})
        elif acao == "novo_cliente":
            clientes.append({"id": "app-" + p["id"][:8], "nome": p["nome"], "telefone": p.get("telefone", ""),
                             "email": p.get("email", ""), "endereco": p.get("endereco", ""),
                             "documento": p.get("documento", ""), "trabalhos": 0, "ultimo": "",
                             "pendente": "Aguardando o PC"})
        elif acao in ("situacao", "alterar_trabalho"):
            t = por_id.get(p.get("trabalho_id"))
            if t is not None:
                texto = _situacao_texto(p) if acao == "situacao" else "Alteração enviada"
                t["pendente"] = texto + " · aguardando o PC"

    for t in trabalhos:
        t["_data"] = data_iso(t.get("data"))
    trabalhos.sort(key=lambda t: (t["_data"] or date.max, t.get("horario", "")))
    clientes.sort(key=lambda c: (c.get("nome") or "").lower())
    return {
        "gerado_em": r.get("gerado_em"),
        "sistema": r.get("sistema", ""),
        "trabalhos": trabalhos,
        "clientes": clientes,
        "plataformas": r.get("plataformas") or [],
        "tipos_evento": r.get("tipos_evento") or [],
        "plataformas_nomes": list(r.get("plataformas_nomes") or [])
        or [p.get("nome") for p in (r.get("plataformas") or []) if isinstance(p, dict)],
        "financeiro": r.get("financeiro") or {},
        "avisos": r.get("avisos") or [],
        "fluxo": r.get("fluxo") or [],
        "prazo_entrega_padrao": r.get("prazo_entrega_padrao") or 30,
        "pedidos": pedidos,
        "pedidos_com_erro": [p for p in pedidos if p["erro"]],
        "hoje": hoje,
    }


def _nome_cliente(clientes, id_):
    return next((c.get("nome", "") for c in clientes if c.get("id") == id_), "")


# ---------------------------------------------------------------------------
def ativos(v) -> list:
    return [t for t in v["trabalhos"] if t["_data"] and t.get("status") not in PARADOS]


def do_dia(v, dia: date) -> list:
    return [t for t in ativos(v) if t["_data"] == dia]


def proximos(v, depois_de: date, quantos: int = 30) -> list:
    return [t for t in ativos(v) if t["_data"] > depois_de][:quantos]


def do_mes(v, ano: int, mes: int, incluir_parados=True) -> list:
    lista = v["trabalhos"] if incluir_parados else ativos(v)
    return [t for t in lista if t["_data"] and (t["_data"].year, t["_data"].month) == (ano, mes)]


def realizado(t, hoje: date) -> bool:
    return t.get("status") == REALIZADO or (t["_data"] is not None and t["_data"] < hoje
                                            and t.get("status") not in PARADOS)


def dias_livres(v, meses: int = 6) -> list:
    """[{ano, mes, nome, livres, total_dias, trabalhos}] a partir de amanhã."""
    hoje = v["hoje"]
    ocupados = {t["_data"] for t in ativos(v)}
    saida = []
    ano, mes = hoje.year, hoje.month
    for _ in range(meses):
        n = calendar.monthrange(ano, mes)[1]
        dias = [date(ano, mes, d) for d in range(1, n + 1) if date(ano, mes, d) > hoje]
        livres = [d for d in dias if d not in ocupados]
        trab = do_mes(v, ano, mes, incluir_parados=False)
        # os que ainda vão acontecer primeiro, os realizados no fim
        trab.sort(key=lambda t: (realizado(t, hoje), t["_data"], t.get("horario", "")))
        saida.append({"ano": ano, "mes": mes, "nome": f"{MESES[mes - 1].capitalize()} {ano}",
                      "livres": len(livres), "dias": len(dias) or 1, "trabalhos": trab,
                      "dias_livres": {d.day for d in livres}})
        ano, mes = (ano + 1, 1) if mes == 12 else (ano, mes + 1)
    return saida


def saldo_total(v) -> dict:
    lib = sum(p.get("liberado", 0) for p in v["plataformas"])
    blo = sum(p.get("bloqueado", 0) for p in v["plataformas"])
    return {"liberado": lib, "bloqueado": blo, "total": lib + blo}


def buscar_clientes(v, texto: str) -> list:
    t = (texto or "").strip().lower()
    if not t:
        return v["clientes"]
    numeros = "".join(c for c in t if c.isdigit())
    saida = []
    for c in v["clientes"]:
        if t in (c.get("nome") or "").lower():
            saida.append(c)
        elif numeros and (numeros in (c.get("telefone") or "") or numeros in (c.get("documento") or "")):
            saida.append(c)
    return saida


def trabalhos_do_cliente(v, cliente) -> list:
    return [t for t in v["trabalhos"]
            if t.get("particular") and (t.get("cliente_id") == cliente.get("id")
                                        or (t.get("cliente") or "") == cliente.get("nome"))]


def depois_de(dia: date, dias: int) -> date:
    return dia + timedelta(days=dias)

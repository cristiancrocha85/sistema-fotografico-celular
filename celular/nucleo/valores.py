"""Valores em centavos e datas: 21230 -> 'R$ 212,30'; '12/12/2026' -> date."""

from datetime import date

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro",
         "outubro", "novembro", "dezembro"]
MESES_CURTOS = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"]
DIAS_SEMANA = ["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"]
DIAS_SEMANA_LONGO = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]


def formatar(centavos, com_sinal: bool = False) -> str:
    centavos = int(round(centavos or 0))
    negativo = centavos < 0
    centavos = abs(centavos)
    reais, cent = divmod(centavos, 100)
    inteiro = f"{reais:,}".replace(",", ".")
    texto = f"R$ {inteiro},{cent:02d}"
    if negativo:
        return "− " + texto
    if com_sinal and centavos:
        return "+ " + texto
    return texto


def formatar_curto(centavos) -> str:
    """R$ 1.130 (sem centavos), para gráficos e listas apertadas."""
    reais = int(round((centavos or 0) / 100))
    return "R$ " + f"{reais:,}".replace(",", ".")


def ler_data(texto: str) -> date:
    """Aceita 28/11/2026, 28/11/26, 28112026 ou 2026-11-28."""
    t = (texto or "").strip()
    if "-" in t:
        return date.fromisoformat(t[:10])
    d = "".join(c for c in t if c.isdigit())
    if len(d) == 8:
        return date(int(d[4:]), int(d[2:4]), int(d[:2]))
    if len(d) == 6:
        return date(2000 + int(d[4:]), int(d[2:4]), int(d[:2]))
    raise ValueError("data inválida")


def ler_horario(texto: str) -> str:
    """'7' -> '07:00', '730' -> '07:30', '16:00' -> '16:00'."""
    d = "".join(c for c in (texto or "") if c.isdigit())
    if not d:
        raise ValueError("horário vazio")
    if len(d) <= 2:
        h, m = int(d), 0
    elif len(d) == 3:
        h, m = int(d[0]), int(d[1:])
    else:
        h, m = int(d[:2]), int(d[2:4])
    if h > 23 or m > 59:
        raise ValueError("horário inválido")
    return f"{h:02d}:{m:02d}"


def data_iso(texto):
    try:
        return date.fromisoformat(str(texto)[:10]) if texto else None
    except ValueError:
        return None


def data_br(d) -> str:
    return d.strftime("%d/%m/%Y") if d else ""


def data_curta(d) -> str:
    return d.strftime("%d/%m") if d else ""


def data_longa(d) -> str:
    """Sábado, 12 de dezembro."""
    if not d:
        return ""
    return f"{DIAS_SEMANA_LONGO[d.weekday()]}, {d.day} de {MESES[d.month - 1]}"


def somente_numeros(texto) -> str:
    return "".join(c for c in str(texto or "") if c.isdigit())

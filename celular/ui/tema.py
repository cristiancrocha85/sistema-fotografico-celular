"""Cores do app (claro e escuro), as mesmas do Sistema Fotográfico no PC, e detecção do tema do celular."""

from kivy.utils import get_color_from_hex as hexa

# 'verde' é a cor principal (botões) — no Sistema Fotográfico é o ciano. 'ok' é o verde de dinheiro.
ESCURO = {
    "fundo": "#0B0E13", "card": "#11161D", "card2": "#0F141B", "borda": "#1F2630", "separador": "#1A212B",
    "texto": "#E6EAF0", "fraco": "#97A1B0", "fraco2": "#6B7480",
    "verde": "#3DD9EB", "sobre_verde": "#071014", "verde_txt": "#3DD9EB", "verde_claro": "#0F2A2E",
    "destaque_borda": "#1E5A62",
    "ok": "#3BD68A", "ok_claro": "#123222",
    "pendente": "#F5B83D", "pendente_claro": "#3A2A12",
    "erro": "#FF7A7A", "erro_claro": "#3A1A1D",
    "roxo": "#C48BFF", "roxo_claro": "#2A1F3D",
    "azul": "#5AA9FF", "azul_claro": "#14263D",
    "cinza": "#A3ACBA", "barra": "#2A3340",
    "tecla": "#1C232C", "nav": "#11161D",
}

CLARO = {
    "fundo": "#EEF1F5", "card": "#FFFFFF", "card2": "#F7F9FB", "borda": "#D6DCE4", "separador": "#E8ECF1",
    "texto": "#0E1116", "fraco": "#536070", "fraco2": "#6B7480",
    "verde": "#0B7F8F", "sobre_verde": "#FFFFFF", "verde_txt": "#0B7F8F", "verde_claro": "#E0F3F5",
    "destaque_borda": "#9ED6DD",
    "ok": "#17683D", "ok_claro": "#E2F4E9",
    "pendente": "#8F4300", "pendente_claro": "#FDEBD8",
    "erro": "#9B1C12", "erro_claro": "#FBE3E1",
    "roxo": "#5B2DA8", "roxo_claro": "#EEE6FB",
    "azul": "#1A4E8F", "azul_claro": "#E4EEFB",
    "cinza": "#3D4552", "barra": "#D6DCE4",
    "tecla": "#FFFFFF", "nav": "#FFFFFF",
}

# Cor de cada plataforma na tela (as primeiras na ordem; depois repete)
CORES_PLATAFORMA = ["verde", "roxo", "pendente", "ok", "azul", "erro"]


class Tema:
    def __init__(self, escolha: str):
        self.escuro = (escolha == "escuro") or (escolha == "automatico" and celular_no_modo_escuro())
        self.hex = ESCURO if self.escuro else CLARO

    def __getitem__(self, chave):
        return hexa(self.hex[chave])

    def h(self, chave):
        return self.hex[chave]


def celular_no_modo_escuro() -> bool:
    """Lê o 'tema escuro' do Android. Fora do Android (ou se der erro): escuro (como o PC)."""
    try:
        from jnius import autoclass
        atividade = autoclass("org.kivy.android.PythonActivity").mActivity
        modo = atividade.getResources().getConfiguration().uiMode
        return (modo & 0x30) == 0x20          # UI_MODE_NIGHT_MASK / UI_MODE_NIGHT_YES
    except Exception:
        return True


def pintar_barras_do_android(tema: Tema) -> None:
    """Barra de status e de navegação na cor do app (se o Android deixar)."""
    try:
        from android.runnable import run_on_ui_thread
        from jnius import autoclass
    except Exception:
        return

    @run_on_ui_thread
    def aplicar():
        try:
            Cor = autoclass("android.graphics.Color")
            View = autoclass("android.view.View")
            janela = autoclass("org.kivy.android.PythonActivity").mActivity.getWindow()
            janela.setStatusBarColor(Cor.parseColor(tema.h("fundo")))
            janela.setNavigationBarColor(Cor.parseColor(tema.h("nav")))
            flags = 0 if tema.escuro else (View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | 0x10)
            janela.getDecorView().setSystemUiVisibility(flags)
        except Exception:
            pass

    try:
        aplicar()
    except Exception:
        pass

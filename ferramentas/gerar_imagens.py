"""
Gera as imagens do app do celular (precisa de Pillow e do rsvg-convert para os ícones):

    python ferramentas/gerar_imagens.py

- Logo: celular/assets/logo_origem.png (o obturador do Sistema Fotográfico no PC).
- Gera: ícone oficial e de teste (com faixa TESTE), tela de abertura oficial e de teste,
  e os ícones da interface (brancos; o app pinta na cor do tema).
"""

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "celular" / "assets"
ICONES = ASSETS / "icones"
FONTE = ASSETS / "fontes" / "Inter-SemiBold.ttf"
FUNDO_ICONE = "#0B0E13"          # fundo escuro do Sistema Fotográfico
CIANO = "#3DD9EB"
AMBAR = "#B45309"
FUNDO_ABERTURA = "#0B0E13"

ICONES_SVG = {
    "inicio": '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
    "agenda": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "plataformas": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "clientes": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.5 3.4-5.5 6.5-5.5s5.7 2 6.5 5.5"/>'
                '<path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18 14.8c1.8.7 3 2.5 3.5 5.2"/>',
    "config": '<path d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 0 0 2.573 1.066c1.543-.94 3.31.826 '
              '2.37 2.37a1.724 1.724 0 0 0 1.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 0 0-1.066 2.573c.94 '
              '1.543-.826 3.31-2.37 2.37a1.724 1.724 0 0 0-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 0 '
              '0-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 0 0-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a'
              '1.724 1.724 0 0 0 1.066-2.573c-.94-1.543.826-3.31 2.37-2.37c1 .608 2.296.07 2.572-1.065z"/>'
              '<circle cx="12" cy="12" r="3"/>',
    "voltar": '<path d="M15 6l-6 6 6 6"/>',
    "avancar": '<path d="M9 6l6 6-6 6"/>',
    "mais": '<path d="M12 5v14M5 12h14"/>',
    "editar": '<path d="M4 20h4L19 9l-4-4L4 16z"/>',
    "whatsapp": '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/>'
                '<path d="M9 9.5c.5 2 2.5 4 4.5 4.5l1-1.5 2 .8c-.3 1.3-1.3 2-2.5 1.8-3-.6-5.5-3.1-6-6-.2-1.2.5-2.2 1.8-2.5l.8 2z"/>',
    "telefone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "mapa": '<path d="M12 21s-6-5.5-6-11a6 6 0 0 1 12 0c0 5.5-6 11-6 11z"/><circle cx="12" cy="10" r="2.2"/>',
    "busca": '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>',
    "sino": '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
    "relogio": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "alerta": '<path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>'
              '<path d="M12 9v4M12 17h.01"/>',
    "check": '<path d="M5 12l5 5L20 7"/>',
    "apagar": '<path d="M21 5H9l-6 7 6 7h12z"/><path d="M17 9l-5 6M12 9l5 6"/>',
    "nuvem_ok": '<path d="M7 18a5 5 0 0 1-.6-9.96A6 6 0 0 1 18 9a4.5 4.5 0 0 1-.5 9H7z"/><path d="M9.5 13l2 2 3.5-3.5"/>',
    "nuvem_off": '<path d="M7 18a5 5 0 0 1-.6-9.96A6 6 0 0 1 18 9a4.5 4.5 0 0 1-.5 9H7z"/><path d="M4 4l16 16"/>',
}


def svg_para_png(svg: str, destino: Path, largura: int) -> None:
    tmp = destino.with_suffix(".svg")
    tmp.write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(largura), "-h", str(largura), "-o", str(destino), str(tmp)], check=True)
    tmp.unlink()


def logo_base(tamanho: int) -> Image.Image:
    return Image.open(ASSETS / "logo_origem.png").convert("RGBA").resize((tamanho, tamanho), Image.LANCZOS)


def icone_app(logo: Image.Image) -> Image.Image:
    """O obturador do PC já vem num quadrado escuro arredondado: só aumenta para 512."""
    return logo.resize((512, 512), Image.LANCZOS)


def com_faixa_teste(img: Image.Image) -> Image.Image:
    img = img.copy()
    w, h = img.size
    d = ImageDraw.Draw(img)
    altura = int(h * 0.26)
    d.rectangle([0, h - altura, w, h], fill=AMBAR)
    f = ImageFont.truetype(str(FONTE), int(altura * 0.62))
    txt = "TESTE"
    bx = d.textbbox((0, 0), txt, font=f)
    d.text(((w - (bx[2] - bx[0])) / 2 - bx[0], h - altura + (altura - (bx[3] - bx[1])) / 2 - bx[1]),
           txt, fill="white", font=f)
    mascara = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mascara).rounded_rectangle([0, 0, w - 1, h - 1], radius=int(w * 7 / 32), fill=255)
    fundo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fundo.paste(img, (0, 0), mascara)
    return fundo


def presplash(logo: Image.Image, teste: bool) -> Image.Image:
    w, h = 720, 720
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    lado = 300
    menor = logo.resize((lado, lado), Image.LANCZOS)
    img.paste(menor, ((w - lado) // 2, 150), menor)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(str(FONTE), 50)
    txt = "Sistema Fotográfico"
    bx = d.textbbox((0, 0), txt, font=f)
    d.text(((w - (bx[2] - bx[0])) / 2, 490), txt, fill="#E6EAF0", font=f)
    if teste:
        f2 = ImageFont.truetype(str(FONTE), 30)
        t2 = "Versão de Teste"
        bx = d.textbbox((0, 0), t2, font=f2)
        largura = bx[2] - bx[0] + 40
        x0 = (w - largura) // 2
        d.rounded_rectangle([x0, 575, x0 + largura, 625], radius=25, fill="#3A2A12")
        d.text((x0 + 20 - bx[0], 600 - (bx[3] + bx[1]) / 2), t2, fill="#F5B83D", font=f2)
    return img


def main():
    ICONES.mkdir(parents=True, exist_ok=True)
    logo = logo_base(512)
    logo.save(ASSETS / "logo.png")
    icone = icone_app(logo)
    icone.save(ASSETS / "icone_oficial.png")
    com_faixa_teste(icone).save(ASSETS / "icone_teste.png")
    presplash(logo, False).save(ASSETS / "abertura_oficial.png")
    presplash(logo, True).save(ASSETS / "abertura_teste.png")
    for nome, corpo in ICONES_SVG.items():
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#fff" '
               'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + corpo + "</svg>")
        svg_para_png(svg, ICONES / f"{nome}.png", 96)
    print("Imagens geradas em", ASSETS)


if __name__ == "__main__":
    main()

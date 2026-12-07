# Sistema Fotográfico — app do celular (Android)

App Android do Sistema Fotográfico: mostra a agenda, o evento de hoje, o próximo evento,
as vendas do mês, o saldo das plataformas (liberado / bloqueado / total), os dias livres,
o fluxo de trabalho e os clientes. Pelo celular dá para cadastrar trabalho e cliente,
remarcar, cancelar, marcar "não compareci" e alterar horário/local/nome.

O celular **nunca abre o banco**. Ele troca arquivos com o sistema do PC por uma pasta
na nuvem (igual ao app do Controle Financeiro). Detalhes: `PROTOCOLO.md`.

## Duas versões

| | Teste | Oficial |
|---|---|---|
| Nome no celular | Sistema Fotografico Teste | Sistema Fotografico |
| Pacote | `com.sistemafotografico.sistemafotograficoteste` | `com.sistemafotografico.sistemafotografico` |
| Ícone | obturador com faixa **TESTE** | obturador |
| Nuvem (padrão) | Dropbox | OneDrive |
| Pasta | `Sistema Fotografico/celular_teste` | `Sistema Fotografico/celular` |
| Conversa com | `python main.py` (modo de teste do PC) | o sistema instalado |

As duas podem ficar instaladas juntas no celular.

## Ligar no PC

Sistema Fotográfico → **Configurações → Celular** → marque **App do celular pelo** e escolha
a nuvem (Dropbox no teste, OneDrive no oficial). O sistema cria a pasta e grava o `resumo.json`.
Ele troca os dados ao abrir, ao fechar e no botão **Atualizar agora**.

## Gerar os APKs (GitHub)

1. Crie um repositório no GitHub (ex.: `sistema-fotografico-celular`) e envie **esta pasta**
   (`app_celular`), com a pasta `.github` (se o Windows não mostrar, o workflow também está
   em `github/gerar-apk.yml`: crie no GitHub o arquivo `.github/workflows/gerar-apk.yml` com o
   mesmo conteúdo).
2. A cada envio que mexe em `celular/` o GitHub gera os dois APKs. Para gerar sem mudar nada:
   aba **Actions** → **Gerar APK do celular** → **Run workflow**.
3. No fim (20–30 min na primeira vez) baixe os artefatos **app-sistema-fotografico-teste** e
   **app-sistema-fotografico-oficial** (cada um é um .zip com o APK).
4. Passe o APK para o celular e instale (o Android pede para permitir "fontes desconhecidas").

Versão nova do app: troque o número em `celular/nucleo/versao.py` (e as novidades).

## Pastas

```
celular/
  main.py            abre o app (no Teste grava Download/sistema_fotografico_log.txt)
  app.py             o app: navegação, sincronização, pedidos
  nucleo/            regras sem tela (dá para testar no PC)
    config.py        TESTE = True/False, pastas, serviço padrão
    fila.py          pedidos na fila / enviados / resumo do PC
    dados.py         junta o resumo do PC com os pedidos ainda não aplicados
    armazenamento.py OneDrive e Dropbox
  ui/                telas (Início, Agenda, Trabalho, Novo, Clientes, Plataformas, Dias livres, Ajustes)
  assets/            ícones, abertura, fontes
ferramentas/gerar_imagens.py   refaz os ícones a partir de assets/logo_origem.png (obturador do PC)
testes/teste_nucleo.py         testa celular → nuvem → resumo → celular
```

Testar no PC: `python testes/teste_nucleo.py`

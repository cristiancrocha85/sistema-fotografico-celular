# Troca de arquivos entre o celular e o PC

O celular **nunca abre o banco SQLite**. Ele conversa com o Sistema Fotográfico só por
arquivos JSON numa pasta da nuvem. O lado do PC está em `servicos/app_celular.py`.

| Versão  | Serviço padrão | Pasta na nuvem                         |
|---------|----------------|----------------------------------------|
| Teste   | Dropbox        | `Sistema Fotografico/celular_teste/`   |
| Oficial | OneDrive       | `Sistema Fotografico/celular/`         |

```
Sistema Fotografico/celular/
├── pendentes/                 ← o celular grava (um arquivo por pedido); o PC apaga ao aplicar
│   └── erros/                 ← o PC move para cá o que não deu para aplicar (+ .txt com o motivo)
├── resumo.json                ← o PC grava (o celular só lê)
└── celular.json               ← o celular grava ao conectar (só para o PC achar a pasta)
```

Se o app do Dropbox for do tipo **App folder**, o Dropbox guarda os arquivos em
`Dropbox/Apps/<nome do app>/Sistema Fotografico/...`. O PC procura o `celular.json` (ou a pasta
`pendentes`) dentro de `Apps/` e passa a usar essa pasta sozinho.

Valores em **centavos** (inteiro). Datas `aaaa-mm-dd`, horários `hh:mm`. UTF-8.

## 1. Celular → PC: `pendentes/*.json`

Todos têm `versao`, `acao`, `id` (32 letras/números, único), `criado_em` e `dispositivo`.
O PC aplica primeiro os `novo_cliente` e depois o resto na ordem de `criado_em`.
Cada `id` é aplicado uma vez só (fica em `tb_CelularImportados` como `app|<id>`).

| acao | campos | efeito |
|---|---|---|
| `novo_cliente` | `nome`, `tipo_pessoa`, `documento` (CPF/CNPJ, obrigatório), `telefone`, `email`, `endereco`, `observacao` | cadastra o cliente |
| `novo_trabalho` | `evento`, `tipo`, `data`, `horario`, `local`, `particular`, `observacao`; plataforma: `plataforma`; particular: `cliente_id` (0 = cliente novo, vale o nome), `cliente`, `prazo_entrega` (0 = padrão) | entra na Agenda |
| `situacao` | `trabalho_id`, `data_atual`, `situacao` (`remarcar`, `aguardando`, `cancelado`, `nao_compareci`, `normal`), `nova_data`, `novo_horario`, `motivo` | mesma regra do botão Situação da Agenda |
| `alterar_trabalho` | `trabalho_id`, `data_atual`, `horario`, `local`, `evento`, `observacao` (só o que mudou) | muda e anota na observação |

`data_atual` serve de conferência: se o trabalho já estiver em outra data, o pedido é recusado.
As regras são as mesmas do cadastro pelo Google Forms (`bll/celular_bll.py`).

## 2. PC → celular: `resumo.json`

Gravado ao abrir o sistema (depois de aplicar os pedidos), ao fechar e no **Atualizar agora**
(arquivo temporário + troca de nome, para o celular nunca ler pela metade).

```json
{
  "versao": 1, "gerado_em": "2026-12-06T08:00:00", "sistema": "2.6.0", "hoje": "2026-12-06",
  "trabalhos": [{"id": 12, "data": "2026-12-20", "horario": "16:00", "evento": "Casamento Ana",
                 "tipo": "Treinos", "particular": true, "plataforma": "", "cliente_id": 1,
                 "cliente": "Ana Souza", "local": "Canoas", "status": "Agendado", "observacao": "",
                 "prazo_entrega": 30,
                 "fluxo": {"etapa": "Edição Inicial", "ordem": 1, "total": 5, "situacao": "Faltam 10 dias", "cor": "ok"},
                 "valores": {"total": 300000, "sinal": 100000, "parcelas": 2, "forma": "Pix"},
                 "contrato": {"situacao": "Enviado", "numero": ""}}],
  "clientes": [{"id": 1, "nome": "Ana Souza", "tipo_pessoa": "Pessoa Física", "documento": "…",
                "telefone": "51999998888", "email": "", "endereco": "", "trabalhos": 1, "ultimo": "2026-12-20"}],
  "plataformas": [{"nome": "Fotop", "liberado": 50000, "bloqueado": 12000, "total": 62000, "vendas_mes": 10000,
                   "trabalhos": 3, "trabalhos_ano": 3, "vendas_6m": [{"mes": "DEZ", "valor": 10000}],
                   "extrato": [{"data": "2026-12-01", "descricao": "…", "tipo": "Venda", "valor": 1500}]}],
  "plataformas_nomes": ["Fotop"], "tipos_evento": ["Corrida"],
  "financeiro": {"mes": 12, "vendas_mes": 10000, "vendas_mes_anterior": 20000, "gastos_mes": 500,
                 "por_plataforma": {"Fotop": 10000}},
  "avisos": [{"titulo": "Entregas atrasadas", "texto": "…", "cor": "erro"}],
  "fluxo": [{"etapa": "Edição", "quantidade": 2}],
  "prazo_entrega_padrao": 30,
  "app_confirmados": ["id já aplicado", "…"],
  "app_erros": [{"id": "id recusado", "motivo": "plataforma 'X' não existe"}]
}
```

- Trabalhos: dos últimos 60 dias em diante. `cor`: `erro`, `pendente`, `ok`, `azul`, `roxo`, `fraco`.
- `app_confirmados`: pedidos aplicados nos últimos 60 dias (o celular tira da lista "enviados").
- `app_erros`: pedidos em `pendentes/erros` (o celular mostra em vermelho até você apagar o aviso).

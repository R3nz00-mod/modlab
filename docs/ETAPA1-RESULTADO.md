# ModLab Universal — Resultado da etapa 1 (núcleo)

Data: 2026-12-26 · Começada por ordem do Rafael ("Começa a etapa 1 do ModLab")

## O que foi construído

`src/zz_modlab.rpy` v0.2-etapa1 — arquivo único, 33.985 bytes,
SHA-256 `1959c91a45554c2ad457f706d71e10e89b5466f6eba58ddc7b23b09f8d2d2f41`.
Sobre as APIs provadas na etapa 0, entrou o núcleo completo:

- **Abas**: Variáveis · Watch · Labels · Histórico · Config, tudo em PT-BR.
- **Busca com sinônimos PT→EN**: "dinheiro" acha `money`, "amor" acha
  `love_points`, "confianca" (sem acento) acha `game.trust`.
- **Grupos automáticos**: Dinheiro, Relacionamento, Tempo, Progresso, Flags,
  Texto, Outros — filtro por toque, sem precisar digitar.
- **Edição completa**: −10/−1/+1/+10, alternar booleano, **valor exato** e
  **texto** com campo editável e validação (valor inválido não toca na variável).
- **Backup automático** antes da primeira edição da sessão, histórico com
  desfazer e limpar.
- **Persistência real**: histórico, watch e configurações em `modlab.json` na
  pasta de saves do jogo — sobrevivem entre sessões e entre processos.
- **Watch**: fixar variáveis na lista; elas aparecem no canto da tela durante
  o jogo, com liga/desliga na Config.
- **Labels**: lista buscável, label atual rastreada, pulo com confirmação e
  backup antes.
- **Config**: botão na tela, watch, backup automático, modo
  Laboratório/Jogador (Jogador esconde o que não é stat reconhecido),
  backup manual e **exportar diagnóstico** em JSON (labels, telas, variáveis
  e menus de choice com efeitos — a ponte para o walkthrough automático da V2).
- **Layout responsivo**: paisagem 1280×720 e retrato 720×1280 testados com
  print; no retrato os grupos quebram em duas linhas e as linhas enxugam.

Itens que o plano colocava na etapa 2 (watch, labels, config persistente)
foram puxados para cá porque as APIs já estavam provadas — a etapa 2 vira
polimento/validação, e o próximo salto é jogo real (etapa 3).

## Verificação (evidência em `test-results/`)

- **Lint** SDK 8.6.2: exit 0 (`lint-etapa1.txt`).
- **Autoteste runtime: 28/28** (`resultado-etapa1.json`), incluindo regressão
  da etapa 0, sinônimos, grupos, valor exato válido/inválido, edição de texto,
  backup automático, watch/histórico/config persistindo em JSON, modo Jogador
  filtrando, diagnóstico exportado com menus e backup manual.
- **Pulo de label** testado em processo separado: confirmação → backup →
  jump → label de destino executou (`jump-ok.json`).
- **Prints**: busca "dinheiro" isolando `money` 500 em paisagem
  (`painel-etapa1.png`), painel completo em retrato
  (`painel-etapa1-retrato.png`), aba Config (`painel-etapa1-config.png`).
- **Zero rede**: nenhum import de rede no código (grep).

## Descoberta cara desta etapa

No script Ren'Py, `list`/`dict`/`set` são as versões *revertable* (rollback):
`isinstance(valor_do_json, list)` retorna **falso** para a lista pura que vem
do `json.load`. Isso fazia histórico/config "não persistirem" silenciosamente.
Correção: comparar contra os tipos builtin (`builtins.list` etc.). Junto,
o estado do ModLab saiu do namespace do store para um módulo em `sys.modules`,
fora do alcance do rollback. Sem o autoteste, esse bug só apareceria no uso
real, como "o histórico some".

## Limites honestos

- Clique/toque nos botões e tecla Alt+M ainda não simulados; funções por trás
  testadas direto e telas fotografadas renderizando.
- Teclado de busca em build de PC no DroidDeck: não validado em aparelho —
  por isso grupos/filtros por toque existem ao lado da busca digitada.
- Ren'Py 7/Python 2: subconjunto compatível, ainda sem prova em SDK/jogo 7.x.
- Nada instalado em jogo real ainda.

## Próximo passo

Etapa 3: perfil do Dating Joyce (trust/attraction/lust/day/act com nomes em
PT-BR) e teste no jogo completo aqui — lint antes/depois, editar, salvar/
carregar, desfazer — antes de qualquer pacote para o aparelho do Rafael.

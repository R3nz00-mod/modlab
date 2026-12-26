# ModLab Universal — Resultado da etapa 0 (protótipo de APIs)

Data: 2026-12-26 · Aprovada pelo Rafael ("Aprova o plano e começa a etapa 0")
Nome adotado: **ModLab Universal** (recomendação do plano, sem objeção dele)

## O que foi construído

- `src/zz_modlab.rpy` — protótipo em arquivo único, 10.091 bytes,
  SHA-256 `4bbb4c9e83802b453a3182f25bbc072e4b203a9858113ae904436c21ee287758`.
  Namespace próprio (`modlab`), overlay registrada em `config.overlay_screens`,
  botão MODLAB + atalho Alt+M, painel com lista rolável de variáveis,
  botões −1/+1/+10, alternar booleano, Backup de save, Desfazer e Fechar.
- `test-project/` — projeto sintético Ren'Py com variáveis de todos os tipos
  (int, bool, str, lista, dict, objeto com atributos, persistent) e autoteste
  que grava `resultado-etapa0.json` e fotografa o painel aberto.

## Verificação (evidência em `test-results/`)

- **Lint** no Ren'Py SDK 8.6.2: exit 0, sem erros (`lint-etapa0.txt`).
- **Runtime** headless (Xvfb): exit 0, sem exceção, **13/13 checks** (`resultado-etapa0.json`):
  descobre variável simples, atributo de objeto (`game.trust`), bool;
  lista/dict como somente leitura; ignora internos do Ren'Py;
  edita int, edita atributo de objeto, alterna bool, rejeita tipo inválido,
  desfazer restaura valor exato, lista labels, backup de save criado e legível.
- **Print do painel** aberto com valores pós-edição (`painel-etapa0.png`):
  11 variáveis, 3 labels, histórico com 3 edições, `money` 275, `game.trust` 15.
- **Zero rede**: nenhum import de socket/urllib/requests/http no código (grep).

## Descobertas que mudaram o código (pagas no teste)

1. Namespace `init python in modlab` **não** injeta `config`/`store`/`renpy`:
   é preciso importar (`renpy.store`, `renpy.config`, `renpy.exports`).
   As funções públicas (`save`, `can_load`, `get_all_labels`, `restart_interaction`)
   moram em `renpy.exports`, não no módulo `renpy` cru.
2. A descoberta crua do `store` vem poluída com namespaces internos do Ren'Py
   (achievement, audio, build, director, wavedash, o próprio modlab...):
   filtro por `StoreModule` + lista de internos. Sem isso, o painel mostraria
   dezenas de variáveis que não são do jogo.
3. Lista/dict de jogo são `RevertableList`/`RevertableDict` (módulo `renpy.revertable`,
   por causa do rollback): o filtro de tipos internos precisa abrir exceção
   para coleções, senão inventário/stats somem do painel.
4. Valor exibido precisa escapar `[` **e** `{`: um dict cru no texto da tela
   vira "text tag" desconhecida e derruba a renderização.
5. Viewport sem largura explícita renderiza vazia em projeto sem gui:
   `side` + viewport com `xsize` fixo resolve; a etapa 1 precisa de layout
   responsivo de verdade (retrato/paisagem/resoluções).

## Limites honestos (não testado ainda)

- Alt+M declarado na tela e aceito pelo lint/runtime, mas **tecla não foi
  pressionada** no teste headless — validar na etapa 1/manual.
- Clique nos botões do painel não foi simulado; as funções por trás deles
  foram testadas direto (editar/desfazer/backup).
- Compatibilidade Ren'Py 7/Python 2: código escrito em subconjunto compatível,
  mas sem Python 2 local para provar sintaxe — limite declarado até testar
  num jogo/SDK 7.x.
- Nada instalado em jogo real ainda; Dating Joyce é a etapa 3.

## Próximo passo

Etapa 1 (núcleo): abas Variáveis/Watch/Labels/Histórico/Config, busca com
sinônimos PT→EN, agrupamento por tipo de stat, edição de texto e valor exato,
layout responsivo e histórico persistente — sobre estas APIs já provadas.

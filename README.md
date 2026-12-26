# ModLab Universal

Cheat universal para jogos Ren'Py, em português, em um único arquivo `.rpy`
aberto e leve. Código original (clean-room), sem rede e sem fontes embutidas.

> ## ⚠️ FASE DE TESTES — USE POR SUA CONTA E RISCO
>
> Este projeto está em **fase de testes** e ainda **não é uma versão estável**.
> Pode haver bugs, erros, travamentos e comportamento inesperado dependendo do
> jogo, da versão do Ren'Py e do ambiente (PC, JoiPlay, DroidDeck etc.).
>
> **Ele pode corromper saves.** Antes de usar em qualquer jogo:
>
> 1. Faça backup manual da pasta de saves do jogo.
> 2. Teste primeiro em um save descartável, nunca no seu save principal.
> 3. Não salve por cima do save bom depois de editar variáveis sem conferir
>    se o jogo continuou funcionando.
>
> Editar variáveis pode quebrar a lógica de um jogo (rotas, condições,
> índices, estados), mesmo quando o painel em si funciona. Pular labels pode
> deixar o jogo em estado inconsistente. Não há garantia de compatibilidade
> com nenhum jogo específico.

## Versão atual

- `zz_modlab.rpy` — **0.2.3** (versão que funciona, testada em jogo real:
  Where the Heart Is Season 2 via JoiPlay, Ren'Py 8.5.0)
- `zz_diag.rpy` — **1.1** (diagnóstico universal, somente leitura)

## O que faz

Painel dentro do jogo, com botão **MODLAB** na tela e atalho **Alt+M**:

- **Variáveis**: descoberta automática das variáveis do jogo, busca com
  sinônimos em português (ex.: "dinheiro" acha `money`/`argent_points`,
  "amor" acha `love_points`), grupos automáticos (Dinheiro, Relacionamento,
  Tempo, Progresso, Flags, Texto, Outros) e edição validada por tipo
  (-10/-1/+1/+10, alternar booleano, valor exato e texto).
- **Watch**: variáveis fixadas aparecem no canto da tela durante o jogo.
- **Labels**: lista buscável de labels, label atual rastreada e pulo com
  confirmação e backup antes.
- **Histórico**: toda edição registrada, com desfazer; histórico, fixadas e
  configurações persistem entre sessões em `modlab.json` na pasta de saves.
- **Config**: mostrar botão, mostrar watch, backup automático, modo
  Laboratório/Jogador, backup manual e exportar diagnóstico em JSON.
- Backup automático por **cópia de arquivo** do save mais recente antes da
  primeira edição da sessão (nunca save pelo motor no meio da interação).

Sem rede, sem fontes embutidas, sem sobrescrever telas do jogo: usa uma
overlay própria registrada em `config.overlay_screens`.

## Instalação

1. Faça backup da pasta de saves do jogo.
2. Solte `zz_modlab.rpy` dentro da pasta `game/` do jogo, ao lado dos
   arquivos do jogo (ex.: ao lado de `archive.rpa`).
3. Abra o jogo e toque no botão **MODLAB** (ou Alt+M no PC).
4. Para desinstalar: apague `zz_modlab.rpy` e o `zz_modlab.rpyc` gerado.

Teste isolado: não rode junto com outros cheats/mods na primeira vez, para
saber a origem de qualquer erro.

## Diagnóstico universal (`zz_diag.rpy`)

Solte na pasta `game/` de qualquer jogo Ren'Py e abra o jogo. Ele gera
`diag_modlab.json` na pasta do jogo e na pasta de saves, com nome/versão do
jogo, versão do Ren'Py, labels, variáveis com tipo e valor, amostra de
dicionários aninhados, variáveis `persistent` e todos os menus de choice com
arquivo, linha, condição e efeitos. Botão **DIAG** (ou Alt+D) gera de novo,
útil depois de carregar um save. Somente leitura, sem rede. Para remover,
apague `zz_diag.rpy` e `zz_diag.rpyc`.

## Estado do desenvolvimento

- Etapa 0 (protótipo de APIs) e Etapa 1 (núcleo) concluídas e provadas em
  projeto sintético: lint limpo no Ren'Py SDK 8.6.2, autoteste 29/29.
- Núcleo provado em jogo real (Where the Heart Is Season 2, JoiPlay).
- Ainda não feito: perfil por jogo (busca/grupo por nome de personagem),
  pacote V1 fechado, walkthrough automático nas choices, edição de
  dicionário aninhado, edição de `persistent` e compatibilidade provada
  com Ren'Py 7.
- Detalhes em `docs/PLANO-V1.md`, `docs/ETAPA0-RESULTADO.md` e
  `docs/ETAPA1-RESULTADO.md`. Harness de teste em `testes/script-teste.rpy`.

## Lições de compatibilidade (não regredir)

- Nunca usar interpolação `[expressão]` em texto de tela: quebra em Ren'Py
  mais antigo. Montar texto por concatenação.
- Ação de tela (botão de overlay) **nunca retorna valor**: o retorno vira
  retorno da interação e um menu de choice aberto embaixo interpreta como
  índice da opção, derrubando o jogo.
- Backup de save por cópia de arquivo, nunca `renpy.save()` durante a
  interação/menu.
- `list`/`dict`/`set` no script Ren'Py são as versões revertable; comparar
  com os tipos builtin ao validar dados vindos de JSON.

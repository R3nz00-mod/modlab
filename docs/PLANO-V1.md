# Cheat universal Ren'Py nosso — Plano da V1

Data: 2026-12-26 · Status: plano para aprovação do Rafael, nada implementado ainda
Referência de funções: URM (`0x52_URM_9_g046.rpa`) — clean-room, sem copiar código, telas ou textos dele.

## 1. Objetivo

Um cheat universal para jogos Ren'Py, nosso, em código aberto legível, feito para o uso real do Rafael: jogar no celular via DroidDeck (build de PC) e JoiPlay, em PT-BR, sem quebrar save.

Critério de "pronto" da V1 (tudo verificável):

- Instala copiando **1 arquivo `.rpy`** para a pasta `game/` do jogo; desinstala apagando esse arquivo (e o `.rpyc` gerado).
- Abre por botão discreto na tela **e** por Alt+M; fecha sem deixar rastro na tela.
- Lista, busca e edita variáveis numéricas, booleanas e de texto, incluindo atributos de objetos (ex.: `game.trust` do Dating Joyce).
- Toda edição tem **desfazer** e fica registrada em histórico; antes da primeira edição da sessão, cria **backup de save** em slot próprio.
- Watchpanel com variáveis fixadas, busca e pulo de labels com aviso.
- **Zero rede**: nenhum import de rede no código, conferido por script de verificação. (Motivo concreto: em 2026-12-26 o log do University of Choices mostrou o URM se auto-atualizando sozinho dentro do jogo.)
- Arquivo leve (meta: abaixo de 150 KB, sem fontes embutidas — usa a fonte do próprio jogo).
- Testado de verdade: projeto sintético no Ren'Py SDK 8.6.2 + Dating Joyce completo (lint antes/depois, abrir, editar, salvar/carregar). Só é chamado de estável depois do teste do Rafael no DroidDeck.

## 2. Fora do escopo da V1 (fica para depois, de propósito)

- Walkthrough automático nas choices (anotar ganho/perda de stat) — é a V2, o analisador de choices.
- Mostrar choices ocultas, codeview, substituição de texto/renomear personagem, customização de textbox — funções do URM que não são o gargalo.
- Editar estruturas aninhadas (listas/dicionários/objetos dentro de objetos): na V1 elas aparecem como leitura/resumo. Editar isso sem quebrar save exige desenho próprio (V1.1).
- Desbloquear galeria/conteúdo: fora, pela regra já registrada do Laboratório.
- Perfil automático do jogo: V3. Na V1 o perfil é um arquivo opcional escrito por nós.

## 3. Arquitetura

Arquivo único `zz_cheat_universal.rpy` (prefixo `zz_` para carregar por último, `init 999`), tudo em namespace próprio para não colidir com o jogo:

- **Sem sobrescrever telas do jogo** (`say`, `input`, etc. intactas — é onde mods tipo Shawn quebram a cada atualização). Só uma tela overlay própria registrada em `config.overlay_screens`, padrão já provado no mod do Dating Joyce.
- **Compatível com Ren'Py 7 e 8**: subconjunto de Python que roda nos dois (Ren'Py 7 usa Python 2.7; o 8 usa Python 3). Sem f-strings, sem sintaxe exclusiva de um dos dois. Isso importa porque muito jogo antigo ainda é 7.x.
- **Sem `eval`/`exec` de texto digitado**: edição só aceita número, booleano ou texto puro, com validação de tipo.
- **Defensivo por variável**: a descoberta envolve cada variável em tratamento de erro; um objeto estranho do jogo não derruba o painel inteiro. Botão "re-escanear" para variáveis criadas depois do início.
- **Configuração e histórico** em JSON na pasta de saves do jogo (`config.savedir`), com reserva para `persistent` se a escrita falhar. Como cada jogo tem sua pasta, a configuração fica naturalmente separada por jogo.
- **Perfil opcional** `cheat_perfil.json` na pasta `game/`: nomes amigáveis em PT-BR, grupos, faixas de valor, presets de +/−, variáveis escondidas e watch padrão. Sem perfil, funciona genérico; com perfil, vira "modo Jogador" daquele jogo.

## 4. Funções da V1, em detalhe

### 4.1 Abertura e painel
- Botão pequeno e discreto num canto configurável (padrão: canto superior esquerdo), que pode ser escondido nas configurações, restando só o atalho de teclado.
- Painel modal em PT-BR com abas: **Variáveis · Watch · Labels · Histórico · Config**.
- Layout responsivo (retrato/paisagem, resoluções variadas), alvos de toque grandes, paginação da lista (50 por página) para não travar em jogo com milhares de variáveis.

### 4.2 Variáveis
- Descoberta: variáveis do `store` + atributos simples de objetos de um nível (`game.trust`), ignorando módulos, funções, classes e internos do Ren'Py.
- Agrupamento por heurística de nome (dinheiro, relacionamento, tempo/dia, progresso, flags, outros) e busca com sinônimos PT→EN (`dinheiro` acha `money`/`cash`; `amor` acha `love`/`affection`).
- Edição por tipo: número com botões −/+ em passos configuráveis e campo de valor exato; booleano com liga/desliga; texto com campo editável. Faixa de valor respeitada quando o perfil define uma.
- Variáveis `persistent`: só no modo Laboratório, com confirmação reforçada (elas sobrevivem ao save e afetam o jogo inteiro).
- Dois modos: **Jogador** (só o que o perfil/heurística reconhece como stat, nomes em PT-BR) e **Laboratório** (tudo, nome cru). Padrão: Jogador quando há perfil, Laboratório quando não há.

### 4.3 Segurança de save (o diferencial contra o URM)
- Antes da primeira edição de cada sessão: backup automático em slot próprio (`cheat_backup`), sem tocar nos slots do jogador.
- Cada edição vira uma transação no histórico: variável, valor antigo, valor novo, label atual. **Desfazer** restaura o valor antigo exato, um passo por vez.
- Pulo de label e edição de `persistent` pedem confirmação explícita.
- Restaurar backup é uma ação separada e confirmada, nunca automática.

### 4.4 Watchpanel
- Fixar variáveis para ver o valor ao vivo num canto da tela durante o jogo, com liga/desliga rápido. Atualiza sem precisar abrir o painel.

### 4.5 Labels
- Lista buscável de todas as labels do jogo (escondendo internas começadas com `_`), mostra a label atual e permite pular com aviso + backup antes. Serve para revisitar cena e para descoberta no Laboratório.

### 4.6 Exportar diagnóstico
- Botão que gera um JSON com labels, telas, variáveis e menus de choice com seus efeitos em código — mesma ideia do `zz_diag_uoc.rpy` já feito para o University of Choices. É a ponte para a V2 (walkthrough automático) e para criar perfis novos sem precisar do jogo inteiro.

## 5. Etapas com portão de teste

Cada etapa só avança com a anterior verificada; print/resultado real vale mais que leitura de código.

0. **Protótipo de APIs** — projeto sintético no SDK 8.6.2 com variáveis de todos os tipos (número, booleano, texto, objeto com atributos, lista, `persistent`): provar descoberta, overlay, atalho de teclado, backup de save e leitura de labels. Lint limpo + abrir e fotografar o painel.
1. **Núcleo** — painel, abas, lista/busca/grupos de variáveis, edição validada, histórico e desfazer. Teste no projeto sintético, incluindo casos de borda (valor inválido, variável que some, objeto que levanta erro).
2. **Watch, labels e configurações** — watchpanel ao vivo, pulo de label com backup, persistência de config/histórico entre sessões.
3. **Perfil + jogo real** — perfil do Dating Joyce (stats conhecidos: trust/attraction/lust/day/act), instalar no jogo completo aqui, lint antes/depois sem erro novo, editar trust e conferir, salvar/carregar e conferir que o valor persiste e o desfazer funciona.
4. **Pacote V1** — arquivo final + README em PT-BR (instalar, usar, desinstalar, limites honestos) + checklist curto de teste no DroidDeck. Instalação no aparelho/jogo do Rafael só com aprovação dele, e o primeiro teste é **sem o URM e sem o mod do Shawn instalados junto**, para isolar qualquer conflito. O perfil do University of Choices entra quando o `diag_uoc.json` voltar.

Verificação automática em toda build (script nosso): lint, busca por imports de rede proibidos, tamanho do arquivo, hash registrado na memória do Laboratório.

## 6. Riscos conhecidos e como o plano trata

- **Jogo em Ren'Py 7 (Python 2)**: código em subconjunto compatível; se um SDK 7.x for obtível, entra na matriz de teste; senão, checagem de sintaxe Python 2 e limite declarado.
- **Conflito com outro mod** (URM/Shawn juntos): não sobrescrevemos telas do jogo, namespace próprio; teste inicial isolado.
- **Teclado de busca no DroidDeck**: campo de texto em build de PC pode ser chato no toque; por isso grupos/filtros por toque existem ao lado da busca digitada. Validar no teste dele.
- **Variável com objeto complexo ou propriedade que levanta erro**: isolamento por variável, painel não cai junto.
- **Performance em jogo gigante**: descoberta com cache, paginação e re-escaneamento manual, nunca a cada frame.
- **Save quebrado por edição**: backup prévio + desfazer + confirmações; mesmo assim, limite honesto no README — cheat genérico sempre tem risco, o desenho reduz, não elimina.

## 7. Decisões do Rafael (com a minha recomendação)

1. **Nome da ferramenta** — recomendo um nome próprio do Laboratório, curto, para o arquivo e o painel. (Sugestões na conversa.)
2. **Botão visível por padrão** — recomendo sim, discreto e escondível; sem botão, no celular não há como abrir.
3. **Pulo de labels já na V1** — recomendo sim, com confirmação e backup; é metade do valor de descoberta.
4. **`persistent` só no modo Laboratório com confirmação** — recomendo sim.

Aprovado o plano (com ou sem ajustes), a execução começa pela etapa 0 e cada etapa chega com prova: lint, print do painel e o que foi/não foi testado.

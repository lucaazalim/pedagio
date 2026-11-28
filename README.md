# Pedágio: quanto a dívida técnica vai cobrar desta mudança?

Prova de conceito do trabalho integrador **LegacyTech: IA para Evolução de Sistemas Legados** (Tópicos em Engenharia de Software, PUC Minas, 2026/2). Trabalho individual de Luca Azalim.

Antes de alguém mexer num sistema legado, o Pedágio recebe o pedido de mudança (um ticket, em texto livre) e responde:

1. **Por onde essa mudança vai passar?** (a rota: arquivos que serão tocados ou afetados)
2. **Que dívidas técnicas estão nesse caminho e quanto de juros elas vão cobrar *desta* mudança?**
3. **O que fazer com cada uma agora:** refatorar antes, aproveitar a mudança, registrar para depois ou aceitar.

Cada afirmação da IA precisa citar evidências do repositório (métricas, histórico, linhas de código), e um verificador sem IA confere todas antes de o relatório ficar pronto.

Exemplo pronto: [`exemplos/13464-bcrypt/relatorio.html`](exemplos/13464-bcrypt/relatorio.html), sobre o ticket real [#13464](https://trac.edgewall.org/ticket/13464) do Trac ("Allow bcrypt authentication"). O arquivo [`COMPARACAO.md`](exemplos/13464-bcrypt/COMPARACAO.md), na mesma pasta, compara o que o Pedágio disse com o que os mantenedores fizeram de fato.

## O problema

Ferramentas como SonarQube, Arcan ou CodeScene fazem o **inventário** da dívida: listam centenas de alertas do sistema inteiro. O inventário não diz qual dívida importa *agora*. Na disciplina vimos que os **juros** são "o esforço adicional necessário para entender, modificar ou evoluir o sistema enquanto a dívida permanece". Eles são cobrados no momento em que alguém precisa mudar aquele código. Uma classe enorme que ninguém toca não cobra juros. Já um `if` confuso no caminho do ticket desta semana cobra.

Num sistema legado isso pesa mais, porque quem vai fazer a mudança muitas vezes não conhece o código, o conhecimento está concentrado em poucas pessoas e o histórico guarda decisões que ninguém documentou. O Pedágio leva a gestão da dívida para o ponto em que ela dói: a **análise de impacto de uma mudança concreta**.

## Como funciona

```
pedido de mudança ──▶ [1] IA localiza os pontos de mudança ──▶ [2] rota de impacto (sem IA)
                                                                     │
           relatório ◀── [5] verificador (sem IA) ◀── [4] IA diagnostica ◀── [3] tarifa de cada trecho (sem IA)
```

| Etapa | Quem faz | O que faz |
|---|---|---|
| 0. Base de evidências | sem IA | Lê o git numa revisão fixa. Para 180 módulos, levanta complexidade ciclomática (McCabe, via `ast`), churn, co-change (acoplamento lógico), autoria e idade do conhecimento, testes que importam cada módulo, quem importa quem e comentários SATD (TODO, FIXME, HACK, workaround…). Cada fato vira uma evidência com ID, por exemplo `CHURN:trac/web/auth.py`. |
| 1. Localizar | **IA** | Lê o pedido e um mapa compacto dos módulos e aponta os pontos de mudança, os símbolos que serão tocados e o tipo de manutenção. |
| 2. Rota | sem IA | Valida a resposta (descarta arquivos e símbolos inventados) e acrescenta três tipos de arquivo: as dependências que o código tocado usa, os vizinhos históricos (co-change) e os módulos que importam os símbolos tocados. |
| 3. Tarifa | sem IA | Dá a cada trecho uma nota de 0 a 100 com seis indicadores de pesos explícitos: exposição, complexidade, falta de testes, conhecimento concentrado, SATD e acoplamento de mudança. Posiciona o trecho na matriz exposição × impacto da disciplina. |
| 4. Diagnosticar | **IA** | Recebe um dossiê com só as evidências e o código da rota e devolve itens de dívida no formato TDI. Cada item traz tipo, frase de juros, filtro de quatro perguntas, estratégia, momento de tratar e como verificar. Também devolve os sinais **descartados**, os testes de caracterização e as perguntas para quem conhece o código. |
| 5. Verificar | sem IA | Confere se cada ID de evidência existe e pertence à rota. Confere também se cada linha citada existe no arquivo, na linha informada e com o texto copiado. Detecta linhas que não estavam no dossiê (vindas da memória do modelo) e contradições (a mesma evidência sustenta um item e é descartada). Cada item recebe o selo *verificado*, *parcial* ou *sem lastro*. |

Saídas, em `--saida`:
- `relatorio.html`: página única com o cupom do pedágio, a rota, a matriz, os itens com selo, os descartes e os bastidores;
- `backlog.md`: os itens no formato de registro de TDI da disciplina, prontos para virar issue;
- `resultado.json`: tudo o que foi calculado;
- `dossie.md`: exatamente o que a IA leu na etapa 4;
- `ia/`: as respostas gravadas da IA.

### O papel da IA, e por que só nessas duas etapas

A IA faz o que métrica não faz: **ler texto livre** (o ticket) e **julgar contexto**. O julgamento de contexto é decidir se um FIXME é dívida ou só trabalho pendente, ou se a complexidade de uma função importa para *esta* mudança. Todo o resto é determinístico, auditável e barato: as métricas, a rota, a nota e a checagem. A IA nunca recebe o repositório inteiro, só um dossiê montado pela ferramenta. Ela é obrigada a citar o que está no dossiê, e a ferramenta confere. É o oposto de "colar o código num chatbot".

### O que é original

| Ferramenta | O que faz | O que o Pedágio faz diferente |
|---|---|---|
| SonarQube, Arcan, ATDx | Inventário global de issues ou smells, com custo de remediação | Recorta pela mudança: só a dívida que esta mudança vai encontrar, com o juro *desta* mudança |
| CodeScene (hotspots) | Complexidade + frequência de mudança, no sistema todo | Usa a mesma ideia como um indicador da tarifa e junta autoria, testes, SATD e o julgamento da IA |
| SATDBailiff, DebtViz, TagDebt | Detectam e classificam SATD em comentários e issues | Trata o SATD como um sinal entre outros; a IA pode descartá-lo, com o motivo |
| AnaConDebt | Apoia a avaliação de juros e a priorização, preenchida por pessoas | Pré-preenche juros, estratégia e momento a partir de evidências, para uma pessoa revisar |

A combinação nova é **análise de impacto + gestão de dívida + IA verificada**, no momento em que a decisão de pagar ou não é tomada (refatoração preparatória × oportunística × registrar).

## Como rodar

Requisitos: [uv](https://docs.astral.sh/uv/) e git. Python 3.11 ou mais novo (o uv baixa, se preciso).

```bash
sh scripts/baixar_trac.sh
```

### Sem chave de API (reproduz a demonstração gravada)

```bash
uv run pedagio analisar --repo .cache/repos/trac --rev e6925096fc --pedido exemplos/ticket-13464.md --saida /tmp/pedagio-13464 --cache-ia exemplos/13464-bcrypt/ia --offline
```

O `--offline` faz a ferramenta rodar de verdade todas as etapas sem IA. As duas respostas da IA vêm das gravações em `exemplos/13464-bcrypt/ia/`. O resultado tem de sair idêntico ao exemplo publicado, e o teste `ReproducaoOffline` confere isso.

### Com IA (outro ticket, outra revisão, outro repositório)

Precisa de uma credencial da Anthropic: `ant auth login` (CLI oficial) ou a variável `ANTHROPIC_API_KEY`. Nunca coloque a chave no código ou no repositório.

```bash
uv run pedagio analisar --repo .cache/repos/trac --rev HEAD --pedido "Permitir que o administrador exporte a lista de tickets em JSON" --saida saida/json
```

Qualquer repositório git com código Python funciona em `--repo`. Cada análise custa cerca de US$ 0,20 a 0,40 com o Claude Opus 5.5.

### Testes

```bash
uv run python -m unittest -v
```

São 10 testes. Seis deles adulteram de propósito o diagnóstico gravado e mostram que o verificador barra cada caso: evidência inventada, linha deslocada, código inventado, linha que não estava no dossiê, contradição com os descartes e arquivo ou símbolo inventado.

## Avaliação

O Trac (sistema de tickets e wiki em Python, desde 2003, ~117 mil linhas, 13.500 commits) é um legado real: segue em uso, passou por Python 2 → 3 e, nos últimos anos, quase todos os commits vêm de uma ou duas pessoas. A avaliação é **retrospectiva**. Para cada ticket real corrigido desde 2019, o Pedágio vê o código *antes* da correção e só o texto do ticket. Depois comparamos o que ele apontou com os arquivos que os mantenedores de fato mudaram (`avaliacao/`).

| 49 tickets (amostra fixa de 97) | Arquivos apontados | Acerto (≥1 certo) | Acerto no 1º | Recall |
|---|---|---|---|---|
| BM25, sem IA | 6,0 | 76% | 45% | 71% |
| IA, só etapa 1 | 3,2 | 94% | 88% | 92% |
| Pedágio, IA + rota | 6,3 | 96% | 88% | 95% |

- Nos 22 tickets cujo texto não cita o nome de nenhum arquivo alterado, a IA acerta o primeiro arquivo em 77% dos casos; o BM25 acerta em 32%.
- **Contaminação.** O Trac é open source e o modelo pode ter visto as correções no treino. Por isso, os 15 tickets corrigidos depois do corte de conhecimento do modelo (junho de 2026) foram avaliados à parte. Neles, a IA acertou o primeiro arquivo em 93% dos casos e o BM25 em 20% ([`RESULTADOS-POS-CORTE.md`](avaliacao/RESULTADOS-POS-CORTE.md)).
- **Diagnóstico completo** em 6 tickets: 19 itens de dívida, todos com selo *verificado* (100% das afirmações ancoradas). Foram 10,8 sinais descartados por ticket, ou seja, a IA filtra mais do que acrescenta.
- Custo total da avaliação: US$ 4,99 (US$ 4,13 + US$ 0,86).

Para refazer: `uv run python avaliacao/avaliar.py --offline --amostra 2 --diagnostico 6` reproduz os números a partir das respostas gravadas. Sem `--offline`, chama a API de novo.

**O que a avaliação não mede.** Acertar os arquivos não prova que o diagnóstico de dívida está certo. O selo *verificado* garante que as evidências existem, não que a interpretação delas é boa. Para a qualidade do diagnóstico, a evidência aqui é qualitativa: a comparação com a correção real do #13464 e a leitura dos relatórios. A precisão da rota é baixa (16–20%) de propósito. Ela é um *candidate impact set*, e um falso positivo custa uma leitura a mais, enquanto um falso negativo custa uma surpresa em produção.

## Conceitos da disciplina na ferramenta

| Conceito | Onde aparece |
|---|---|
| Principal × juros; probabilidade dos juros (1.3, 4.6) | A tarifa mede juros *desta* mudança; a exposição (churn) é a probabilidade de juros futuros |
| Dívida ≠ bug ≠ trabalho pendente; filtro de 4 perguntas; frase-modelo (1.4) | Cada item traz o filtro preenchido e a frase "Isso é uma dívida porque, quando precisamos ___…" |
| Tipos de dívida (Ernst, Kazman e Delange) (1.5, 1.6) | Campo `tipo` de cada item |
| Conhecimento tácito, truck factor, heróis (1.15) | Indicador de conhecimento concentrado; perguntas dirigidas a quem mais mexeu no código |
| Legado, compreensão de programas, *feature location*, arqueologia de software (2.5–2.11) | Etapa 1; dossiê que triangula código, histórico e texto |
| Categorias de manutenção (2.12) | `tipo_de_manutencao`: corretiva, adaptativa, aditiva… |
| Sinal → evidência → TDI; SATD (3.1, 3.2) | Evidências com ID; o SATD é sinal, não prova; itens no formato TDI |
| "Métricas são lentes, não diagnósticos"; hotspots (3.3, 3.7) | Tarifa com pesos explícitos; sinais descartados |
| Análise de impacto: change set × impact set, co-change, dependências (3.5–3.8) | Etapa 2 (rota) |
| Estratégias de tratamento; refatoração preparatória e oportunística (3.9, 3.12) | `estrategia` e `momento` de cada item |
| Testes como rede de segurança; testes de caracterização (Feathers, bibliografia) | Seção "Antes de mexer" |
| Registro do TDI e backlog (4.2, 4.3) | `backlog.md` |
| Matriz exposição × impacto; scores e confiança (4.8) | Matriz do relatório; selo de verificação × confiança declarada |
| IA como "hipótese ou fonte auxiliar"; verificação acompanha geração (MC7, 4.12) | Etapa 5 e selos |

## Limitações e riscos

- **A IA pode errar com confiança.** O verificador pega evidências e citações inventadas. Não pega uma interpretação errada apoiada em evidências verdadeiras: o selo diz "isto existe", não "isto está certo". Por isso o relatório mostra a confiança declarada separada do selo, e cada item traz um "como verificar".
- **Contaminação de treino** em sistemas open source (ver Avaliação).
- **A nota é uma escolha.** Os pesos (`PESOS` em `pedagio/rota.py`) e os limites da matriz são explícitos e ajustáveis, mas arbitrários. Eles organizam a atenção, não medem a dívida em horas.
- **Só Python.** A base de evidências usa o `ast` do Python. Templates, JavaScript e SQL entram apenas pelo histórico (co-change), não pela estrutura.
- **Validação de símbolos.** Hoje só reconhece o que é definido no arquivo. Um nome reexportado (como `Markup` em `trac/util/html.py`) é barrado por engano: aconteceu 1 vez na avaliação.
- **Privacidade.** O pedido e trechos do código vão para a API da Anthropic. Para código proprietário, isso exige autorização da empresa (ou um modelo hospedado internamente).
- **Custo e latência.** Cada análise leva cerca de 1 minuto e custa cerca de US$ 0,20–0,40. O cache evita pagar duas vezes pela mesma pergunta.

### Planejado, não implementado

- Comentar o relatório direto no ticket ou no pull request (o "pedágio" aparecer onde a equipe já trabalha, como o TagDebt).
- Acompanhar se a dívida apontada cobrou juros de fato: comparar a previsão com o diff final e com o retrabalho nas semanas seguintes.
- Calibrar os pesos da tarifa com dados do próprio projeto (por exemplo, tempo até fechar o ticket).
- Outras linguagens (tree-sitter no lugar do `ast`).

## Serviços e modelos de IA

- **Claude Opus 5.5** (`claude-opus-5-5`, Anthropic), via SDK oficial `anthropic` para Python, com saída estruturada (JSON validado por esquemas Pydantic) e esforço `medium`. Outro modelo pode ser escolhido com `--modelo` ou `PEDAGIO_MODELO`.
- Nenhuma credencial está no repositório. As respostas gravadas em `exemplos/*/ia/` e `avaliacao/ia/` contêm só o prompt, a resposta e o uso de tokens.

## Estrutura

```
pedagio/          a ferramenta
  evidencias.py   etapa 0: base de evidências (git + ast)
  localizar.py    etapa 1: IA localiza; baseline BM25
  rota.py         etapas 2 e 3: rota de impacto e tarifa
  diagnostico.py  etapa 4: dossiê e diagnóstico da IA
  verificador.py  etapa 5: auditoria das respostas da IA
  relatorio.py    HTML e backlog
  ia.py           chamada ao modelo, com gravação e reprodução
  cli.py          linha de comando
exemplos/         dois tickets reais analisados (relatório, dossiê, respostas da IA)
avaliacao/        tickets reais, script da avaliação e resultados
tests/            testes (rodam sem chave de API)
scripts/          download do Trac
```

O Trac é distribuído sob licença BSD pela Edgewall Software. Este repositório não o inclui: `scripts/baixar_trac.sh` o clona do espelho oficial.

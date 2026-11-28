# Resultados da avaliação retrospectiva

Gerado por `avaliacao/avaliar.py` em 2026-11-28. Modelo: `claude-opus-5-5`. Custo total das chamadas de IA: US$ 4,13.

**Todos os tickets** (49 tickets)

| Método | Arquivos apontados (média) | Acerto (≥1 arquivo certo) | Acerto no 1º | Recall | Precisão |
|---|---|---|---|---|---|
| BM25 (sem IA) | 6,0 | 76% | 45% | 71% | 14% |
| IA (só etapa 1) | 3,2 | 94% | 88% | 92% | 37% |
| Pedágio (IA + rota) | 6,3 | 96% | 88% | 95% | 20% |

**Só tickets cujo texto não cita o nome de nenhum arquivo alterado** (22 tickets)

| Método | Arquivos apontados (média) | Acerto (≥1 arquivo certo) | Acerto no 1º | Recall | Precisão |
|---|---|---|---|---|---|
| BM25 (sem IA) | 6,0 | 73% | 32% | 68% | 14% |
| IA (só etapa 1) | 3,5 | 86% | 77% | 82% | 27% |
| Pedágio (IA + rota) | 7,2 | 91% | 77% | 89% | 16% |

Caminhos ou símbolos inventados pela IA e barrados pela validação: 1.

Arquivos certos encontrados pela rota, por papel: ponto de mudança: 47, provável impacto: 8, dependência usada: 1, vizinho histórico: 1.

**Diagnóstico completo em 6 tickets:** 19 itens de dívida; 19 verificados, 0 parciais, 0 sem lastro; ancoragem média de 100%; 10,8 sinais descartados por ticket.

# Resultados da avaliação retrospectiva

Gerado por `avaliacao/avaliar.py` em 2026-11-28. Modelo: `claude-opus-5-5`. Custo total das chamadas de IA: US$ 0,86. Só tickets corrigidos a partir de 2026-06-01.

**Todos os tickets** (15 tickets)

| Método | Arquivos apontados (média) | Acerto (≥1 arquivo certo) | Acerto no 1º | Recall | Precisão |
|---|---|---|---|---|---|
| BM25 (sem IA) | 6,0 | 87% | 20% | 78% | 14% |
| IA (só etapa 1) | 3,2 | 100% | 93% | 92% | 39% |
| Pedágio (IA + rota) | 7,4 | 100% | 93% | 92% | 18% |

**Só tickets cujo texto não cita o nome de nenhum arquivo alterado** (7 tickets)

| Método | Arquivos apontados (média) | Acerto (≥1 arquivo certo) | Acerto no 1º | Recall | Precisão |
|---|---|---|---|---|---|
| BM25 (sem IA) | 6,0 | 86% | 0% | 79% | 14% |
| IA (só etapa 1) | 3,3 | 100% | 86% | 83% | 34% |
| Pedágio (IA + rota) | 6,6 | 100% | 86% | 83% | 20% |

Caminhos ou símbolos inventados pela IA e barrados pela validação: 0.

Arquivos certos encontrados pela rota, por papel: ponto de mudança: 18.

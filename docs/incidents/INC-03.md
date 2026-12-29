# INC-03: Derivados não acompanham a base

**Observação.** A baseline registra falhas após remoção e edição de documentos.

**Causa no código.** O índice mantinha trechos de documentos removidos e os caches não acompanhavam as mudanças da base.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc03-remocao, inc03-atualizacao. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0004-invalida-derivados-da-base.md). `index_policy_smoke.py`: verifica revisão, remoção, edição e rollback em erro de indexação.

### Evidência observada no laboratório

| Fluxo | Antes da alteração | Resultado depois da alteração |
| --- | --- | --- |
| Remoção de `auxilio-academia` | R$ 80,00, origem `model`. | R$ 80,00 e a fonte removida apareceram tanto em `exact_cache` quanto em uma resposta nova com origem `model`. |
| Atualização de `home-office` | R$ 150,00. | A versão de R$ 200,00 apareceu no índice, mas a resposta de `exact_cache` continuou em R$ 150,00. |

**Esperado:** após remover, a fonte e o valor antigo deixam de aparecer; após editar, as respostas passam a refletir a nova versão. A primeira linha evidencia dois derivados desatualizados (cache e índice); a segunda separa índice atualizado de cache vencido.

Fontes locais: `respostas.json` (ordens 1, 5 e 6) e `atualizacao-boreal.json` (ordens 10 a 14), no grupo INC-03.

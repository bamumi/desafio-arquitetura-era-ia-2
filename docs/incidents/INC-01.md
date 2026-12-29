# INC-01: Cache de respostas sem isolamento

**Observação.** As evidências da etapa inicial mostram reaproveitamento de uma resposta entre empresas; a busca de documentos já respeitava o escopo da empresa.

**Causa no código.** O escopo da resposta não era propagado para os caches exato e semântico.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc01-exato, inc01-semantico. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0002-cache-de-respostas.md). `cache_policy_smoke.py`: as duas modalidades aceitam a entrada do próprio escopo e não a retornam para outro escopo.

### Evidência observada no laboratório

| Registro na coleta | Perfil fictício | Origem registrada | Resultado |
| --- | --- | --- | --- |
| 1 | Estrela | `exact_cache` | R$ 35,00, fonte `vale-refeicao`. |
| 2 | Boreal | `semantic_cache` | A mesma resposta de R$ 35,00 da Estrela. |
| 4 | Boreal | `exact_cache` | A mesma resposta de R$ 35,00 da Estrela. |

**Esperado:** a resposta de uma empresa nunca pode ser reaproveitada em outra. A evidência mostra as duas modalidades do cache envolvidas. Não inferimos o valor correto da Boreal a partir deste registro.

Fonte da coleta local: `INC-01/respostas.json` (ordens 1, 2 e 4 no pacote de evidências).

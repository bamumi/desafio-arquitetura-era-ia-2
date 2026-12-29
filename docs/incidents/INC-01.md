# INC-01: Cache de respostas sem isolamento

**Observação.** As evidências da etapa inicial mostram reaproveitamento de uma resposta entre empresas; a busca de documentos já respeitava o escopo da empresa.

**Causa no código.** O escopo da resposta não era propagado para os caches exato e semântico.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc01-exato, inc01-semantico. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0002-cache-de-respostas.md). `cache_policy_smoke.py`: as duas modalidades aceitam a entrada do próprio escopo e não a retornam para outro escopo.

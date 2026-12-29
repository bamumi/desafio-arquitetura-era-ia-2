# INC-04: Baixo reaproveitamento no provider

**Observação.** A baseline registra que o reaproveitamento do prefixo não atingiu o comportamento esperado. O histórico local anterior registrou 23 chamadas sem tokens reutilizados.

**Causa no código.** O timestamp vinha antes do manual comum, fazendo o começo das mensagens variar por chamada.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc04-prefixo. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0003-prefixo-do-provider.md). `cache_policy_smoke.py`: duas chamadas comuns ao provider simulado reutilizam tokens e preservam o timestamp.

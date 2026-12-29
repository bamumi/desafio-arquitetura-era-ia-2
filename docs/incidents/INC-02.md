# INC-02: Dados pessoais no cache compartilhado

**Observação.** A baseline registra falhas de isolamento da resposta pessoal e de atualização do saldo.

**Causa no código.** A decisão de buscar dados pessoais vinha depois da consulta ao cache; respostas individuais eram gravadas no cache comum.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc02-pessoas, inc02-atualizacao. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0002-cache-de-respostas.md). `cache_policy_smoke.py`: verifica que as duas leituras consultam o RH e que os dois caches não são acessados.

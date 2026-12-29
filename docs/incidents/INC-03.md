# INC-03: Derivados não acompanham a base

**Observação.** A baseline registra falhas após remoção e edição de documentos.

**Causa no código.** O índice mantinha trechos de documentos removidos e os caches não acompanhavam as mudanças da base.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc03-remocao, inc03-atualizacao. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0004-invalida-derivados-da-base.md). `index_policy_smoke.py`: verifica revisão, remoção, edição e rollback em erro de indexação.

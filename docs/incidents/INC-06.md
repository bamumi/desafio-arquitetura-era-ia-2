# INC-06: Telemetria expõe dados da consulta

**Observação.** A baseline registra falha no contrato de privacidade em produção. Valores e traces originais não foram incluídos neste resumo.

**Causa no código.** A captura de mensagens não aplicava a política por ambiente e o caminho de exportação não redigia dados no Collector.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc06-producao. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0001-politica-de-telemetria.md). `observability_smoke.py`: seis verificações por ambiente; [relatório sem conteúdo sensível](../../otel/validacao-etapa-4.json).

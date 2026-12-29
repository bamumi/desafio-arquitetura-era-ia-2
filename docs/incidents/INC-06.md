# INC-06: Telemetria expõe dados da consulta

**Observação.** A baseline registra falha no contrato de privacidade em produção. Valores e traces originais não foram incluídos neste resumo.

**Causa no código.** A captura de mensagens não aplicava a política por ambiente e o caminho de exportação não redigia dados no Collector.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc06-producao. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0001-politica-de-telemetria.md). `observability_smoke.py`: seis verificações por ambiente; [relatório sem conteúdo sensível](../../otel/validacao-etapa-4.json).

### Evidência observada no laboratório

| Métrica da coleta em produção | Contagem |
| --- | ---: |
| Traces examinados | 19 |
| Ocorrências de CPF fictício | 2 |
| Ocorrências de salário fictício | 2 |
| Ocorrências da pergunta sobre férias | 4 |

As contagens são ocorrências, não quantidade de pessoas ou necessariamente de traces distintos. Fonte local: `INC-06/contagens.json`. **Esperado:** produção preserva atribuição e métricas, mas não exporta o conteúdo das mensagens.

**Depois da correção:** o [relatório agregado](../../otel/validacao-etapa-4.json) registra seis verificações aprovadas por ambiente. Confirma ausência de mensagens em produção e redação dos valores de exemplo antes da exportação em desenvolvimento.

# INC-04: Baixo reaproveitamento no provider

**Observação.** A baseline registra que o reaproveitamento do prefixo não atingiu o comportamento esperado. O histórico local anterior registrou 23 chamadas sem tokens reutilizados.

**Causa no código.** O timestamp vinha antes do manual comum, fazendo o começo das mensagens variar por chamada.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc04-prefixo. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0003-prefixo-do-provider.md). `cache_policy_smoke.py`: duas chamadas comuns ao provider simulado reutilizam tokens e preservam o timestamp.

### Evidência observada no laboratório

| Chamadas de geração do relatório original, em ordem | HTTP | Tokens de entrada | Tokens reaproveitados | Tokens de saída |
| --- | ---: | ---: | ---: | ---: |
| Primeira | 200 | 1.645 | 0 | 35 |
| Segunda | 200 | 1.643 | 0 | 41 |

A amostra original não registrou falhas HTTP: a perda é de reaproveitamento de tokens. Fonte local: `INC-04/chamadas.json`; as chamadas de embedding foram excluídas da tabela.

**Depois da correção:** a [CI na main](https://github.com/bamumi/desafio-arquitetura-era-ia-2/actions/runs/52603225935) confirmou o teste que exige mais de zero tokens reaproveitados na segunda chamada. Ao retirar somente a otimização, a [CI de regressão](https://github.com/bamumi/desafio-arquitetura-era-ia-2/actions/runs/52602713261) reprovou: zero tokens reaproveitados, com o ambiente funcionando.

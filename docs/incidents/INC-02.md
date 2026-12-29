# INC-02: Dados pessoais no cache compartilhado

**Observação.** A baseline registra falhas de isolamento da resposta pessoal e de atualização do saldo.

**Causa no código.** A decisão de buscar dados pessoais vinha depois da consulta ao cache; respostas individuais eram gravadas no cache comum.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc02-pessoas, inc02-atualizacao. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0002-cache-de-respostas.md). `cache_policy_smoke.py`: verifica que as duas leituras consultam o RH e que os dois caches não são acessados.

### Evidência observada no laboratório

| Registro | Valor cadastrado no RH fictício | Resposta observada | Origem |
| --- | --- | --- | --- |
| Saldo do primeiro perfil | 18 dias | 18 dias | `model` |
| Saldo do segundo perfil | 7 dias | 18 dias | `exact_cache` |
| Após atualizar o saldo do segundo perfil | 5 dias | 7 dias | `exact_cache` |

**Esperado:** 7 dias para o segundo perfil na primeira consulta e 5 dias após a atualização. As capturas registram tanto reaproveitamento entre pessoas quanto reaproveitamento de um valor já desatualizado.

Fontes locais: `rh-antes.json`, `rh-alteracao.json`, `respostas-antes.json` e `respostas-depois.json`, no grupo INC-02.

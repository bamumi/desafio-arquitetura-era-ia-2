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


### Reprodução na versão recebida

Execute o bloco uma vez para os seis incidentes na raiz de um clone com a tag disponível, Docker Compose 2.24.4+ e Python 3.12. O diretório temporário mantém a revisão de trabalho atual intacta. A suíte inicia um projeto Compose isolado e restaura os dados do laboratório. A saída esperada na tag é 1 com 12 falhas e zero erros.

```powershell
$base = Join-Path $env:TEMP ("vereda-" + [guid]::NewGuid())
git worktree add --detach $base v1-baseline
if ($LASTEXITCODE -ne 0) { throw "Não foi possível preparar a tag." }
Copy-Item "$base/.env.example" "$base/.env"
$env:APP_ENV = "production"
python "$base/evals/run.py"
$arquivo = Get-ChildItem "$base/evals/reports/*.json" | Sort-Object LastWriteTime | Select-Object -Last 1
$r = Get-Content $arquivo.FullName -Raw -Encoding UTF8 | ConvertFrom-Json
$r.items | Where-Object incident -eq "INC-04" | ConvertTo-Json -Depth 8
```

O [trecho original em app/assistant/prompt.py](https://github.com/bamumi/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/prompt.py#L66-L68) explica o resultado. O primeiro campo da mensagem de sistema era o horário variável. Assim, duas chamadas com o mesmo manual divergiam logo no início.

### Verificação atual

O manual abre o prompt e o horário atual segue na mensagem do usuário. As duas gerações registraram 0 e 1.408 tokens reutilizados. O custo simulado da segunda foi US$ 0,001347. Consulte os mesmos IDs no [relatório local do gate](../evidencias/gate.json).

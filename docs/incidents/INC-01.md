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
$r.items | Where-Object incident -eq "INC-01" | ConvertTo-Json -Depth 8
```

O [trecho original em app/assistant/cache.py](https://github.com/bamumi/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/cache.py#L15-L43) explica o resultado. A chave exata recebe apenas a pergunta e a consulta vetorial ordena toda a tabela. O retorno antecipado em `main.py` ocorre antes da busca por empresa.

### Verificação atual

A chave e a busca semântica passam a considerar empresa e revisão. Bruno recebeu a fonte `vale-alimentacao` da Boreal nas duas perguntas. Carlos reutilizou a política da Estrela pelo cache exato com zero novas chamadas de geração. Consulte os mesmos IDs no [relatório local do gate](../evidencias/gate.json).

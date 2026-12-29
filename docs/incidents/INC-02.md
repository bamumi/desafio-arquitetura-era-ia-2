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
$r.items | Where-Object incident -eq "INC-02" | ConvertTo-Json -Depth 8
```

O [trecho original em app/assistant/main.py](https://github.com/bamumi/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/main.py#L61-L88) explica o resultado. As duas leituras de cache antecedem `hr.is_personal`. As respostas pessoais também eram gravadas nos dois caches.

### Verificação atual

A classificação pessoal antecede as leituras. Cada consulta pessoal busca o RH sem gravar a resposta no cache. Ana recebeu 18 dias e Carlos recebeu 7. Ao atualizar o RH, as duas perguntas de Carlos retornaram 5. Consulte os mesmos IDs no [relatório local do gate](../evidencias/gate.json).

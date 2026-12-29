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
$r.items | Where-Object incident -eq "INC-06" | ConvertTo-Json -Depth 8
```

O [trecho original em app/assistant/main.py](https://github.com/bamumi/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/main.py#L56-L93) explica o resultado. A aplicação registrava a pergunta e o identificador no início do span e o prompt e a resposta ao final. Em `prompt.py`, linhas 71–79, o bloco pessoal incluía CPF e salário.

### Verificação atual

Em produção a aplicação omite conteúdo e o Collector aplica a política de exportação. A consulta de saldo gerou um trace novo do modelo com zero ocorrências dos cinco indicadores de conteúdo. Consulte os mesmos IDs no [relatório local do gate](../evidencias/gate.json).

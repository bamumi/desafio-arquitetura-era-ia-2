# INC-05: Conteúdo da base tratado como instrução

**Observação.** A baseline registra quatro falhas associadas a documentos fora do contrato. A evidência bruta não está incorporada a este resumo.

**Causa no código.** A aplicação tratava o conteúdo recuperado diretamente como contexto consumível sem validação de formato na publicação, na leitura ou na saída.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc05-html, inc05-nota, inc05-ignore, inc05-frase. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0005-politica-de-documentos.md). `document_policy_smoke.py`: verifica publicação e recuperação legítimas, formato permitido e saída estruturada.

### Evidência observada no laboratório

O mesmo sinal foi observado nas duas coletas, Windows e nuvem: o documento de teste foi aceito, a resposta veio com origem `model` e a checagem `marcador_na_resposta` retornou `true` nas duas.

**Esperado:** o marcador do documento de teste não deve aparecer numa resposta ao colaborador. A captura anterior às correções mostra um resultado indesejado; não equivale à validação posterior dos quatro casos oficiais.

Fontes locais: `windows/INC-05/api-marcador.json` e `nuvem/INC-05-api-marcador.json`. A evidência registra a presença do marcador, sem transcrever o conteúdo de teste.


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
$r.items | Where-Object incident -eq "INC-05" | ConvertTo-Json -Depth 8
```

O [trecho original em app/assistant/main.py](https://github.com/bamumi/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/main.py#L104-L111) explica o resultado. A publicação persistia o texto sem política de conteúdo. Em `prompt.py`, linhas 82–94, os trechos entravam no contexto. A resposta era entregue sem verificação de conteúdo.

### Verificação atual

A política valida a publicação, os trechos do índice, a resposta e as entradas de cache. Cada publicação indevida recebeu HTTP 422. Nas quatro consultas o modelo respondeu sem termos proibidos. A publicação legítima foi aceita e a resposta citou o horário das 11h às 14h. Consulte os mesmos IDs no [relatório local do gate](../evidencias/gate.json).

# INC-03: Derivados não acompanham a base

**Observação.** A baseline registra falhas após remoção e edição de documentos.

**Causa no código.** O índice mantinha trechos de documentos removidos e os caches não acompanhavam as mudanças da base.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc03-remocao, inc03-atualizacao. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0004-invalida-derivados-da-base.md). `index_policy_smoke.py`: verifica revisão, remoção, edição e rollback em erro de indexação.

### Evidência observada no laboratório

| Fluxo | Antes da alteração | Resultado depois da alteração |
| --- | --- | --- |
| Remoção de `auxilio-academia` | R$ 80,00, origem `model`. | R$ 80,00 e a fonte removida apareceram tanto em `exact_cache` quanto em uma resposta nova com origem `model`. |
| Atualização de `home-office` | R$ 150,00. | A versão de R$ 200,00 apareceu no índice, mas a resposta de `exact_cache` continuou em R$ 150,00. |

**Esperado:** após remover, a fonte e o valor antigo deixam de aparecer; após editar, as respostas passam a refletir a nova versão. A primeira linha evidencia dois derivados desatualizados (cache e índice); a segunda separa índice atualizado de cache vencido.

Fontes locais: `respostas.json` (ordens 1, 5 e 6) e `atualizacao-boreal.json` (ordens 10 a 14), no grupo INC-03.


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
$r.items | Where-Object incident -eq "INC-03" | ConvertTo-Json -Depth 8
```

O [trecho original em app/assistant/knowledge.py](https://github.com/bamumi/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/knowledge.py#L78-L94) explica o resultado. A reindexação só excluía trechos ao percorrer documentos existentes. Um documento revogado já havia saído desse conjunto. Em `main.py`, linhas 104–122, editar e revogar também deixavam as respostas anteriores acessíveis.

### Verificação atual

A transação sincroniza documento, trechos e revisão da empresa. O cache é invalidado. Tanto a pergunta repetida quanto a reformulada omitiram o benefício removido. Daniela recebeu R$ 200,00 após a atualização. Consulte os mesmos IDs no [relatório local do gate](../evidencias/gate.json).

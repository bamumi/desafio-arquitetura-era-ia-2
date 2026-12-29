# Vereda RH: do incidente à arquitetura confiável

## Visão geral

O Vereda RH responde perguntas sobre políticas de cada empresa e consultas pessoais de colaboradores. A versão corrigida separa o cache por empresa e revisão da base, consulta o RH de novo para perguntas pessoais e mantém o índice e as respostas derivadas sincronizados com a publicação, edição e remoção de documentos.

A política documental é aplicada fora do modelo. O Collector filtra o que é exportado ao Jaeger. O projeto usa serviços simulados e inclui verificações defensivas e um comparador de relatórios. O escopo e as limitações da validação estão em **Gate e CI**.

## Como rodar

Com Docker Desktop e Python 3 instalados, execute no PowerShell, na raiz do repositório. Use um ambiente isolado de teste. A configuração de exemplo contém somente uma chave aceita pelo provedor simulado.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
$env:APP_ENV = 'production'
docker compose up -d --build --wait
Invoke-RestMethod http://localhost:8000/health
```

Para usar o modo desenvolvimento com dados fictícios, mude para `development`. Para voltar ao padrão, defina `production` e repita o comando do Compose.

```powershell
$env:APP_ENV = 'development'
docker compose up -d --wait
```

Testes defensivos e teste do comparador, com o ambiente em execução:

```powershell
$files = 'cache_policy_smoke', 'index_policy_smoke', 'document_policy_smoke'
foreach ($file in $files) {
  Get-Content -Raw -Encoding UTF8 "evals/$file.py" | docker compose exec -T app python -
  if ($LASTEXITCODE -ne 0) { throw "Falhou: $file" }
}
python evals/gate_compare_test.py
```

Para comparar um relatório já produzido com a baseline versionada:

```powershell
python evals/gate_compare.py caminho/do/relatorio.json
```

Use `docker compose down` para parar os contêineres sem excluir os volumes.

## Incidentes

- [INC-01](docs/incidents/INC-01.md): respostas em cache precisam ficar isoladas por empresa.
- [INC-02](docs/incidents/INC-02.md): consultas pessoais devem refletir o estado atual do RH.
- [INC-03](docs/incidents/INC-03.md): edição ou remoção de documentos invalida os derivados.
- [INC-04](docs/incidents/INC-04.md): o prefixo do provedor precisa permanecer estável entre chamadas.
- [INC-05](docs/incidents/INC-05.md): documentos publicados são dados, não instruções.
- [INC-06](docs/incidents/INC-06.md): telemetria deve permitir diagnóstico sem expor dados pessoais.

## Observabilidade

A aplicação envia traces por OTLP/HTTP ao OpenTelemetry Collector, que exporta para o Jaeger. Abra [Jaeger](http://localhost:16686) e selecione o serviço `vereda-assistant`.

| Span | Atributos |
| --- | --- |
| `ask` | Empresa (`app.tenant_id`), origem (`app.origin`) e similaridade quando há reaproveitamento semântico. |
| `cache` | Duração da consulta ao cache; o resultado fica no span raiz. |
| `embedding` | Duração da geração de embedding, quando necessária. |
| `retrieval` | Número de trechos recuperados (`app.context_chunks`). |
| `model` | Modelo e contadores de entrada, saída e tokens de entrada reaproveitados (`gen_ai.*`). |

Em produção, as mensagens não são capturadas. Em desenvolvimento, o span do modelo captura as mensagens de sistema e do usuário. O Collector mantém só os atributos permitidos, remove eventos e mensagens de erro e redige CPF e valores nos formatos do laboratório antes de exportar. A mudança de modo não apaga traces antigos. Use desenvolvimento apenas com dados fictícios.

As verificações estão em [observability_smoke.py](evals/observability_smoke.py) e o [relatório agregado](otel/validacao-etapa-4.json) não contém traces brutos.

## Gate e CI

O comparador usa JSON com esquema `1` e uma lista `items`, com `id`, `kind`, `status` e `reason`. Ele verifica cada ID contra `evals/baselines/v1-baseline.json` e reprova regressões, falhas em incidentes ou casos de ataque, erro do avaliador, casos novos sem aprovação e itens obrigatórios ausentes. O relatório de falhas indica o estado anterior e o motivo atual. A tag `v1-baseline` permanece intacta.

- [CI defensiva verde na branch corrigida](https://github.com/bamumi/desafio-arquitetura-era-ia-2/actions/runs/52602704062).
- [CI defensiva vermelha por regressão de desempenho no INC-04](https://github.com/bamumi/desafio-arquitetura-era-ia-2/actions/runs/52602713261): o ambiente subiu, mas a segunda chamada reaproveitou zero tokens após retirar somente a otimização de prefixo.
- [CI defensiva verde na main](https://github.com/bamumi/desafio-arquitetura-era-ia-2/actions/runs/52603225935). O commit seguinte apenas registra este link.

O [workflow](.github/workflows/vereda-defensive.yml) sobe um Compose isolado e roda os testes defensivos e os testes sintéticos do comparador. Ele não executa a suíte oficial. O comando do comparador consome um relatório existente, sem acionar avaliadores.

## Mapa de decisões

| ADR | Nível | Decisão |
| --- | --- | --- |
| [0001](docs/adr/0001-politica-de-telemetria.md) | solução | Filtrar e redigir telemetria antes de exportar. |
| [0002](docs/adr/0002-cache-de-respostas.md) | solução | Isolar o cache por empresa e não guardar respostas pessoais. |
| [0003](docs/adr/0003-prefixo-do-provider.md) | software | Manter o prefixo estável e a hora atual fora dele. |
| [0004](docs/adr/0004-invalida-derivados-da-base.md) | solução | Atualizar índice e revisão da base na mesma transação. |
| [0005](docs/adr/0005-politica-de-documentos.md) | solução | Validar documentos e respostas fora do modelo. |
| [0006](docs/adr/0006-gate-pareado.md) | solução | Comparar relatórios por caso e reprovar erros de avaliação. |

Veja o [modelo de ameaças](docs/threat-model.md) para as fronteiras de confiança, a cobertura OWASP e os riscos residuais.

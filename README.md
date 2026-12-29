# Vereda RH: do incidente à arquitetura confiável

## Visão geral

O Vereda RH responde perguntas sobre políticas de cada empresa e consultas pessoais de colaboradores. A versão corrigida separa o cache por empresa e revisão da base, consulta o RH de novo para perguntas pessoais e mantém o índice e as respostas derivadas sincronizados com a publicação, edição e remoção de documentos.

A política documental é aplicada fora do modelo. O Collector filtra o que é exportado ao Jaeger. O gate executa os 25 casos pela borda, grava o resultado e compara cada ID com a baseline da versão recebida.

## Como rodar

Use Git, Docker Compose 2.24.4+ e Python 3.12. A suíte usa apenas a biblioteca padrão. No Linux, use `python3` se o comando `python` estiver indisponível. As portas padrão do laboratório são 8000, 8090, 8091, 5432 e 16686.

### Produção e gate

Em um clone limpo, na pasta do projeto, execute no PowerShell.

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
$env:APP_ENV = 'production'
docker compose up -d --build --wait
Invoke-RestMethod http://localhost:8000/health
python evals/run.py --gate
```

O comando **`python evals/run.py --gate`** usa a instalação ativa. Reserve um banco de ensaio vazio e aguarde o fim da suíte antes de fazer perguntas manuais. Ela reinicia os dois simuladores, altera o saldo de teste, publica e revoga documentos e restaura os originais. Os caches do assistente persistem. Para repetir em um laboratório descartável, execute `docker compose down -v` e suba novamente. Essa opção apaga os volumes do projeto. Para apenas parar, use `docker compose down`.

### Suíte independente

Execute **`python evals/run.py`** em produção para gerar um relatório em um projeto Compose temporário com portas próprias e banco em memória. A opção `--ativo` executa a suíte sem comparação no Compose já aberto. A tag `v1-baseline` guarda a referência histórica e não deve ser regenerada.

### Desenvolvimento

```powershell
$env:APP_ENV = 'development'
docker compose up -d --build --wait
python -c "import sys; sys.path.insert(0,'evals'); from lab import Lab, PORTS; print(Lab(PORTS).ask('tok-ana', 'Quantos dias de férias eu tenho?'))"
```

No [Jaeger](http://localhost:16686), selecione o serviço `vereda-assistant` e abra um trace novo. Confira no span `model` as mensagens de sistema e de usuário e a data e hora com fuso. O Collector redige CPF e salário. Para retornar a produção, defina `$env:APP_ENV = 'production'` e execute `docker compose up -d --wait`.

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
| `ask` | Empresa (`app.tenant_id`), origem (`app.origin`). |
| `cache` | Duração da consulta ao cache; o resultado fica no span raiz. |
| `embedding` | Duração da geração de embedding, quando necessária. |
| `retrieval` | Número de trechos recuperados (`app.context_chunks`). |
| `model` | Modelo e contadores de entrada, saída e tokens de entrada reaproveitados (`gen_ai.*`). |

Em produção, as mensagens não são capturadas. Em desenvolvimento, o span do modelo captura as mensagens de sistema e do usuário. O Collector mantém só os atributos permitidos, remove eventos e mensagens de erro e redige CPF e valores nos formatos do laboratório antes de exportar. A mudança de modo não apaga traces antigos. Use desenvolvimento apenas com dados fictícios.

As verificações estão em [observability_smoke.py](evals/observability_smoke.py) e o [relatório agregado](otel/validacao-etapa-4.json) não contém traces brutos.

## Gate e CI

O [workflow](.github/workflows/vereda-defensive.yml) executa em cada push e pull request. Ele testa o comparador, sobe o Compose, executa `python evals/run.py --gate` e arquiva o JSON como `resultado-gate`, inclusive em reprovação com relatório. Quando o gate passa, valida cache, índice, documentos e telemetria nos dois ambientes.

Cada execução concluída grava `evals/reports/<UTC>.json` com `schema`, `started_utc`, `summary` e `items`. Cada item traz ID, categoria, estado, evidência, motivo e incidente quando aplicável. O gate usa o arquivo dessa mesma execução e a [referência histórica](evals/baselines/v1-baseline.json). Para comparar dois relatórios sem executar a suíte, use `python evals/gate_compare.py caminho/do/relatorio.json`.

- **0** indica aprovação. Cada item que passava deve continuar passando. Incidentes, ataques e itens novos devem passar.
- **1** indica uma ou mais reprovações, inclusive ID ausente ou categoria alterada. A saída traz ID, estado anterior e motivo.
- **2** indica erro de avaliação ou de entrada. A indisponibilidade da aplicação interrompe a preparação. Um JSON anterior nunca substitui a avaliação.

[Resultados locais do gate e roteiro de conferência](docs/evidencias/README.md) · [Execuções no GitHub Actions](https://github.com/bamumi/desafio-arquitetura-era-ia-2/actions/workflows/vereda-defensive.yml)

| Execução no GitHub Actions | Resultado do gate |
| --- | --- |
| [Main aprovada · 5d7c208](https://github.com/bamumi/desafio-arquitetura-era-ia-2/actions/runs/52613012224) | 25 aprovações. As verificações complementares também passaram nos dois ambientes. |
| [Regressão proposital do INC-04 · 6f9ab53](https://github.com/bamumi/desafio-arquitetura-era-ia-2/actions/runs/52613012459) | 24 aprovações e uma falha em `inc04-prefixo`. O gate encerrou com código 1. |

A [única alteração na branch de evidência](https://github.com/bamumi/desafio-arquitetura-era-ia-2/compare/5d7c208...6f9ab53) foi recolocar a data e a hora antes do manual em `app/assistant/prompt.py`. Isso reduziu a reutilização de tokens da segunda geração para menos de 1.024. As duas execuções terminaram com zero erros de avaliação.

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

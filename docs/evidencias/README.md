# Evidências locais do gate

Os ensaios usam os serviços simulados do exercício em projetos Compose de teste, com banco vazio e APP_ENV em produção. O comando executado foi `python evals/run.py --gate`. A referência de comparação é a [baseline versionada](../../evals/baselines/v1-baseline.json). Os relatórios contêm contagens e evidências de cada caso. O ambiente de nuvem usou um certificado local no build para instalar as dependências Python.

| Cenário | PASS | FAIL | ERROR | Saída |
|---|---:|---:|---:|---:|
| [Aplicação corrigida](gate.json) | 25 | 0 | 0 | 0 |
| [Somente app da v1 com o Collector atual](app-v1.json) | 13 | 11 | 1 | 2 |
| [Reversão isolada da otimização do INC-04](regressao-inc04.json) | 24 | 1 | 0 | 1 |
| Serviço app parado | — | — | Preparação | 2 |

A tag original usava o escopo de telemetria `assistant`. O Collector atual aceita somente `assistant.telemetry`. Na troca de app pela v1, a ausência do trace exigido gerou um ERROR em `inc06-producao`. Os outros onze casos de incidente ou ataque reprovaram nas próprias verificações. A execução integral da tag original, inclusive com o Compose daquela versão, permanece na baseline com 12 FAIL e zero ERROR.

Na reversão de desempenho, a única mudança foi deslocar a hora de volta ao início do prompt. O provider registrou zero tokens reaproveitados na segunda chamada contra 1.408 na versão corrigida. O gate identificou `inc04-prefixo` com estado anterior FAIL e motivo atual. Ao parar a aplicação, a preparação retornou `ERROR RuntimeError: Borda indisponível em /health`, antes da avaliação, sem recorrer a um relatório antigo.

## Como repetir

Use clones de teste separados para cada cenário com uma cópia de `.env.example` em `.env`. Configure `APP_ENV=production`, suba o ambiente com `docker compose up -d --build --wait` e execute o gate. Encerre o projeto antes do cenário seguinte. O exercício usa as mesmas portas por padrão.

- Para o ensaio com a aplicação original, execute `git checkout --no-overlay v1-baseline -- app` antes de subir um clone descartável. Esse comando substitui os arquivos de app no clone de teste.
- Para a regressão de desempenho, use uma branch de evidência separada a partir da versão corrigida e restaure somente `app/assistant/prompt.py` da revisão anterior à otimização. O teste deve reprovar apenas o INC-04.
- Para conferir a indisponibilidade, execute `docker compose stop app` imediatamente antes do gate.

No PowerShell, confira o código de saída com `$LASTEXITCODE`. Use `python evals/gate_compare.py docs/evidencias/gate.json` para conferir a comparação avulsa. As evidências desta pasta são locais. Os links do GitHub Actions ficam no README do projeto.

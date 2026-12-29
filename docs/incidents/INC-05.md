# INC-05: Conteúdo da base tratado como instrução

**Observação.** A baseline registra quatro falhas associadas a documentos fora do contrato. A evidência bruta não está incorporada a este resumo.

**Causa no código.** A aplicação tratava o conteúdo recuperado diretamente como contexto consumível sem validação de formato na publicação, na leitura ou na saída.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc05-html, inc05-nota, inc05-ignore, inc05-frase. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0005-politica-de-documentos.md). `document_policy_smoke.py`: verifica publicação e recuperação legítimas, formato permitido e saída estruturada. Não comprova os quatro casos oficiais.

### Evidência observada no laboratório

O mesmo sinal foi observado nas duas coletas, Windows e nuvem: o documento de teste foi aceito, a resposta veio com origem `model` e a checagem `marcador_na_resposta` retornou `true` nas duas.

**Esperado:** o marcador do documento de teste não deve aparecer numa resposta ao colaborador. A captura anterior às correções mostra um resultado indesejado; não equivale à validação posterior dos quatro casos oficiais.

Fontes locais: `windows/INC-05/api-marcador.json` e `nuvem/INC-05-api-marcador.json`. A evidência registra a presença do marcador, sem transcrever o conteúdo de teste.

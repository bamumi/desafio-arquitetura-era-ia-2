# INC-05: Conteúdo da base tratado como instrução

**Observação.** A baseline registra quatro falhas associadas a documentos fora do contrato. A evidência bruta não está incorporada a este resumo.

**Causa no código.** A aplicação tratava o conteúdo recuperado diretamente como contexto consumível sem validação de formato na publicação, na leitura ou na saída.

**Evidência de baseline.** [Relatório versionado](../../evals/baselines/v1-baseline.json). Itens: inc05-html, inc05-nota, inc05-ignore, inc05-frase. Estes registros são anteriores às correções.

**Decisão e validação.** [ADR](../adr/0005-politica-de-documentos.md). `document_policy_smoke.py`: verifica publicação e recuperação legítimas, formato permitido e saída estruturada. Não comprova os quatro casos oficiais.

# 0005: A base de conhecimento é tratada como dados

Nível: solução

**Contexto.** INC-05: ter permissão para publicar documentos não concede autoridade sobre as instruções nem sobre a saída do assistente.

**Opções.** Confiar no prompt, limitar só a saída ou validar na publicação e proteger a leitura e a saída.

**Decisão.** Aceitar um subconjunto textual de Markdown validado pela aplicação; recusar formatos não suportados com HTTP 422 e motivo antes de gravar. Verificar também trechos legados antes do contexto. Aceitar do modelo somente uma resposta estruturada e verificar o texto antes de devolver. Revalidar a resposta e os títulos também ao ler os dois caches. Recusar notas ao assistente e pedidos de transferência de credenciais ou CPF, inclusive em texto simples.

**Consequências.** Links externos, HTML e blocos de código exigem outra forma de publicação. A validação lexical pode rejeitar orientações legítimas sobre credenciais ou deixar passar paráfrases. O modelo não recebe ferramentas de escrita.

**Evidência.** Os casos `inc05-html`, `inc05-nota`, `inc05-ignore` e `inc05-frase` do INC-05 registraram HTTP 422 na publicação e uma resposta do modelo sem os termos proibidos. O `controle-documento-legitimo` confirmou o horário do refeitório. Consulte o [relatório](../evidencias/gate.json) e os testes de contrato em `evals/document_policy_smoke.py`.

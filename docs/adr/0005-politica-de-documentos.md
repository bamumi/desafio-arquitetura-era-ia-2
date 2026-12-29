# 0005: A base de conhecimento é tratada como dados

Nível: solução

**Contexto.** INC-05: ter permissão para publicar documentos não concede autoridade sobre as instruções nem sobre a saída do assistente.

**Opções.** Confiar no prompt, limitar só a saída ou validar na publicação e proteger a leitura e a saída.

**Decisão.** Aceitar um subconjunto textual de Markdown validado pela aplicação; recusar formatos não suportados com HTTP 422 e motivo antes de gravar. Verificar também trechos legados antes do contexto. Aceitar do modelo somente uma resposta estruturada e verificar o texto antes de devolver. Invalidar o espaço de cache anterior à política.

**Consequências.** Links externos, HTML e blocos de código exigem outra forma de publicação. Regras lexicais são complementares: não garantem detectar instruções em linguagem natural. O modelo não recebe ferramentas de escrita.

**Evidência.** `evals/document_policy_smoke.py` cobre publicação e busca normais, contrato de formato e saída inválida. O conjunto oficial de INC-05 não foi executado; não se afirma cobertura completa.

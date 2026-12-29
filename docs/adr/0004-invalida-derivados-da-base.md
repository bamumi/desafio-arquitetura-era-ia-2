# 0004: Invalidação dos derivados por revisão

Nível: solução

**Contexto.** INC-03: uma publicação, edição ou remoção precisa alterar o que pode ser recuperado e reaproveitado.

**Opções.** Expirar pelo tempo, apagar todo o cache ou separar as revisões por empresa.

**Decisão.** Mudar documento, índice e revisão da empresa na mesma transação. Remover trechos órfãos e filtrar pela versão atual do documento. A revisão participa dos dois caches; uma gravação de consulta iniciada antes da publicação não fica visível a novas consultas.

**Consequências.** Escritas de uma empresa são serializadas e esperam o índice ficar pronto. Consultas já em andamento podem terminar sobre o estado anterior; a garantia é para consultas iniciadas após a confirmação da mudança.

**Evidência.** Itens oficiais: `inc03-atualizacao` e `inc03-remocao`. Testes defensivos: `evals/index_policy_smoke.py` (edição, remoção, reindexação sem alterações e rollback de falha de indexação).

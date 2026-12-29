# 0002: Isolamento do cache de respostas

Nível: solução

**Contexto.** INC-01: políticas variam entre empresas. INC-02: informações consultadas no RH podem mudar entre duas perguntas da mesma pessoa.

**Opções.** Cache global, cache por colaborador ou cache compartilhado somente para políticas dentro de uma empresa.

**Decisão.** Isolar chaves exatas e candidatos semânticos por empresa. Perguntas pessoais não leem nem gravam cache e consultam o RH a cada chamada. Linhas antigas sem escopo não são elegíveis para leitura.

**Consequências.** Colegas podem reaproveitar respostas de política sem compartilhar dados com outra empresa. O reconhecimento de intenção pessoal continua lexical; linguagem ambígua permanece como risco residual.

**Evidência.** Itens oficiais: `inc01-exato`, `inc01-semantico`, `inc02-pessoas`, `inc02-atualizacao`. Validação defensiva independente em `evals/cache_policy_smoke.py`: isolamento dos dois caches no Postgres e duas consultas ao RH com atualização simulada; não equivale à execução da suíte oficial.

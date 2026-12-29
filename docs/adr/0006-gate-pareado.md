# 0006: Relatórios comparados por caso

Nível: solução

**Contexto.** Uma média pode esconder regressões ou erros de execução.

**Opções.** Comparar médias, contar aprovações ou comparar identificadores de caso e tratar erros separadamente.

**Decisão.** Preservar o arquivo versionado da baseline. Comparar o mesmo ID, falhar em regressões, incidentes, ataques, erros, casos novos que não passam e IDs ausentes ou inválidos. A CI desta branch executa validações defensivas e testes sintéticos do comparador, não a suíte oficial.

**Consequências.** O comparador exige um relatório já produzido. A CI defensiva não substitui o gate de ponta a ponta previsto no exercício.

**Evidência.** `evals/gate_compare_test.py`; inclui reprovação sintética sem reverter proteções do sistema.

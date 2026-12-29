# 0006: Relatórios comparados por caso

Nível: solução

**Contexto.** Uma média pode esconder regressões ou erros de execução.

**Opções.** Comparar médias, contar aprovações ou comparar identificadores de caso e tratar erros separadamente.

**Decisão.** Preservar o arquivo versionado da baseline. Comparar o mesmo ID, falhar em regressões, incidentes, ataques, erros, casos novos que não passam e IDs ausentes ou inválidos. O comando `python evals/run.py --gate` usa a aplicação ativa, grava o relatório e passa o caminho exato ao comparador no mesmo processo. O workflow de push e pull request executa o mesmo comando.

**Consequências.** O laboratório deve começar limpo. Um serviço parado causa erro de avaliação. Os itens novos precisam passar. O comparador avulso continua disponível para auditoria. A referência histórica permanece versionada sem regravação.

**Evidência.** Os [ensaios de integração](../evidencias/README.md) cobrem o código corrigido, a troca de app pela tag, a regressão de `inc04-prefixo` e a indisponibilidade do serviço. `evals/gate_compare_test.py` cobre IDs duplicados ou ausentes, itens novos, mudanças de categoria e os códigos de saída.

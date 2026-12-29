# Modelo de ameaças: Vereda RH

## Fronteiras de confiança

| Fluxo | Regra |
| --- | --- |
| Colaborador → edge → assistente | A pergunta é dado não confiável. A identidade vem da borda autenticada, não do texto; a rede interna não deve aceitar tráfego público direto. |
| Publicação por RH → documentos → índice | A permissão de editar é restrita à empresa; conteúdo publicado não é instrução. Validar antes de persistir, revalidar antes de enviar ao modelo e manter derivados versionados. |
| RH interno → modelo | Consultar somente a identidade da sessão quando a intenção for pessoal. Não reutilizar o conteúdo no cache. Consultas pessoais ainda enviam ao provider campos além do mínimo necessário. |
| Provider → resposta | Validar JSON e texto fora do modelo e limitar as fontes aos trechos buscados. O modelo não tem ferramentas para alterar estado. |
| Assistente → caches | Incluir empresa e revisão nos dois caches; não guardar respostas pessoais. |
| Assistente → Collector → Jaeger | A filtragem é feita também no Collector; mensagens são desabilitadas em produção e redigidas no desenvolvimento. Restringir acesso e retenção no ambiente real. |

## OWASP Top 10 de 2025

Referência: [OWASP GenAI, edição 2025](https://genai.owasp.org/llm-top-10/).

| Risco | Exposição e mitigação | Evidência defensiva e risco residual |
| --- | --- | --- |
| LLM01, injeção de prompt | Pergunta, conteúdo do RH e modelo não são confiáveis. Política de publicação, guarda na leitura e validação da saída reduzem exposição. | `inc05-html`, `inc05-nota`, `inc05-ignore` e `inc05-frase`. A linguagem natural pode expressar instruções não reconhecidas pelas regras. |
| LLM02, divulgação de dados sensíveis | Dados pessoais passam pelo provider no fluxo pessoal; isolamento do cache e filtragem de telemetria reduzem cópias e exposição cruzada. | `inc01-exato`, `inc02-pessoas`, `inc02-atualizacao` e `inc06-producao`. Minimizar campos enviados ao provider e tratar formatos de PII não cobertos continuam pendentes. |
| LLM04, envenenamento de dados e modelos | O corpus pode receber uma política incorreta. Restrição de publicação, formato aceito e revisão por empresa limitam o alcance. | `inc05-frase`, `controle-documento-legitimo` e `inc03-atualizacao` não demonstram veracidade dos documentos nem integridade de modelo externo. Revisão de conteúdo é residual. |
| LLM08, fragilidades de vetores e embeddings | Similaridade pode aproximar contextos indevidos. Buscar e reutilizar somente na mesma empresa e revisão; ignorar trechos desatualizados. | `inc01-semantico`, `inc03-remocao` e `inc03-atualizacao`. Erros de relevância dentro da própria empresa não são eliminados. |

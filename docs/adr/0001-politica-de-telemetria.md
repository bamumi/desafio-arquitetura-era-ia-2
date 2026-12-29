# 0001. Filtrar a telemetria do assistente antes de exportar

- Status: aceita
- Data: 2026-12-29
- Nível: solução

## Contexto

O INC-06 registrou dados pessoais no Jaeger. O suporte precisa distinguir falhas
de cache, busca e modelo, mas em produção não precisa de conteúdo. Em um
laboratório de desenvolvimento, as mensagens ajudam a conferir o contexto.

## Opções consideradas

1. Exportar direto ao Jaeger e filtrar somente no aplicativo. É simples,
   mas uma alteração futura nos atributos pode voltar a expor conteúdo.
2. Proibir conteúdo em todos os ambientes. Reduz o risco, mas impede a
   inspeção de mensagens fictícias que o exercício exige em desenvolvimento.
3. Controlar a captura na aplicação e aplicar uma segunda barreira no Collector,
   que é o único componente autorizado a exportar ao Jaeger.

## Decisão

Adotar a opção 3. APP_ENV controla a captura. Produção não captura mensagens.
Desenvolvimento captura as mensagens system e user no span do modelo. O
Collector limita serviços, spans e atributos, remove eventos e texto de erros,
redige os formatos de CPF e salário do laboratório e só preserva mensagens
no ambiente de desenvolvimento. Latência, origem e contagem de tokens são
observáveis sem gravar a pergunta ou a resposta como campos separados.

## Consequências

A política de exportação fica em uma configuração legível e independente do
backend de traces. A perda de texto em falhas e a máscara de valores em reais
são intencionais. Desenvolvimento é restrito a dados fictícios. A política não
apaga traces já gravados nem substitui a revisão de formatos de dados quando
o sistema passa a consumir novas fontes.

## Evidência

- Incidente: INC-06. Item versionado da suíte: inc06-producao.
- Verificação da etapa 4: [observability_smoke.py](../../evals/observability_smoke.py),
  que verifica a árvore do trace pela borda e envia dados sintéticos ao Collector
  para conferir o que chega ao Jaeger em ambos os modos.
- [Resultado da etapa 4](../../otel/validacao-etapa-4.json): seis verificações
  passaram em produção e seis em desenvolvimento. Esse resultado não representa
  uma execução da suíte completa nem do gate pareado.

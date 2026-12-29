# 0003: Prefixo estável no provider

Nível: software

**Contexto.** INC-04: a data e hora dinâmicas antes do manual reduziam o reaproveitamento do prefixo.

**Opções.** Remover a hora, arredondá-la ou movê-la para depois da parte estável.

**Decisão.** Manter o manual no início e incluir a hora completa, com fuso, na mensagem da chamada que contém a pergunta.

**Consequências.** O provider continua recebendo a data e hora a cada chamada. Se o manual mudar, o prefixo precisa aquecer novamente.

**Evidência.** Item oficial: `inc04-prefixo`. O teste defensivo `test_provider_reuses_stable_prefix` observou tokens reutilizados no provider simulado após duas chamadas normais.

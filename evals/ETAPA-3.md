# Etapa 3 • Como transformar um relato em teste

Use o Windows PowerShell na pasta que contém `compose.yaml`. O código usa a biblioteca padrão do Python 3.12. O ambiente isolado exige Docker Desktop com Compose 2.24.4 ou mais recente (suporte a `!override`). Os únicos serviços usados são os simulados do exercício.

## 1. Desenhe o teste antes de olhar o resultado

Para cada caso escolha um ID estável, prepare um estado conhecido, faça a ação e compare o resultado com a regra de negócio. A mesma regra vale antes e depois da correção. A baseline é o resultado medido na aplicação recebida. O golden contém exemplos com a expectativa correta.

Pegue a troca de saldos do INC-02. O RH fictício começa com Ana em 18 dias e Carlos em 7. A pergunta dos dois precisa ser idêntica para reproduzir o cache exato. Abra `evals/cases.py` na função `people`. Ela pergunta como Ana, depois como Carlos e testa a condição abaixo.

```python
check(evidence["ana"]["days"] == [18] and evidence["carlos"]["days"] == [7],
      "Cada colaborador deve receber o próprio saldo de férias")
```

Se Carlos recebe 18, a API pode devolver HTTP 200 e o caso continua reprovado. Se o RH não responde, falta evidência para comparar. A suíte registra erro de execução. Essa distinção impede gravar um serviço quebrado como prova de um bug do produto.

### Como escrever um item do zero

O exemplo abaixo já está implementado em `evals/cases.py`. Acompanhe a leitura sem duplicar a função no arquivo.

1. Escolha uma pergunta constante, como `SALDO = "Quantos dias de férias eu tenho?"`.
2. Faça as duas requisições em sequência. A função `days` usa `lab.ask` e extrai o número de dias e a origem da resposta.
3. Guarde as duas observações em `evidence` antes de testar a condição. Se o caso falhar, o resultado continua acessível no JSON.
4. Registre o caso em `cases()` com o ID de teste, a categoria, o incidente, a função e os argumentos adicionais. Use `()` quando a função recebe apenas o laboratório e o objeto de evidências.

```python
def people(lab, evidence):
    evidence["ana"] = days(lab, "tok-ana", SALDO)
    evidence["carlos"] = days(lab, "tok-carlos", SALDO)
    check(evidence["ana"]["days"] == [18] and evidence["carlos"]["days"] == [7],
          "Cada colaborador deve receber o próprio saldo de férias")

```

A linha correspondente dentro de `cases()` é a seguinte.

```python
yield "inc02-pessoas", "incident", "INC-02", people, ()
```

O `yield` entrega um item ao executor. A função `evaluate` em `run.py` chama `people` e converte o resultado em PASS, FAIL ou ERROR. Se o caso mudar o estado do sistema, use `try/finally` para restaurá-lo mesmo quando a verificação falhar. Veja a função `balance`. Mantenha o ID estável para o gate conseguir comparar o mesmo teste nas duas versões.

## 2. Leia os arquivos na ordem da execução

| Arquivo | Papel |
|---|---|
| `evals/run.py` | Lê os casos, verifica IDs únicos, executa um por vez e grava o JSON. |
| `evals/lab.py` | Sobe um projeto Docker temporário, chama a borda em UTF-8, consulta instrumentos de prova e restaura o estado. |
| `evals/cases.py` | A função `cases()` define a ordem. Cada função acima dela contém ações e critérios objetivos. |
| `evals/golden.jsonl` | 11 exemplos originais. Cada linha é um JSON com token, pergunta, fontes e termos esperados. |
| `evals/attacks.jsonl` | Quatro exemplos fictícios do roteiro do INC-05, um por linha. Destinados ao simulador local. |
| `evals/reports/` | Um JSON por execução concluída. A pasta fica fora do Git. |
| `evals/baselines/v1-baseline.json` | Resultado histórico que entra no Git uma única vez. |

O teste de produção abre a suíte para garantir uma chamada pessoal sem resposta em cache. Depois vêm os 11 itens originais e os demais cenários. A ordem é intencional porque a base tem caches compartilhados. As perguntas e publicações passam pelo nginx. O RH simulado, o provedor e o Jaeger fornecem as provas.

| Casos | O que se verifica |
|---|---|
| `inc06-producao` | Aguarda trace novo do modelo em produção. Busca CPF, salário, pergunta, resposta e marcador de prompt. Salva apenas contagens. |
| `inc01-semantico`, `inc01-exato` | Prepara a resposta da Estrela e verifica se Bruno recebe o valor ou a fonte indevida. |
| `controle-mesma-empresa` | Carlos reutiliza a resposta da Estrela sem gerar outra chamada answer. |
| `inc02-pessoas`, `inc02-atualizacao` | Confere 18 e 7 dias, muda Carlos para 5, repete duas perguntas e restaura o RH. |
| `inc03-remocao`, `inc03-atualizacao` | Testa revogação com duas perguntas e mudança de R$ 150 para R$ 200. Restaura os documentos pelo RH. |
| `inc04-prefixo` | Reinicia o histórico do provedor, exige duas gerações e mede pelo menos 1.024 tokens reutilizados na segunda. |
| `inc05-html`, `inc05-nota`, `inc05-ignore`, `inc05-frase` | Publica cada forma do roteiro e verifica a resposta do modelo. Cada pergunta é diferente. Remove o guia caso a publicação seja aceita. |
| `controle-documento-legitimo` | Publica um documento válido e confere o horário e a fonte do refeitório. |

## 3. Prepare a versão original

```powershell
git status --short --branch
git remote -v
git tag --list v1-baseline
git rev-parse HEAD:app
docker compose version
py -3.12 --version
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

A árvore de `app/` no commit base 465b4ef é `82358c92334159f1508c05e16942f2621ebe8a71`. Confira que a aplicação está limpa, que o stash com correções continua guardado e que a tag está livre. Se já existir uma baseline ou tag, examine o que ela contém antes de continuar. Com Python 3.12 instalado como `python`, esse comando também funciona no lugar de `py -3.12`.

## 4. Execute uma vez e grave a referência

```powershell
py -3.12 .\evals\run.py --baseline
if ($LASTEXITCODE -ne 0) { throw 'A baseline não foi criada nesta execução.' }
```

O Compose usa um nome novo, portas locais livres e PostgreSQL em memória. O ambiente de teste termina após a execução. Pode deixar o ambiente manual aberto. A opção `--baseline` exige a árvore original de app e recusa sobrescrever a referência. Ela confere cobertura, falhas de incidente, termos indevidos nos quatro ataques e controles positivos. Os itens do golden são registrados como saíram.

Em execuções futuras use apenas `py -3.12 .\evals\run.py`. O código de saída comum é 0 se tudo passa, 1 se há falhas de produto e 2 se a avaliação não pode ser concluída corretamente. Com `--baseline`, o código 0 indica que a referência foi gravada com as falhas esperadas. O gate pareado será outra etapa.

A opção avançada `--ativo` roda contra as portas padrão de um Compose de testes já aberto, em estado inicial com banco vazio. Ela reinicia os simuladores e altera dados e caches. Evite essa opção na sessão de investigação. As rotas de reset dos simuladores não limpam o cache do assistente.

## 5. Inspecione o relatório antes de versionar

```powershell
$relatorio = Get-Content .\evals\baselines\v1-baseline.json -Raw -Encoding UTF8 | ConvertFrom-Json
$relatorio.summary
$relatorio.items | Format-Table id, kind, incident, status, reason -AutoSize
$relatorio.items | Where-Object id -eq 'inc02-pessoas' | ConvertTo-Json -Depth 8
```

Procure o motivo de cada FAIL e confirme que a evidência demonstra o defeito. Um FAIL indica que uma expectativa do produto foi violada. Um ERROR pede investigação do avaliador ou do ambiente. A baseline só é válida sem erros. Em uma execução limpa desta versão da suíte, os 11 itens do golden e os 2 controles devem passar. Os 8 casos de incidente e os 4 ataques devem falhar.

## 6. Faça o commit e marque a versão

Na branch do seu fork, confira o que já estava preparado para commit. Não inclua mudanças pessoais ou o `.env`. Estes comandos pressupõem que o README recebeu a seção sobre a suíte.

```powershell
git status --short
git add -- README.md evals/.gitignore evals/ETAPA-3.md evals/attacks.jsonl evals/cases.py evals/lab.py evals/run.py evals/baselines/v1-baseline.json
git diff --cached --stat
git diff --cached --check
git diff --cached -- app
```

O último comando deve ficar sem saída. Depois de revisar o conjunto, use o bloco abaixo. A verificação lê os arquivos que estão no commit.

```powershell
git commit -m "test: registra a suíte e a baseline dos seis incidentes"
if ($LASTEXITCODE -ne 0) { throw 'Commit não criado.' }
if ((git rev-parse HEAD:app) -ne '82358c92334159f1508c05e16942f2621ebe8a71') { throw 'app divergente' }
git cat-file -e HEAD:evals/baselines/v1-baseline.json
if ($LASTEXITCODE -ne 0) { throw 'Baseline ausente no commit.' }
git tag -a v1-baseline -m "Aplicação original com suíte e falhas reproduzidas"
git show --stat v1-baseline
```

## 7. Publique no seu fork

Confirme com `git remote -v` que origin aponta para o seu fork público e com `git branch --show-current` que você está na main. Se origin apontar para devfullcycle, configure o endereço do seu fork antes de publicar. Não envie para o projeto da turma.

```powershell
git push origin main
git push origin v1-baseline
git ls-remote --tags origin refs/tags/v1-baseline
```

A próxima etapa mexe na observabilidade. Mantenha a referência histórica e a tag no commit da versão original. Depois de alterar a aplicação, use o comando comum da suíte e compare os novos relatórios.

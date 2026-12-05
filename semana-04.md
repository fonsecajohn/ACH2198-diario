# Semana 4

*Joao Victor Fonseca Souza, nusp 4442884*

Para essa semana, acabei precisando mudar de projeto. Depois do PR que abri na Semana 3 no OpenBB, fui acompanhar o andamento do repositório e vi que o projeto passou por uma transição recente: a empresa encerrou as operações e transferiu o repositório para a fundação sem fins lucrativos OpenBQ ([https://github.com/openbq-org/OpenBB](https://github.com/openbq-org/OpenBB)), fazendo o endereço antigo ([https://github.com/OpenBB-finance/OpenBB](https://github.com/OpenBB-finance/OpenBB)) redirecionar para lá. Desde o fim de novembro não houve novos merges, as revisões ficaram bem lentas e o meu PR #7887 segue aberto sem nenhum comentário. Como o meu objetivo aqui é conseguir interagir com mantenedores ativos e ter código revisado de verdade, achei melhor não esperar essa transição se estabilizar e procurei outro repositório.

Decidi então migrar para o **pylint**, uma ferramenta de análise estática para Python que eu já conhecia de uso e que tem uma comunidade bem ativa. Logo ao entrar no repositório, me deparei com um cenário bem parecido com o que eu tinha vivido no OpenBB na semana passada: o projeto tinha 214 pull requests abertos e quase toda issue mais simples já tinha alguém trabalhando ou um PR associado.

Mesmo assim, garimpando a lista, encontrei a issue **#5922**, que pedia para atualizar a documentação de como escrever plugins no pylint. O problema estava no exemplo da função `load_configuration` nessa página, que ainda chamava `get_checker()`, uma função que não existe mais. Para investigar o problema na prática, reproduzi o erro localmente:

1. Copiei o exemplo exato da documentação oficial e carreguei como plugin usando `pylint --load-plugins`, o que imediatamente gerou um `NameError` por causa do `get_checker()`.
2. Corrigi apenas o `get_checker` para testar o restante do exemplo e mantive a linha `linter.config.black_list += ('bin',)` que estava na própria documentação. Notei que não dava erro nenhum, mas a pasta `bin/` continuava sendo analisada normalmente, porque `black_list` é o nome antigo da opção que hoje se chama `ignore` (e o pylint só lê `ignore`).

Como a própria issue já tinha uma sugestão deixada por um mantenedor em 2022 orientando apenas a corrigir a documentação e remover a referência à função que tinha sido removida, segui exatamente essa linha. Atualizei o exemplo substituindo o `get_checker` e o `black_list` por `linter.config.good_names` e `linter.config.ignore`, e aproveitei para limpar um `import astroid` que estava sem uso, arrumar a indentação e corrigir um erro de digitação no trecho. Com tudo testado, abri o **PR #11920**.

Essa experiência me mostrou que exemplos de documentação também quebram com o tempo e muitas vezes passam batido porque não fazem parte da suíte de testes automatizados. Além disso, ler as discussões antigas na issue antes de sair codando ajuda muito a entender o que os mantenedores realmente esperam da correção, evitando retrabalho.

Para a próxima semana, vou aguardar a aprovação da pipeline de testes e a revisão dos mantenedores no PR #11920 para fazer qualquer ajuste que pedirem (e também pretendo rodar um `git log -S get_checker` no histórico do repositório para descobrir em qual commit exato a função antiga foi removida).

## Links

**Minha contribuição**

* PR #11920: [https://github.com/pylint-dev/pylint/pull/11920](https://github.com/pylint-dev/pylint/pull/11920)
* Código alterado: [https://github.com/pylint-dev/pylint/pull/11920/files](https://github.com/pylint-dev/pylint/pull/11920/files)
* Evidências: [evidencias/pylint-5922/](evidencias/pylint-5922/)

**Referências citadas no texto**

* Issue #5922: [https://github.com/pylint-dev/pylint/issues/5922](https://github.com/pylint-dev/pylint/issues/5922)
* Repositório atual do OpenBB na OpenBQ: [https://github.com/openbq-org/OpenBB](https://github.com/openbq-org/OpenBB)
* Endereço antigo do OpenBB (redireciona para a OpenBQ): [https://github.com/OpenBB-finance/OpenBB](https://github.com/OpenBB-finance/OpenBB)

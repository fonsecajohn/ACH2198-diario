# Semana 5

*Joao Victor Fonseca Souza, nusp 4442884*

A semana já começou com uma ótima notícia: o PR #11920, que abri na Semana 4 no **pylint**, foi aprovado e integrado (via squash merge no commit `fd56661`) pelo mantenedor Pierre Sassoulas, com um comentário de agradecimento. Com o merge, a issue #5922 foi fechada automaticamente depois de ficar aberta desde março de 2022, quase cinco anos. Confesso que esperava alguma demora ou pedido de ajuste, então ver a contribuição aceita em cerca de 11 horas foi bem animador, ainda mais comparando com o meu PR no OpenBB (#7887), que continua aberto e sem resposta. Isso também me mostrou como correções simples em documentação acabam ficando esquecidas por anos enquanto todo mundo foca nos bugs maiores do código.

![Pierre Sassoulas aprova o PR #11920 com "Thank you !" e faz o merge](evidencias/pylint-5922/pr-11920-aprovado-merge.png)

Com a contribuição aceita, fui garimpar uma próxima issue no próprio pylint. Olhei cerca de 40 issues abertas e notei que todas as 10 marcadas com "Good first issue" já tinham alguém atribuído ou um PR em andamento. Acabei filtrando três candidatas viáveis: a #3327, que exigiria mexer no código do repositório **astroid**; a #9215, que dependia de discutir primeiro com os mantenedores o nome de uma nova opção; e a **#10298**, que relatava um falso positivo de `E1133 (not-an-iterable)` e na análise inicial já indicava não ocorrer mais na branch principal. Escolhi a #10298 justamente por ser mais rápida de fechar (sem precisar abrir discussão de design antes) e por ter uma chance alta de ser aceita.

A issue #10298, aberta em março de 2025, descrevia um caso em que o pylint acusava `not-an-iterable` em um atributo de classe que recebia `None` em um `classmethod` e uma lista em outro. Ao olhar o histórico da discussão, vi que já tinha havido uma tentativa fechada sem comentário (#11325) e que em novembro outro colaborador chegou a pedir a issue, mas desistiu no mesmo dia depois de ser avisado de que poderia ser preciso mexer na inferência do astroid. Quando fui reproduzir o erro localmente, confirmei o que a triagem indicava: em uma versão mais antiga (pylint 4.0.5 com astroid 4.0.4), o falso positivo acontecia normalmente na linha 26; porém, rodando tanto na última versão publicada (4.1.5 com astroid 4.4.0) quanto na branch `main` do pylint (com astroid 4.4.1), o código passava limpo, sem nenhum erro.

Para entender o que tinha acontecido, fui investigar a relação entre os dois projetos. O pylint não analisa a estrutura do código sozinho, quem faz a inferência de tipos é o **astroid**, uma biblioteca separada mantida pela mesma equipe. Antes, ao ver o atributo da classe receber `None` e uma lista, o astroid informava apenas o `None` e, com base nisso, o pylint disparava o alerta de não iterável; nas versões mais novas, o astroid passou a considerar os dois valores possíveis, então o pylint não acusa mais o erro. Testando o `main` do pylint com versões diferentes do astroid, vi que o falso positivo ainda ocorria no astroid 4.3.4 e sumia no 4.4.0. A partir daí, rodei um `git bisect` entre essas duas tags (cerca de 165 commits) usando um script de sonda passando o caminho do clone do astroid para testar cada ponto automaticamente (de forma simplificada, a busca binária seguiu essa lógica):

```
git bisect start v4.4.0 v4.3.4
git bisect run python /caminho/para/sonda_astroid_10298.py /caminho/para/astroid

```

Em 7 passos, a busca binária apontou exatamente para o commit `219930919` (do astroid PR #3351), que melhorou a inferência de atributos de classe. A mensagem desse commit listava várias issues corrigidas no pylint, mas a #10298 tinha ficado de fora, inclusive quando os mantenedores atualizaram o astroid no PR #11817 e adicionaram os testes de regressão correspondentes.

Como o bug já estava resolvido na prática, mas a issue continuava aberta e sem proteção contra regressão, decidi contribuir seguindo exatamente o padrão do PR #11817. Abri o **PR #11926** adicionando o exemplo da issue como um teste funcional de regressão (`tests/functional/r/regression_04/regression_10298_class_attribute_set_in_classmethods.py`) junto com o fragmento de changelog (`doc/whatsnew/fragments/10298.false_positive`). Na hora de abrir o PR, acabei deixando passar o texto inteiro do template do GitHub na descrição, mas logo editei para deixar tudo limpo e apontando `Closes #10298` (sem precisar poluir a issue com um comentário extra). Todos os 22 checks passaram e agora o PR aguarda revisão.

Essa investigação mudou bastante a forma como encaro o trabalho em projetos grandes. Em repositórios com centenas de issues abertas, pelo menos neste caso, um problema acabou sendo resolvido de forma indireta por uma mudança em outra dependência e continuou aberto só porque ninguém ligou os pontos. Além disso, aprendi que adicionar um teste de regressão é uma contribuição bem valiosa, porque garante que um comportamento que voltou a funcionar não quebre de novo no futuro. Também achei o `git bisect` uma ferramenta muito prática para rastrear mudanças no histórico sem ficar chutando commits, e fica a lição de sempre revisar o corpo do PR no GitHub antes de clicar para criar, para não deixar sobras do template.

Para a próxima semana, vou acompanhar a revisão do PR #11926 e fazer qualquer ajuste que pedirem. Além disso, ainda quero rodar o `git log -S get_checker` da Semana 4 em um clone limpo fora da pasta sincronizada pelo OneDrive (onde tive erros de permissão no `.git`) para descobrir de onde veio aquela função na documentação, e pretendo olhar a issue #3327 do pylint para tentar uma correção diretamente no código do astroid.

## Links

**Minha contribuição**

* PR #11926: https://github.com/pylint-dev/pylint/pull/11926
* Código alterado: https://github.com/pylint-dev/pylint/pull/11926/files
* Evidências da #10298: [evidencias/pylint-10298/](evidencias/pylint-10298/)
* PR #11920 (merge da Semana 4): https://github.com/pylint-dev/pylint/pull/11920
* Review com o agradecimento: https://github.com/pylint-dev/pylint/pull/11920#pullrequestreview-6209543141
* Commit do merge: https://github.com/pylint-dev/pylint/commit/fd566618cfc2c5e6bd40aaf0372ac0f40f15a587
* Print do merge: [evidencias/pylint-5922/](evidencias/pylint-5922/)

**Referências citadas no texto**

* Issue #10298: [https://github.com/pylint-dev/pylint/issues/10298](https://github.com/pylint-dev/pylint/issues/10298)
* Issue #5922: [https://github.com/pylint-dev/pylint/issues/5922](https://github.com/pylint-dev/pylint/issues/5922)
* astroid PR #3351: [https://github.com/pylint-dev/astroid/pull/3351](https://github.com/pylint-dev/astroid/pull/3351)
* Commit da correção no astroid: [https://github.com/pylint-dev/astroid/commit/219930919dfbb71f16ebf97ab3884c10c9ea13bb](https://github.com/pylint-dev/astroid/commit/219930919dfbb71f16ebf97ab3884c10c9ea13bb)
* PR #11817 (testes de regressão): [https://github.com/pylint-dev/pylint/pull/11817](https://github.com/pylint-dev/pylint/pull/11817)
* PR #11325 (tentativa anterior fechada): [https://github.com/pylint-dev/pylint/pull/11325](https://github.com/pylint-dev/pylint/pull/11325)

# Semana 7

*Joao Victor Fonseca Souza, nusp 4442884*

Começando a Semana 7 acompanhando o andamento do PR #11941 da semana passada: por enquanto ele segue aberto, ainda sem revisão ou rótulos dos mantenedores, apenas com o comentário automático do Codecov e os 23 de 24 checks passando (faltando o rótulo `Skip news` para o `Changelog Entry Check`). Como ele foi aberto há poucas horas, ainda depende de um mantenedor aplicar esse rótulo e deixa em aberto a decisão sobre incluir ou não o `pydantic` no CI, faz sentido que leve um pouco mais de tempo para ser avaliado.

Olhando para o que eu havia planejado na Semana 6, o plano acabou mudando mais uma vez. Ainda não rodei o `git log -S get_checker` em um clone fora do OneDrive (e como já arrastei essa pendência por três semanas, decidi deixar de lado por enquanto para focar em contribuições ativas). Além disso, fui investigar as duas issues que tinha deixado engatilhadas para mexer no código-fonte e vi que nenhuma das duas valia a pena agora: na **#3327**, a correção exigiria remover um atributo legado de módulos no **astroid**, algo que já teve uma tentativa fechada no PR `astroid#1995` por quebrar testes no pylint e ser considerado inviável; já na **#7460**, os comentários de 2022 deixavam claro que o problema depende de uma mudança arquitetural maior no fluxo de controle (ligada à #841 e à #4795), e em outubro de 2026 outro colaborador já havia comentado na #841 que tinha uma correção local para essa causa comum. Ler o histórico antes de sair codando evitou bastante retrabalho.

Fui então fazer uma nova triagem no repositório, cruzando as issues abertas sem atribuição com os PRs em andamento (inclusive no astroid). Várias issues reproduziam localmente, mas já tinham PR aberto no repositório vizinho (como #9222, #9439 e #10472) ou já haviam sido corrigidas sem serem fechadas (caso da #8890). Sobrou então a **#9908** ("False positive E1126 (invalid-sequence-index) on generic type alias with forward ref"), que era um falso positivo bem delimitado no próprio pylint e sem ninguém trabalhando.

O problema da #9908 acontecia quando um código usava `from __future__ import annotations` (PEP 563) e definia um type alias como string para referência futura, por exemplo `Alias2: TypeAlias = "list[T]"`. Com as anotações adiadas, o Python guarda as anotações como texto em tempo de execução e nunca tenta indexar a string de verdade ao ler `x2: Alias2[int]`. O pylint, porém, não levava isso em conta: enxergava `Alias2` como a string `"list[T]"` e disparava `E1126 (invalid-sequence-index)` como se o código estivesse tentando indexar uma string com `int`.

Ao ler a discussão de 2024 na issue, vi um detalhe importante: um colaborador inicialmente achou que o aviso estava certo porque o exemplo original, sem o import do `__future__`, falhava em tempo de execução com `TypeError`. O autor da issue então corrigiu o exemplo mostrando que, com `from __future__ import annotations`, o código roda sem erro e mesmo assim o pylint dispara o falso positivo. Por isso, a correção não podia simplesmente desligar o aviso em qualquer anotação de tipo, mas apenas quando a avaliação adiada estivesse ativa.

Investigando o arquivo `pylint/checkers/typecheck.py`, encontrei o precedente exato do que eu precisava: para a mensagem `no-member` (no método `visit_attribute`, onde essa guarda entrou pelo PR #6608), o pylint já verificava se a avaliação adiada estava habilitada e se o nó estava dentro de um contexto de anotação de tipo. Apliquei a mesma guarda no início do método `_check_invalid_sequence_index`, mantendo outras checagens (como `unsubscriptable-object`) intactas:

```
if self._postponed_evaluation_enabled and is_node_in_type_annotation_context(
    subscript
):
    return None

```

Para validar a mudança, criei o teste funcional `tests/functional/i/invalid/invalid_sequence_index_postponed_evaluation.py` cobrindo anotações de variável, argumento, retorno e atributo de classe (que agora passam sem aviso), além de um caso fora de anotação (`NOT_AN_ANNOTATION = StrAlias[int]`), que continua disparando `E1126` porque ali o Python realmente falha em tempo de execução. Como no Python 3.14 (PEP 649) o pylint também considera a avaliação adiada por padrão, fixei `from __future__ import annotations` no topo do teste para garantir o mesmo comportamento em todas as versões do Python que rodam no CI. Localmente, confirmei que o teste novo falhava sem a correção (disparando 4 avisos a mais nas anotações) e passava com ela aplicada; além disso, a suíte funcional inteira fechou com 997 testes aprovados e 0 falhas, e a cobertura confirmou que os dois caminhos do `if` foram exercitados.

Abri então o **PR #11943** incluindo o fragmento de changelog `doc/whatsnew/fragments/9908.false_positive` com `Closes #9908`, e logo depois conferi pela API que a descrição saiu limpa, sem sobras do template do GitHub. Como o `Closes #9908` já liga o PR diretamente à issue, optei por não abrir um comentário extra nela. Desta vez, com o fragmento de changelog presente, o `Changelog Entry Check` já passou logo no início da execução do CI; além disso, o Codecov confirmou que todas as linhas alteradas estão cobertas por testes e o primer indicou que a mudança não tem efeito nos projetos open source que ele verifica.

Essa semana marcou minha primeira contribuição alterando diretamente a lógica de um checker do pylint, depois de três semanas mexendo em documentação e testes. O mais interessante foi perceber que uma mudança de apenas 4 linhas exigiu entender a PEP 563, a PEP 649 do Python 3.14 e ler o histórico da issue para não criar um falso negativo onde o código realmente quebraria. Encontrar um padrão já aprovado no mesmo arquivo deu bem mais segurança na hora de propor a solução, e ficou claro que o tamanho do diff não mede o esforço de investigação por trás dele.

Para a próxima semana, vou acompanhar a revisão e os resultados finais do CI tanto no PR #11943 quanto no PR #11941, fazendo os ajustes que os mantenedores pedirem. Se sobrar tempo para uma nova issue, pretendo olhar a #8213 (um falso negativo envolvendo `isinstance` com tipos genéricos) ou avaliar se vale estender essa mesma proteção de anotações adiadas para o aviso `unsubscriptable-object`.

## Links

**Minha contribuição**

* PR #11943: https://github.com/pylint-dev/pylint/pull/11943
* Código alterado: https://github.com/pylint-dev/pylint/pull/11943/files
* Evidências da #9908: [evidencias/pylint-9908/](evidencias/pylint-9908/)
* PR #11941 (Semana 6, aguardando revisão): https://github.com/pylint-dev/pylint/pull/11941

**Referências citadas no texto**

* Issue #9908: https://github.com/pylint-dev/pylint/issues/9908
* Comentário inicial na issue ("looks like a true positive"): https://github.com/pylint-dev/pylint/issues/9908#issuecomment-2334299137
* Correção do exemplo pelo autor (com `from __future__`): https://github.com/pylint-dev/pylint/issues/9908#issuecomment-2334589179
* Comentário confirmando o problema ("I see the problem now"): https://github.com/pylint-dev/pylint/issues/9908#issuecomment-2336531443
* Precedente no PR #6608 (`no-member` em anotações): https://github.com/pylint-dev/pylint/pull/6608
* Guarda equivalente no `typecheck.py`: https://github.com/pylint-dev/pylint/blob/2b3223064/pylint/checkers/typecheck.py#L1186-L1189
* PEP 563 (`from __future__ import annotations`): https://peps.python.org/pep-0563/
* PEP 649 (avaliação adiada no Python 3.14): https://peps.python.org/pep-0649/
* Issue #3327: https://github.com/pylint-dev/pylint/issues/3327
* Tentativa anterior no `astroid#1995`: https://github.com/pylint-dev/astroid/pull/1995
* Issue #7460: https://github.com/pylint-dev/pylint/issues/7460#issuecomment-1245678868
* Comentário do mantenedor sobre a causa comum na #841: https://github.com/pylint-dev/pylint/issues/841#issuecomment-1256680086
* Comentário com correção local na #841 (outubro/2026): https://github.com/pylint-dev/pylint/issues/841#issuecomment-6198015925

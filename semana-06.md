# Semana 6

*Joao Victor Fonseca Souza, nusp 4442884*

Comecei com uma boa notícia no **pylint**: o PR #11926, que abri na Semana 5 com o teste de regressão, foi aprovado e integrado no dia 06/12 (via commit `68ba703`) pelo mantenedor Pierre Sassoulas, com um comentário de agradecimento e sem nenhum pedido de ajuste. O merge saiu em cerca de 3 horas depois da abertura, bem mais rápido que as 11 horas da semana anterior, fechando automaticamente a issue #10298 e entrando no milestone da versão 4.2.0. Ter uma segunda contribuição seguida aceita em poucas horas pelo mesmo mantenedor deu bastante confiança para continuar no repositório, e dá uma satisfação bem grande saber que o teste vai fazer parte oficial da próxima release.

![Pierre Sassoulas aprova o PR #11926 com "Thank you, appreciated !" e faz o merge](evidencias/pylint-10298/pr-11926-aprovado-merge.png)

Olhando para o que eu havia planejado no post anterior, o acompanhamento do #11926 deu certo, mas acabei mudando de rota nos outros dois pontos: ainda não rodei o `git log -S get_checker` em um clone fora do OneDrive e também deixei a issue #3327 (que exigiria mexer no astroid) para depois, porque queria uma tarefa mais autocontida que eu conseguisse investigar e resolver ainda nesta rodada.

Fui então procurar uma nova issue no pylint e o cenário de concorrência continuava bem forte: das 24 issues que avaliei, todas as 4 marcadas como "Good first issue" que não tinham ninguém atribuído (#11702, #9063, #5493 e #5471) já contavam com PR aberto, outras 6 já tinham correção em andamento no astroid, e duas issues abertas no próprio dia 07/12 já tinham recebido PR no mesmo dia. Entre as poucas alternativas que sobraram sem disputa, escolhi a **#9270** ("Two tests fails with pydantic installed") por ser uma manutenção bem direta nos testes do próprio pylint, sem depender de abrir discussão prévia de design na issue.

A issue #9270 estava aberta desde novembro de 2023 com o rótulo `Help wanted` e relatava que dois testes funcionais falhavam quando o `pydantic` estava instalado no ambiente. Reproduzindo o cenário na branch `main`, vi que um deles (`no_name_in_module`) já não falhava mais, mas o `dataclass_with_field` continuava sendo a única falha em toda a suíte funcional (1 falha em 996 testes) quando o `pydantic` estava presente (`Expected in testdata: 7: import-error`).

O motivo disso está na forma como os testes funcionais do pylint são estruturados: cada teste usa um arquivo `.py` com comentários `# [mensagem]` nas linhas onde um alerta é esperado e um `.txt` com a saída esperada. Esse teste importava `from pydantic.dataclasses import dataclass` e esperava de propósito um `import-error`, já que o CI do pylint não instala o `pydantic`. Enquanto o pacote não estava instalado, o import falhava e o teste passava apenas por conferir esse erro de importação; já na máquina de quem tinha o pacote instalado, o import funcionava e o teste acusava falha por não emitir o erro.

Nos comentários da issue, o mantenedor explicou que o `pydantic` tinha aparecido como dependência indireta do pylint na época (via `isort` e `requirementslib`) e deixou clara a solução esperada: atualizar o teste para garantir que o `pydantic` estivesse instalado ou que o teste fosse pulado quando o pacote não estivesse disponível.

Para corrigir o problema sem adicionar uma dependência externa pesada ao ambiente de CI (já que o `pydantic` traz o `pydantic-core`), segui o padrão que outros quatro testes do pylint já usam com o pacote `six`. Removi o `# [import-error]` do arquivo `dataclass_with_field.py`, apaguei o `.txt` (já que, com o pacote instalado, nenhuma mensagem deve ser emitida) e criei um arquivo `dataclass_with_field.rc` configurando a exigência do pacote:

```
[testoptions]
requires = pydantic

```

Com essa opção, o executor de testes do pylint verifica se o `pydantic` pode ser importado: se não estiver instalado, o teste é pulado automaticamente; se estiver instalado, o teste roda de verdade e passa, zerando as falhas da suíte inteira. Abri o **PR #11941** com esses três arquivos (sem precisar alterar código-fonte do pylint nem criar fragmento de changelog, e deixando na descrição a oferta de adicionar o `pydantic` aos requisitos de teste caso os mantenedores prefiram que ele rode também no CI). Desta vez também apliquei a lição da semana passada e conferi o corpo do PR logo após abrir para garantir que não sobrou nada do template do GitHub. Dos 24 checks automáticos, 23 passaram; o único que falhou foi o `Changelog Entry Check`, porque PRs só de teste não levam fragmento de changelog e dependem de um mantenedor aplicar o rótulo `Skip news`.

Essa terceira contribuição deixou claro para mim o dilema de lidar com dependências opcionais em testes: ao optar por apenas pular o teste quando o `pydantic` não está instalado, o cenário real continua sem rodar no CI, o que não é o ideal se o objetivo for evitar regressões automaticamente. Ainda assim, achei mais prudente começar pela mudança mínima sugerida pelo mantenedor e deixar a inclusão no `requirements_test.txt` como opção para ele decidir, em vez de aumentar o peso da instalação do CI por conta própria. Além disso, aprendi a sempre conferir se ninguém abriu um PR na issue minutos antes de eu começar, e entender na prática como os arquivos `.py`, `.txt` e `.rc` se combinam nos testes funcionais deu uma base muito boa de como o pylint valida cada regra.

Para a próxima semana, vou acompanhar a revisão do PR #11941 e ajustar caso os mantenedores prefiram incluir o `pydantic` no CI. Além disso, ainda quero rodar o `git log -S get_checker` em um clone limpo fora do OneDrive para fechar aquela investigação pendente da Semana 4, e pretendo partir para uma correção diretamente no código-fonte, seja olhando a issue #3327 (no astroid) ou perguntando na issue #7460 antes de implementar.

## Links

**Minha contribuição**

* PR #11941: https://github.com/pylint-dev/pylint/pull/11941
* Código alterado: https://github.com/pylint-dev/pylint/pull/11941/files
* Evidências da #9270: [evidencias/pylint-9270/](evidencias/pylint-9270/)
* PR #11926 (merge da Semana 5): https://github.com/pylint-dev/pylint/pull/11926
* Review com o agradecimento: https://github.com/pylint-dev/pylint/pull/11926#pullrequestreview-6213090389
* Commit do merge: https://github.com/pylint-dev/pylint/commit/68ba7037251b8d93f723f37825c68a4d7af5d638
* Print do merge: [evidencias/pylint-10298/](evidencias/pylint-10298/)

**Referências citadas no texto**

* Issue #9270: https://github.com/pylint-dev/pylint/issues/9270
* Comentário do mantenedor com a solução: https://github.com/pylint-dev/pylint/issues/9270#issuecomment-1849045205
* Comentário sobre o pydantic como dependência indireta: https://github.com/pylint-dev/pylint/issues/9270#issuecomment-1849022278
* Issue #10298 (fechada pelo merge): https://github.com/pylint-dev/pylint/issues/10298
* Documentação dos testes funcionais (opção `requires`): https://github.com/pylint-dev/pylint/blob/main/doc/development_guide/contributor_guide/tests/writing_test.rst
* Onde o teste é pulado no código: https://github.com/pylint-dev/pylint/blob/2b3223064/pylint/testutils/lint_module_test.py#L121-L127

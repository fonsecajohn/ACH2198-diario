# Semana 8

*Joao Victor Fonseca Souza, nusp 4442884*

Começando a Semana 8 acompanhando os PRs abertos nas semanas anteriores: tanto o #11941 (Semana 6) quanto o #11943 (Semana 7) seguem abertos, ainda sem revisão de mantenedor ou rótulos aplicados, contando apenas com os comentários automáticos dos robôs (no #11943, o Codecov confirmou a cobertura total das linhas alteradas, o primer apontou "no effect" e o CodSpeed registrou um alerta de desempenho com o aviso de que a medição pode não ser confiável). Depois de ver os PRs das semanas 4 e 5 serem aceitos em menos de um dia, lidar com uma fila de espera maior exige um pouco mais de paciência, mas isso não me impediu de continuar contribuindo.

Olhando para o que eu havia planejado na Semana 7, pela primeira vez consegui cumprir exatamente a issue prometida: investigar e atacar a **#8213**. Já a ideia de estender a proteção de anotações adiadas para o `unsubscriptable-object` ficou de lado para focar nessa tarefa, e o `get_checker` da Semana 4 seguiu descartado como já havia decidido. Ter deixado a #8213 previamente triada facilitou bastante o início do trabalho.

Mesmo já tendo uma boa candidata, fiz uma checagem geral no repositório para garantir que nada havia mudado e vi que a disputa continuava intensa: entre centenas de issues abertas sem atribuição, quase todas as mais recentes já tinham PR aberto, outras dependiam de mudanças no **astroid**, e um mesmo colaborador havia comentado em três issues diferentes (#8923, #5678 e #7843) apresentando protótipos, o que ativa a janela de reserva de 15 dias prevista no `AGENTS.md` do projeto. Como a #8213 seguia livre e sem PR vinculado, segui com ela.

A issue #8213, aberta em fevereiro de 2023 pelo colaborador `nickdrozd`, relatava um falso negativo na mensagem `W1116 (isinstance-second-argument-not-valid-type)`. Em Python, usar um tipo genérico parametrizado como `list[int]` (PEP 585) no segundo argumento de `isinstance(0, list[int])` gera `TypeError` em tempo de execução, porque `list[int]` é um `types.GenericAlias` e não uma classe válida para essa verificação. O pylint deveria emitir um alerta nesse caso, mas passava direto sem avisar. Um detalhe curioso é que o próprio autor da issue já havia deixado esse caso anotado dentro do arquivo de teste funcional `tests/functional/i/isinstance_second_argument_py310.py` sob uma seção `# FALSE NEGATIVES` havia quase quatro anos.

Investigando a função `_is_invalid_isinstance_type` em `pylint/checkers/typecheck.py`, descobri o motivo do falso negativo: o pylint pergunta ao astroid o que é o argumento (`safe_infer`), e para expressões como `list[int]`, `typing.List[int]` ou `collections.abc.Iterable[int]`, o astroid devolve apenas a classe base (`list`, `dict`, etc.), descartando o parâmetro `[int]`. Como o pylint recebe uma classe normal, ele considera o argumento válido. Para resolver isso sem precisar alterar a inferência no repositório do astroid, tratei a forma sintática diretamente no pylint antes da inferência completa:

```python
    if isinstance(arg, nodes.Subscript):
        value = utils.safe_infer(arg.value)
        if isinstance(value, nodes.ClassDef) and value.qname() != "typing.Union":
            return True
```

Com essas linhas, sempre que o argumento tiver formato de subscrito (`algo[...]`) e a base inferida for uma classe, o pylint passa a acusar o uso inválido. Os casos combinados com união (`list[int] | None`) ou tupla (`(list[int], str)`) passaram a funcionar automaticamente porque a função já se chama de forma recursiva para cada elemento. Além disso, deixei o caso de alias (`ListOfInts = list[int]`) explicitamente documentado como limitação conhecida no teste, já que ali o nome chega ao pylint sem o subscrito sintático e o índice já foi perdido pelo astroid.

Um ponto importante da implementação foi a exceção `value.qname() != "typing.Union"`. Desde o Python 3.10, `typing.Union[int, str]` e `typing.Optional[int]` são aceitos normalmente pelo `isinstance` em tempo de execução. No Python 3.12 o astroid enxerga `typing.Union` como função, mas a partir do Python 3.14 (conforme o `brain_typing.py` do astroid) ele passa a ser representado como classe. Sem essa exceção, o pylint passaria a disparar falsos positivos nas versões mais novas do Python. Mesmo sem ter o Python 3.14 instalado na minha máquina, pude validar a exceção com segurança nos jobs de CI do PR rodando nas versões 3.14 e 3.15 no Linux e no Windows.

Atualizei o arquivo `tests/functional/i/isinstance_second_argument_py310.py`, movendo `isinstance(0, list[int])` da lista de falsos negativos para os casos validados e adicionando cenários novos tanto para tipos inválidos (`typing.List[int]`, `collections.abc.Iterable[int]`, subclasse de `Generic`, união e tupla) quanto para casos que não devem gerar alerta (`typing.Union[int, str]`, `typing.Optional[int]` e indexação normal de uma tupla de classes). No Windows, precisei converter manualmente as quebras de linha do `.txt` gerado para LF antes do commit, já que o `.gitattributes` do projeto preserva a terminação original nesses arquivos. Localmente, confirmei que o teste falhava sem a correção (faltando as 6 novas mensagens) e passava com ela, além de rodar a suíte funcional completa (997 aprovados e 0 falhas), verificar a cobertura de 100% nas linhas novas e testar a regra contra 557 módulos da biblioteca padrão sem nenhum aviso novo.

Com tudo testado, abri o **PR #11949** acompanhado do fragmento de changelog `doc/whatsnew/fragments/8213.false_negative` com `Closes #8213` (meu primeiro fragmento do tipo `false_negative`, já que os anteriores eram `false_positive`). Como a primeira linha do commit ficou um pouco longa, o GitHub cortou o título automático na hora de abrir o PR, então ajustei manualmente pelo navegador e conferi a descrição pela API para garantir que não sobrou nada do template. Nos checks automáticos, 42 de 43 passaram (incluindo Python 3.14 e 3.15 e os testes na biblioteca padrão); o único que falhou foi a análise de desempenho do CodSpeed (-14,24%), mas provavelmente é apenas ruído de medição, já que as únicas métricas afetadas usam tempo de relógio (Walltime), rodaram em hardware diferente da base segundo o próprio robô e a inferência extra só acontece quando o segundo argumento do `isinstance` é um subscrito.

Um resultado bem interessante veio do comentário automático do **primer**, que roda o pylint modificado contra repositórios reais de código aberto: ele detectou 3 avisos novos no projeto `home-assistant`, justamente em linhas dentro de um bloco `if TYPE_CHECKING:` que faziam `assert isinstance(devices, list[DeviceModel])` e já tinham `# type: ignore[misc]` indicando que o mypy também aponta esse erro ali. Mesmo sendo código que nunca é executado, o pylint por padrão não ignora blocos `TYPE_CHECKING` para essa regra, então o comportamento está consistente com o restante do checker.

Essa semana consolidou bastante o meu fluxo de contribuição no pylint, agora cobrindo também um caso de falso negativo. Diferente da semana passada, em que o pylint acusava erro onde não devia, aqui o desafio foi ensinar o linter a enxergar um erro de execução que passava batido porque o astroid simplificava demais o tipo. Ver o primer apontar impacto real em um projeto grande como o home-assistant, e perceber como uma mudança de 4 linhas exige cuidar de detalhes do Python 3.14 e de formatação de fim de linha no Windows, mostra bem a diferença entre apenas fazer um teste local passar e preparar código para produção.

Para a próxima semana, vou acompanhar as revisões dos mantenedores nos três PRs abertos (#11949, #11943 e #11941), respondendo a eventuais dúvidas sobre o resultado do primer ou sobre o ruído do CodSpeed e fazendo os ajustes que pedirem. Caso sobre espaço antes de receber retorno, posso investigar se o mesmo problema de genéricos parametrizados ocorre com `issubclass` ou olhar alguma das reservas levantadas na triagem desta semana, como a #5794 ou a #6748.

## Links

**Minha contribuição**

* PR #11949: https://github.com/pylint-dev/pylint/pull/11949
* Código alterado: https://github.com/pylint-dev/pylint/pull/11949/files
* Evidências da #8213: [evidencias/pylint-8213/](evidencias/pylint-8213/)
* Comentário do primer no PR: [https://github.com/pylint-dev/pylint/pull/11949#issuecomment-7537274741](https://github.com/pylint-dev/pylint/pull/11949#issuecomment-7537274741)
* Comentário do CodSpeed no PR: [https://github.com/pylint-dev/pylint/pull/11949#issuecomment-7537742914](https://github.com/pylint-dev/pylint/pull/11949#issuecomment-7537742914)
* Comentário do Codecov no PR: [https://github.com/pylint-dev/pylint/pull/11949#issuecomment-7537145312](https://github.com/pylint-dev/pylint/pull/11949#issuecomment-7537145312)
* PR #11943 (Semana 7, aguardando revisão): [https://github.com/pylint-dev/pylint/pull/11943](https://github.com/pylint-dev/pylint/pull/11943)
* PR #11941 (Semana 6, aguardando revisão): [https://github.com/pylint-dev/pylint/pull/11941](https://github.com/pylint-dev/pylint/pull/11941)

**Referências citadas no texto**

* Issue #8213: [https://github.com/pylint-dev/pylint/issues/8213](https://github.com/pylint-dev/pylint/issues/8213)
* Resposta do `nickdrozd` com referências na issue: [https://github.com/pylint-dev/pylint/issues/8213#issuecomment-2250361332](https://github.com/pylint-dev/pylint/issues/8213#issuecomment-2250361332)
* PR #8206 (que anotou o caso em `FALSE NEGATIVES`): [https://github.com/pylint-dev/pylint/pull/8206](https://github.com/pylint-dev/pylint/pull/8206)
* Seção `FALSE NEGATIVES` antes da correção: [https://github.com/pylint-dev/pylint/blob/f387929aa/tests/functional/i/isinstance_second_argument_py310.py#L25-L31](https://github.com/pylint-dev/pylint/blob/f387929aa/tests/functional/i/isinstance_second_argument_py310.py#L25-L31)
* Função `_is_invalid_isinstance_type` antes da correção: [https://github.com/pylint-dev/pylint/blob/f387929aa/pylint/checkers/typecheck.py#L883-L905](https://github.com/pylint-dev/pylint/blob/f387929aa/pylint/checkers/typecheck.py#L883-L905)
* PEP 585 (genéricos parametrizados): [https://peps.python.org/pep-0585/](https://peps.python.org/pep-0585/)
* `typing.Union` como classe no Python 3.14 (`astroid`): [https://github.com/pylint-dev/astroid/blob/v4.4.1/astroid/brain/brain_typing.py#L492-L499](https://github.com/pylint-dev/astroid/blob/v4.4.1/astroid/brain/brain_typing.py#L492-L499)
* Código do `home-assistant` apontado pelo primer: [https://github.com/home-assistant/core/blob/9dccac7fa5796679e3fa5e3189cd5db73c6d48e6/homeassistant/components/traccar_server/coordinator.py#L109-L112](https://github.com/home-assistant/core/blob/9dccac7fa5796679e3fa5e3189cd5db73c6d48e6/homeassistant/components/traccar_server/coordinator.py#L109-L112)
* Regras de reserva e duplicatas do projeto (`AGENTS.md`): [https://github.com/pylint-dev/pylint/blob/f387929aa/AGENTS.md](https://github.com/pylint-dev/pylint/blob/f387929aa/AGENTS.md)
* Exemplo de reserva de 15 dias na #8923: [https://github.com/pylint-dev/pylint/issues/8923#issuecomment-7439549149](https://github.com/pylint-dev/pylint/issues/8923#issuecomment-7439549149)

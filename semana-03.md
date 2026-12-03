# Semana 3

*por Joao Victor Fonseca Souza*

Dando continuidade ao trabalho no OpenBB, voltei ao repositório com o objetivo de cumprir o que havia planejado no último post: vasculhar as issues e encontrar um problema para atacar.

Porém, tive uma surpresa ao olhar a lista: quase todas as issues abertas já tinham pull requests associados (a #7864, por exemplo, já contava com três), e várias outras já estavam até resolvidas, mas continuavam abertas (como a #7618 e a #7619). Percebi que abrir mais um PR repetido só acabaria dando trabalho extra para os mantenedores.

Mudei então a abordagem: em vez de escolher algo direto da lista, resolvi rodar o projeto de verdade, chamando os fetchers de vários provedores para ver o que realmente quebrava. A maioria das falhas que encontrei eram apenas questões do meu ambiente ou de uso (bloqueios da Nasdaq e da CBOE, parâmetros que não passei ou erro de SSL), mas acabei esbarrando em um bug de verdade na integração com a Deribit, que é uma corretora de derivativos de cripto. Quando ocorria um erro, a própria API retornava a explicação do problema, mas o OpenBB simplesmente descartava essa mensagem e exibia apenas um genérico "HTTP 400". O detalhe curioso é que os testes passavam normalmente porque simulavam as respostas de erro da API com status 200, enquanto a API real responde aos erros com status 400.

A diferença no retorno de erro ficou assim:

```
Antes:  OpenBBError: Deribit answered public/get_last_settlements_by_currency with HTTP 400.
Depois: OpenBBError: Deribit returned an error for public/get_last_settlements_by_currency -> method_switched_off_by_admin
```

Decidi focar apenas nessa correção e abri um PR pequeno e direto ao ponto (#7887). Também aproveitei para deixar registradas duas outras observações que notei no código para que os mantenedores avaliem o que faz mais sentido fazer: o fato de a Deribit ter desligado o método de liquidações (settlements) e o descarte silencioso de erros na etapa de gather.

Quando vi três PRs disputando a mesma issue aberta, bateu um certo desânimo, porque parecia que não ia sobrar espaço para uma primeira contribuição útil. Mas ir direto testar os fetchers me mostrou que sempre tem problema escondido fora do backlog oficial. Além disso, ver os testes passarem com o código quebrado me deixou bem mais atento a testes baseados em respostas simuladas que não batem com a API real. Da próxima vez, vou sempre validar o comportamento batendo na API de verdade e usar respostas reais como base para os novos testes (como fiz nos 4 testes que adicionei nesse PR). Por isso mesmo preferi mandar um PR pequeno e focado nesse bug específico: facilita a revisão de quem mantém o projeto e me permite discutir o resto com eles antes de mexer em mais código.

Para as próximas semanas, vou aguardar a revisão do PR, responder aos feedbacks que surgirem e, caso os mantenedores concordem com a abordagem, abrir um PR de follow-up para resolver a questão dos erros no gather.

## Links

**Minha contribuição**

- PR #7887: https://github.com/openbq-org/OpenBB/pull/7887
- Código alterado: https://github.com/openbq-org/OpenBB/pull/7887/files

**Referências citadas no texto**

- Issue #7864 (três PRs abertos): https://github.com/openbq-org/OpenBB/issues/7864
- Issue #7618 (já resolvida, ainda aberta): https://github.com/openbq-org/OpenBB/issues/7618
- Issue #7619 (já resolvida, ainda aberta): https://github.com/openbq-org/OpenBB/issues/7619

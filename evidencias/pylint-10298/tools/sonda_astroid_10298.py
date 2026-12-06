"""Mostra o que o astroid infere para MyClass().value() (issue #10298 do pylint).

Uso:
    python -I sonda_astroid_10298.py [caminho/do/clone/do/astroid]

Sem argumento, usa o astroid instalado. Com o caminho de um clone, usa o
astroid desse clone (serve para o git bisect run).

Código de saída: 0 se o bug ainda acontece (só None é inferido),
1 se já foi corrigido (a lista [1] também é inferida), 125 se não deu para testar.
"""

import sys

if len(sys.argv) > 1:
    sys.path.insert(0, sys.argv[1])

import astroid  # noqa: E402

CODE = '''
class MyClass:
    @classmethod
    def setUpClass(cls):
        MyClass.x = None

    @classmethod
    def fill(cls):
        MyClass.x = [1]

    def value(self) -> list[int]:
        if MyClass.x is None:
            MyClass.fill()
        return MyClass.x


MyClass().value()  #@
'''

try:
    node = astroid.extract_node(CODE)
    inferred = [i.as_string() if hasattr(i, "as_string") else repr(i) for i in node.infer()]
except Exception as exc:  # revisão que não dá para testar
    print("pulando:", exc)
    sys.exit(125)

print(f"astroid {astroid.__version__} ({astroid.__file__}): MyClass().value() -> {inferred}")
sys.exit(1 if "[1]" in inferred else 0)

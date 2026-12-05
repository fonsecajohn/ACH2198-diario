# Inside hello_plugin.py
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pylint.lint import PyLinter


def register(linter: "PyLinter") -> None:
    """This required method auto registers the checker during initialization.

    :param linter: The linter to register the checker to.
    """
    print('Hello world')


def load_configuration(linter: "PyLinter") -> None:
    # We consider as good names of variables Hello and World
    linter.config.good_names += ('Hello', 'World')

    # We ignore bin directory
    linter.config.black_list += ('bin',)

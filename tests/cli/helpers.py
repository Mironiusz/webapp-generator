from prompt_toolkit.application import create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from generator.cli.wizard import Wizard, WizardAnswers

ENTER = "\r"
DOWN = "\x1b[B"
CTRL_C = "\x03"
CLEAR_LINE = "\x15"


def type_answer(answer: str) -> str:
    """Zwraca klawisze, którymi użytkownik kasuje treść pola, np. port domyślny albo poprzednią odpowiedź, wpisuje własną i ją zatwierdza."""
    return CLEAR_LINE + answer + ENTER


def type_into_wizard(wizard: Wizard, keys: str) -> WizardAnswers:
    """
    Przechodzi przez kreator, podając mu klawisze tak, jakby wpisał je użytkownik.
    Po podanych klawiszach idzie ctrl+c, bo kreator, który zadaje więcej pytań, niż przewidział test, czekałby na odpowiedź bez końca.
    """
    with create_pipe_input() as pipe_input, create_app_session(input=pipe_input, output=DummyOutput()):
        pipe_input.send_text(keys + CTRL_C)
        return wizard.get_answers()

"""Translate and execute Surud programs."""
from .compiler import translate
from .lab.core import Fault, execute

__all__ = ["Fault", "execute", "translate"]

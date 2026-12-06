"""Domain layer."""

__all__ = [
    # === Interfaces ===
    'HasID',
    'HasDefinitionID',
    'HasMeaningID',
    'HasDefinition',
    'HasMeaning',
    'HasQuestion',
    'HasAnswer',
    'Displayed',
    'Learnable',
    'PresentationProto',
    #
    # === Implementation ===
    'Question',
    'Card',
    'Term',
    'PresentationDomain',
    #
    # === Exceptions ===
    'NoItemsForExercise',
]

from .exceptions import (
    NoItemsForExercise,
)
from .models import (
    Card,
    PresentationDomain,
    Question,
    Term,
)
from .protocols import (
    Displayed,
    HasAnswer,
    HasDefinition,
    HasDefinitionID,
    HasID,
    HasMeaning,
    HasMeaningID,
    HasQuestion,
    Learnable,
    PresentationProto,
)

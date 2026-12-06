"""Presentation service."""

__all__ = [
    # Interface
    'PresentationUseCaseProto',
    'HasList',
    'HasAdd',
    'TermRepositoryProto',
    'CardRepositoryProto',
    'QuestionRepository',
]

from .protocols import (
    CardRepositoryProto,
    HasAdd,
    HasList,
    PresentationUseCaseProto,
    QuestionRepository,
    TermRepositoryProto,
)

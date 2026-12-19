from typing import TypedDict

from fastapi import APIRouter, HTTPException


class TranslationT(TypedDict):
    id: int
    foreign: str
    native: str


TRANSLATIONS: list[TranslationT] = [
    {'id': 1, 'foreign': 'red', 'native': 'красный'},
    {'id': 2, 'foreign': 'bag', 'native': 'сумка'},
]


router = APIRouter(
    prefix='/translations',
    tags=['translations'],
)


@router.get('/')
async def read_translations() -> list[TranslationT]:
    return TRANSLATIONS


@router.get('/{translation_id}')
async def read_translation(translation_id: int) -> TranslationT:
    translation = next(
        (t for t in TRANSLATIONS if t['id'] == translation_id),
        None,
    )
    if translation is None:
        raise HTTPException(status_code=404, detail='Translation not found')
    return translation

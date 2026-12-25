from typing import Annotated

from fastapi import APIRouter, Depends

from ..deps import get_current_user

router = APIRouter()


@router.get('/')
async def root(
    token: Annotated[str, Depends(get_current_user)],
) -> dict[str, str]:
    return {
        'message': 'Hello word!',
        'token': token,
    }

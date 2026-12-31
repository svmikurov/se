from fastapi import APIRouter

router = APIRouter()


@router.get('/')
async def root() -> dict[str, str]:
    return {
        'message': 'Hello word!',
        'full_name': 'no user yet',
    }

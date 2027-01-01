from typing import Protocol


class SetValidatorLike(Protocol):
    async def __call__(self, set_name: str) -> bool:
        ...

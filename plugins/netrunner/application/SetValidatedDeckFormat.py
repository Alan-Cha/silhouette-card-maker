from re import Match
from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat
from plugins.netrunner.application.SetValidatorPort import SetValidatorLike


class SetValidatedDeckFormat(NamedRegexDeckFormat):
    def __init__(self, set_validator: SetValidatorLike):
        self.set_validator = set_validator
        super().__init__()

    async def validate_match(self, match: Match[str]) -> bool:
        name = match.group('set_name')
        return await self.set_validator(name.strip()) if name is not None else True

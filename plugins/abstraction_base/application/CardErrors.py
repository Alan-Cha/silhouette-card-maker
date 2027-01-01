"""Shared per-card failure policy for resolution, retrieval and export."""
from plugins.abstraction_base.domain.Card import Card


CardErrors = list[tuple[str | int, str]]


def record_card_error(errors: CardErrors, card: Card, error: BaseException, *,
                      continue_on_card_error: bool, print_detail: bool = True) -> None:
    if not continue_on_card_error or not isinstance(error, Exception):
        raise error
    errors.append((card.id, str(error)))
    if print_detail:
        print(f'Error: {card.id}: {error}')


def report_card_errors(stage: str, errors: CardErrors) -> None:
    if errors:
        print(f'{stage}: {errors}')

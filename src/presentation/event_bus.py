from collections.abc import Callable

from src.presentation.events import Event


class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[type[Event], list[Callable[..., None]]] = {}

    def on(self, event_type: type[Event], handler: Callable[..., None]) -> None:
        self._handlers.setdefault(event_type, []).append(handler)

    def emit(self, event: Event) -> None:
        for h in self._handlers.get(type(event), []):
            h(event)

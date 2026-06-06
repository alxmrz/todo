class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[type, list[callable]] = {}

    def on(self, event_type: type, handler: callable) -> None:
        self._handlers.setdefault(event_type, []).append(handler)

    def emit(self, event) -> None:
        for h in self._handlers.get(type(event), []):
            h(event)

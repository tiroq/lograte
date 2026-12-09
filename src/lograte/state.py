def stream_state(idle: float, threshold: float, count: int, stopped: bool = False) -> str:
    if stopped:
        return "STOPPED"
    if idle >= threshold:
        return "INACTIVE"
    return "ACTIVE" if count else "IDLE"

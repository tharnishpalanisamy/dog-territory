def generate_conversation_title(message: str, max_length: int = 60) -> str:
    title = " ".join(message.split())

    if len(title) <= max_length:
        return title

    truncated = title[: max_length - 3]
    truncated = truncated.rsplit(" ", 1)[0] or truncated

    return f"{truncated}..."

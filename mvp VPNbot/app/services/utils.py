import uuid

def generate_uuid() -> str:
    """Генерирует новый UUID v4."""
    return str(uuid.uuid4())

def hex_to_name(hex_color: str) -> str:
    """Преобразует hex-код цвета в читаемое название."""
    hex_to_name_map = {
        "#000000": "черный",
        "#ffc0cb": "розовый",
        "#add8e6": "голубой",
        "#008000": "зеленый"
    }
    return hex_to_name_map.get(hex_color.lower(), hex_color)
"""Funções utilitárias."""


def hex_to_rgb(hex_color):
    """Converte #RRGGBB para tupla (r, g, b)."""
    hex_color = (hex_color or '#8a0b51').strip()
    if hex_color.startswith('#'):
        hex_color = hex_color[1:]
    if len(hex_color) == 6:
        return (
            int(hex_color[0:2], 16),
            int(hex_color[2:4], 16),
            int(hex_color[4:6], 16)
        )
    return (138, 11, 81)  # fallback

"""Process-local fonts for the restored GTK applications."""
from pathlib import Path


def load_kano_fonts():
    """Make the bundled Kano typeface available only to this GTK process."""
    import ctypes

    fonts = Path(__file__).resolve().parents[2] / "apps/make-art/www/fonts"
    if not fonts.is_dir():
        return
    config = ctypes.CDLL("libfontconfig.so.1")
    add_font = config.FcConfigAppFontAddFile
    add_font.argtypes = (ctypes.c_void_p, ctypes.c_char_p)
    for weight in ("regular", "bold"):
        path = fonts / f"bariol_{weight}-webfont.ttf"
        if path.is_file():
            add_font(None, bytes(path))

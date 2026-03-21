from drf_extra_fields.fields import Base64ImageField as DrfBase64ImageField


class Base64ImageField(DrfBase64ImageField):
    """
    Поле для приёма изображения в формате base64.

    Использует готовую реализацию из библиотеки drf-extra-fields.
    Поддерживает форматы:
    - data:image/png;base64,iVBORw0KGgo...
    - iVBORw0KGgo... (простая base64 строка)
    """
    pass

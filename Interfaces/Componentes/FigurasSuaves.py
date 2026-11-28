from PIL import Image, ImageDraw, ImageTk

def crearFiguraSuave(
    ancho,
    alto,
    radio,
    colorFondo,
    colorBorde=None,
    grosor=1
):

    escala = 4

    ancho = max(1, int(ancho))
    alto = max(1, int(alto))

    radio = min(radio, ancho / 2, alto / 2)

    imagen = Image.new(
        "RGBA",
        (ancho * escala, alto * escala),
        (0, 0, 0, 0)
    )

    dibujo = ImageDraw.Draw(imagen)

    dibujo.rounded_rectangle(
        (
            0,
            0,
            ancho * escala - 1,
            alto * escala - 1
        ),
        radius=int(radio * escala),
        fill=colorFondo,
        outline=colorBorde or None,
        width=grosor * escala
    )

    imagen = imagen.resize(
        (ancho, alto),
        Image.Resampling.LANCZOS
    )

    return ImageTk.PhotoImage(imagen)
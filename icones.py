"""Petits pictogrammes vectoriels dessinés à haute résolution."""
from PIL import Image, ImageDraw


def icone(nom):
    image = Image.new("RGBA", (128, 128))
    d = ImageDraw.Draw(image)
    if nom == "lock":
        d.rounded_rectangle((1,1,126,126), 32, fill="#7448EA")
        d.arc((39,21,89,82), 180, 360, fill="white", width=9)
        d.rounded_rectangle((26,49,102,105), 12, fill="white")
        d.ellipse((56,63,72,79), fill="#7448EA")
        d.line((64,71,64,88), fill="#7448EA", width=8)
    elif nom == "copy":
        for x,y in [(15,10),(40,35)]:
            d.rounded_rectangle((x,y,x+68,y+81), 10, outline="white", width=9)
    else:
        d.ellipse((6,26,122,102), outline="white", width=9)
        d.ellipse((46,46,82,82), fill="white")
    return image


if __name__ == "__main__":
    icone("lock").save("PasswordLab.ico")

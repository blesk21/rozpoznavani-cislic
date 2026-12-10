
import tkinter as tk
from PIL import Image, ImageDraw, ImageOps
import numpy as np
from tkinter import messagebox


class DrawApp:
    def __init__(self, model):
        self.model = model

        self.root = tk.Tk()
        self.root.title("Nakresli číslici")

        self.canvas = tk.Canvas(
            self.root,
            width=280,
            height=280,
            bg='white'
        )
        self.canvas.pack()

        self.button_predict = tk.Button(
            self.root,
            text="Předpovědět",
            command=self.predict
        )
        self.button_predict.pack()

        self.button_clear = tk.Button(
            self.root,
            text="Smazat",
            command=self.clear
        )
        self.button_clear.pack()

        self.canvas.bind('<B1-Motion>', self.paint)

        self.image = Image.new("L", (280, 280), 'white')
        self.draw = ImageDraw.Draw(self.image)

        self.root.mainloop()

    def paint(self, event):
        x1, y1 = (event.x - 8), (event.y - 8)
        x2, y2 = (event.x + 8), (event.y + 8)

        self.canvas.create_oval(
            x1, y1, x2, y2,
            fill='black',
            width=8
        )

        self.draw.ellipse(
            [x1, y1, x2, y2],
            fill='black'
        )

    def clear(self):
        self.canvas.delete("all")
        self.draw.rectangle(
            [0, 0, 280, 280],
            fill='white'
        )

    def predict(self):
        # Převod na černé pozadí a bílou číslici
        small = ImageOps.invert(self.image)

        # Najdeme oblast, kde je nakreslená číslice
        bbox = small.getbbox()

        if bbox is None:
            messagebox.showwarning(
                "Upozornění",
                "Nejdříve nakresli číslici."
            )
            return

        # Oříznutí prázdných okrajů
        small = small.crop(bbox)

        # Zachování poměru stran a zmenšení na maximálně 20x20
        small.thumbnail((20, 20), Image.Resampling.LANCZOS)

        # Vytvoření nového obrázku 28x28
        new_image = Image.new("L", (28, 28), 0)

        # Vycentrování číslice
        x = (28 - small.width) // 2
        y = (28 - small.height) // 2

        new_image.paste(small, (x, y))

        # Uložení obrázku pro kontrolu
        new_image.save("debug_vstup.png")

        # Převod na numpy array
        image_array = np.array(new_image).astype("float32") / 255
        image_array = image_array.reshape(1, 28, 28, 1)

        # Rozpoznání číslice
        prediction = self.model.predict(image_array, verbose=0)[0]

        # Výběr tří nejpravděpodobnějších výsledků
        top3 = np.argsort(prediction)[-3:][::-1]

        number = int(top3[0])

        vysledek = f"Rozpoznaná číslice: {number}\n\n"
        vysledek += "Pravděpodobnosti:\n"

        for digit in top3:
            procenta = prediction[digit] * 100
            vysledek += f"{digit}: {procenta:.2f} %\n"

        print(vysledek)

        messagebox.showinfo("Výsledek", vysledek)
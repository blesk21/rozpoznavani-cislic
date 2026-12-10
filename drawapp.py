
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
        # Zmenšení obrázku
        small = self.image.resize((28, 28))

        # Inverze barev
        small = ImageOps.invert(small)

        # Uložení obrázku pro kontrolu
        small.save("debug_vstup.png")

        # Převod na numpy array
        small = np.array(small).astype("float32") / 255

        # Úprava rozměrů pro neuronovou síť
        small = small.reshape(1, 28, 28, 1)

        # Predikce
        prediction = self.model.predict(small, verbose=0)[0]

        # Tři nejpravděpodobnější výsledky
        top3 = np.argsort(prediction)[-3:][::-1]

        number = int(top3[0])

        vysledek = f"Předpovězená číslice: {number}\n\n"
        vysledek += "Další možnosti:\n"

        for digit in top3:
            procenta = prediction[digit] * 100
            vysledek += f"{digit}: {procenta:.2f} %\n"

        print(vysledek)

        messagebox.showinfo("Výsledek", vysledek)

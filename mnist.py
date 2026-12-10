
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.datasets import mnist
from tensorflow.keras.utils import to_categorical
from drawapp import DrawApp


def main():

    # Načtení dat
    (X_train, y_train), (X_test, y_test) = mnist.load_data()

    # Úprava tvaru obrázků a normalizace
    X_train = X_train.reshape((-1, 28, 28, 1)).astype("float32") / 255
    X_test = X_test.reshape((-1, 28, 28, 1)).astype("float32") / 255

    # One-hot encoding výstupů
    y_train = to_categorical(y_train, 10)
    y_test = to_categorical(y_test, 10)

    # Architektura neuronové sítě
    model = models.Sequential([

        # Konvoluční vrstva
        layers.Conv2D(
            32, (3, 3),
            activation='relu',
            input_shape=(28, 28, 1)
        ),

        # MaxPooling
        layers.MaxPooling2D((2, 2)),

        # Druhá konvoluční vrstva
        layers.Conv2D(64, (3, 3), activation='relu'),

        # Druhý MaxPooling
        layers.MaxPooling2D((2, 2)),

        # Převod na jednorozměrná data
        layers.Flatten(),

        # Plně propojená vrstva
        layers.Dense(64, activation='relu'),

        # Výstupní vrstva - číslice 0 až 9
        layers.Dense(10, activation='softmax')
    ])

    # Kompilace modelu
    model.compile(
        optimizer='adam',
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )

    # Trénování
    model.fit(
        X_train,
        y_train,
        epochs=5,
        batch_size=64,
        validation_split=0.1
    )

    # Vyhodnocení
    test_loss, test_acc = model.evaluate(X_test, y_test)

    print(f"Testovací přesnost: {test_acc:.4f}")

    # Spuštění aplikace pro kreslení
    DrawApp(model)


if __name__ == "__main__":
    main()
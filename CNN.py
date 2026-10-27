import pickle

import matplotlib.pyplot as plt
import numpy as np
from sklearn.model_selection import train_test_split
from tensorflow.keras import initializers  # pyright: ignore[reportMissingModuleSource]
from tensorflow.keras.layers import Conv2D, Dense, Flatten  # pyright: ignore[reportMissingModuleSource]
from tensorflow.keras.models import Sequential  # pyright: ignore[reportMissingModuleSource]


class Util:
    """A class for Controller-related utilities."""

    @staticmethod
    def save_dictionary(dictionary, name):  # 0
        """Save the dictionary as a .pkl file."""
        with open(name, "wb") as f:
            pickle.dump(dictionary, f)

    @staticmethod
    def load_dictionary(path):  # 0
        """Read and load a dictionary saved in a .pkl file."""
        with open(path, "rb") as f:
            dictionary = pickle.load(f)

        return dictionary


# Summon the dictionary
dictionary = Util.load_dictionary("Dict((1,1),(1,1))(5M)")

# Write down the data into x (keys) and y (scores)
x = []
y = []
for key, (score, appearances) in dictionary.items():
    x.append(key)
    y.append(score)
print(len(y))

x = np.array(x)
y = np.array(y)

x = x.reshape(-1, 7, 7, 1)

X_train, X_test, y_train, y_test = train_test_split(
    x, y, test_size=0.2, random_state=42
)

filters = np.random.randn(3, 3, 1, 32)
custom_initializer = initializers.Constant(filters)

model = Sequential()
model.add(
    Conv2D(
        32,
        kernel_size=(3, 3),
        activation="swish",
        input_shape=(7, 7, 1),
        kernel_initializer=custom_initializer,
    )
)
model.add(Flatten())
model.add(Dense(64, activation="gelu"))
model.add(Dense(64, activation="gelu"))
model.add(Dense(1, activation="tanh"))
model.compile(optimizer="adam", loss="mean_squared_error", metrics=["mse"])
history = model.fit(X_train, y_train, validation_split=0.3, epochs=30, batch_size=64)

model.save("CNN_Model(random-filters).keras")

# Plot training & validation loss values
plt.plot(history.history["loss"], label="Training Loss")
plt.plot(history.history["val_loss"], label="Validation Loss")
plt.title("Model Loss Over Epochs")
plt.ylabel("Loss")
plt.xlabel("Epoch")
plt.legend()
plt.grid(True)
plt.show()

# Save the figure
plt.savefig(
    "cnn_loss_plot(random-filters).png"
)  # You can change the filename and format if needed
plt.show()

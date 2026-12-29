import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
from tensorflow.keras.layers import Dense
from pathlib import Path


# Get Project Folder
folder = Path(__file__).parent

# Load Dataset
X = np.load(folder / "X.npy")[:1000]
y = np.load(folder / "y.npy")[:1000].reshape(-1, 1)

print("Shape of X:", X.shape)
print("Shape of y:", y.shape)


# Sigmoid Activation Function
def sigmoid(z):

    return 1 / (1 + np.exp(-z))


# ==================================
# Exercise 1: TensorFlow Model
# ==================================

model = tf.keras.Sequential([
    tf.keras.Input(shape=(400,)),
    Dense(25, activation="sigmoid"),
    Dense(15, activation="sigmoid"),
    Dense(1, activation="sigmoid")
])

model.summary()


# Compile Model
model.compile(
    loss="binary_crossentropy",
    optimizer=tf.keras.optimizers.Adam(0.001),
    metrics=["accuracy"]
)


# Train Model
model.fit(X, y, epochs=20)


# Get Weights and Biases
W1, b1 = model.layers[0].get_weights()
W2, b2 = model.layers[1].get_weights()
W3, b3 = model.layers[2].get_weights()


# Save New Weights
np.savez(
    folder / "new_weights.npz",
    W1=W1, b1=b1,
    W2=W2, b2=b2,
    W3=W3, b3=b3
)


# ==================================
# Exercise 2: NumPy Model
# ==================================

def my_dense(a_in, W, b):

    a_out = np.zeros(len(b))

    for j in range(len(b)):

        z = b[j]

        for i in range(len(a_in)):

            z = z + a_in[i] * W[i][j]

        a_out[j] = sigmoid(z)

    return a_out


# Connect Three Neural Network Layers
def my_sequential(image):

    a1 = my_dense(image, W1, b1)

    a2 = my_dense(a1, W2, b2)

    a3 = my_dense(a2, W3, b3)

    return a3[0]


# ==================================
# Exercise 3: Vectorized NumPy Model
# ==================================

def my_dense_v(A, W, b):

    Z = np.matmul(A, W) + b

    return sigmoid(Z)


A1 = my_dense_v(X, W1, b1)
A2 = my_dense_v(A1, W2, b2)
A3 = my_dense_v(A2, W3, b3)


# Probability to Digit
def predict_digit(probability):

    if probability >= 0.5:

        return 1

    else:

        return 0


# ==================================
# Prediction Results
# ==================================

tf_predictions = model.predict(X, verbose=0)

for index in [0, 500, 142]:

    probability = my_sequential(X[index])

    print("\nImage Number:", index)

    print("Actual Digit:", y[index][0])

    print("TensorFlow Prediction:",
          predict_digit(tf_predictions[index][0]))

    print("NumPy Prediction:",
          predict_digit(probability))

    print("Batch Prediction:",
          predict_digit(A3[index][0]))

    print("Probability:", round(float(probability), 5))


# ==================================
# Calculate Accuracy
# ==================================

correct = 0

for i in range(len(X)):

    digit = predict_digit(A3[i][0])

    if digit == y[i][0]:

        correct = correct + 1


accuracy = (correct / len(X)) * 100

print("\nCorrect Predictions:", correct)
print("Total Images:", len(X))
print("Training Accuracy:", accuracy, "%")


# ==================================
# Graphical Output
# ==================================

fig, axes = plt.subplots(8, 8, figsize=(10, 10))

for ax in axes.flat:

    index = np.random.randint(len(X))

    image = X[index].reshape(20, 20).T

    actual = y[index][0]

    predicted = predict_digit(A3[index][0])

    ax.imshow(image, cmap="gray")

    ax.set_title(f"{actual}, {predicted}")

    ax.axis("off")


plt.suptitle("Handwritten Digit Recognition")

plt.tight_layout()

plt.savefig(folder / "predictions.png")

plt.show()
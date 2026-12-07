"""Fresh Keras optimizers for the two stages of a transfer-learning trial."""

from tensorflow import keras

OPTIMIZERS = {
    "adam": keras.optimizers.Adam,
    "adamw": keras.optimizers.AdamW,
    "sgd": keras.optimizers.SGD,
    "rmsprop": keras.optimizers.RMSprop,
    "adagrad": keras.optimizers.Adagrad,
    "adadelta": keras.optimizers.Adadelta,
    "adamax": keras.optimizers.Adamax,
    "nadam": keras.optimizers.Nadam,
}


def make_optimizer(name: str, learning_rate: float) -> keras.optimizers.Optimizer:
    """Create a new optimizer so stages and runs never share optimizer state."""
    if name == "sgd":
        return OPTIMIZERS[name](learning_rate=learning_rate, momentum=0.9)
    return OPTIMIZERS[name](learning_rate=learning_rate)

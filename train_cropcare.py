"""Train a separate CropCare MobileNetV2 experiment from prepared image splits."""

import argparse
import json
from pathlib import Path

from tensorflow import keras

from training_optimizers import OPTIMIZERS, make_optimizer

ROOT = Path(__file__).resolve().parent
CLASS_MAP = ROOT / "expanded_training_output_v2" / "class_names.json"
IMAGE_SIZE = (160, 160)


def build_classifier(class_count, *, weights="imagenet"):
    """Build a raw-RGB classifier with the demo's input and preprocessing contract."""
    layers = keras.layers
    backbone = keras.applications.MobileNetV2(
        input_shape=(*IMAGE_SIZE, 3), include_top=False, weights=weights
    )
    backbone.trainable = False
    inputs = layers.Input((*IMAGE_SIZE, 3))
    augmentation = keras.Sequential([
        layers.RandomFlip("horizontal"),
        layers.RandomRotation(0.1),
        layers.RandomZoom(0.1),
    ], name="augmentation")
    scaled = layers.Rescaling(1 / 127.5, offset=-1)(augmentation(inputs))
    # Keep pretrained batch normalization statistics stable during fine-tuning.
    features = backbone(scaled, training=False)
    pooled = layers.GlobalAveragePooling2D()(features)
    dropped = layers.Dropout(0.3)(pooled)
    outputs = layers.Dense(class_count, activation="softmax")(dropped)
    return keras.Model(inputs, outputs, name="cropcare_mobilenetv2"), backbone


def enable_fine_tuning(backbone):
    """Train the tail of the feature extractor, keeping batch normalization frozen."""
    backbone.trainable = True
    for layer in backbone.layers:
        layer.trainable = False
    for layer in backbone.layers[-30:]:
        if not isinstance(layer, keras.layers.BatchNormalization):
            layer.trainable = True


def compile_classifier(model, optimizer, rate):
    """Compile with a fresh optimizer for the current set of trainable weights."""
    model.compile(
        optimizer=make_optimizer(optimizer, rate),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )


def load_split(path, classes, batch_size, *, shuffle, seed):
    """Load one explicit image split in the deployed classifier's label order."""
    folders = {entry.name for entry in path.iterdir() if entry.is_dir()}
    if folders != set(classes):
        missing = sorted(set(classes) - folders)
        extra = sorted(folders - set(classes))
        raise ValueError(f"{path}: missing class folders {missing}; unexpected folders {extra}")
    return keras.utils.image_dataset_from_directory(
        path, class_names=classes, image_size=IMAGE_SIZE,
        batch_size=batch_size, shuffle=shuffle, seed=seed,
    )


def train(args):
    """Run head training and fine-tuning, writing the best checkpoint and run metadata."""
    train_dir, val_dir = args.train_dir.resolve(), args.val_dir.resolve()
    if train_dir == val_dir or train_dir in val_dir.parents or val_dir in train_dir.parents:
        raise ValueError("Training and validation must be separate, non-nested directories.")
    output = args.output.resolve()
    if any(split in output.parents or output == split for split in (train_dir, val_dir)):
        raise ValueError("Put experiment output outside both image splits.")
    if output.exists():
        raise ValueError(f"Choose a new output directory: {output}")

    keras.utils.set_random_seed(args.seed)
    classes = json.loads(CLASS_MAP.read_text(encoding="utf-8"))
    training = load_split(train_dir, classes, args.batch_size, shuffle=True, seed=args.seed)
    validation = load_split(val_dir, classes, args.batch_size, shuffle=False, seed=args.seed)
    model, backbone = build_classifier(len(classes))
    output.mkdir(parents=True, exist_ok=False)
    (output / "class_names.json").write_text(json.dumps(classes, indent=2) + "\n", encoding="utf-8")
    checkpoint = keras.callbacks.ModelCheckpoint(
        output / "best.keras", monitor="val_loss", mode="min", save_best_only=True
    )

    def fit(epochs):
        return model.fit(training, validation_data=validation, epochs=epochs, callbacks=[
            checkpoint,
            keras.callbacks.EarlyStopping(monitor="val_loss", patience=3, mode="min"),
        ]).history

    compile_classifier(model, args.optimizer, args.head_rate)
    head_history = fit(args.head_epochs)
    # Start fine-tuning from the best frozen-backbone checkpoint.
    head_best = keras.models.load_model(output / "best.keras", compile=False)
    model.set_weights(head_best.get_weights())
    enable_fine_tuning(backbone)
    compile_classifier(model, args.optimizer, args.fine_rate)
    fine_history = fit(args.fine_epochs)
    best = keras.models.load_model(output / "best.keras", compile=False)
    compile_classifier(best, args.optimizer, args.fine_rate)
    evaluation = best.evaluate(validation, return_dict=True)
    report = {
        "optimizer": args.optimizer,
        "head_learning_rate": args.head_rate,
        "fine_tuning_learning_rate": args.fine_rate,
        "batch_size": args.batch_size,
        "seed": args.seed,
        "input_size": IMAGE_SIZE,
        "training_images": len(training.file_paths),
        "validation_images": len(validation.file_paths),
        "head_history": head_history,
        "fine_tuning_history": fine_history,
        "best_validation_metrics": evaluation,
    }
    (output / "metrics.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def positive_int(raw):
    value = int(raw)
    if value < 1:
        raise argparse.ArgumentTypeError("Use an integer greater than zero.")
    return value


def learning_rate(raw):
    value = float(raw)
    if not 0 < value < float("inf"):
        raise argparse.ArgumentTypeError("Use a finite positive learning rate.")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-dir", type=Path, required=True)
    parser.add_argument("--val-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="A new experiment directory")
    parser.add_argument("--optimizer", choices=OPTIMIZERS, default="adam")
    parser.add_argument("--head-rate", type=learning_rate, default=1e-3)
    parser.add_argument("--fine-rate", type=learning_rate, default=1e-5)
    parser.add_argument("--head-epochs", type=positive_int, default=10)
    parser.add_argument("--fine-epochs", type=positive_int, default=10)
    parser.add_argument("--batch-size", type=positive_int, default=32)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    try:
        train(args)
    except (FileNotFoundError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

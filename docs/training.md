# MobileNetV2 training experiments

The experiment runner reuses ImageNet features and trains a 33-class head at 160 × 160. It then fine-tunes trainable layers in the last 30 backbone layers while keeping batch normalization frozen. Early stopping and best-checkpoint selection use validation loss.

Prepare separate training and validation directories with one folder per class. Folder names must match the [active class map](../expanded_training_output_v2/class_names.json). Split the original images before augmenting and keep duplicates together. Reserve an independent test split for final evaluation.

```bash
python train_cropcare.py --train-dir data/train --val-dir data/validation --output training_runs/adam --optimizer adam
```

Choose `adam`, `adamw`, `sgd` (momentum 0.9), `rmsprop`, `adagrad`, `adadelta`, `adamax`, or `nadam`. Each trial uses a fresh optimizer at each stage and writes `best.keras`, `class_names.json`, and `metrics.json` to a new directory. The metrics file records settings, split sizes, per-stage histories and validation metrics. ImageNet initialization can download weights on the first run.

Start with the same split, seed, batch size and epoch budget across trials. The default learning rates are `0.001` for the head and `0.00001` for fine-tuning. Use `--head-rate` and `--fine-rate` to tune rates with a comparable search budget per optimizer. Compare validation loss and accuracy, then evaluate finalists on the independent test split. The optimizer options have synthetic update checks. Full-dataset benchmarks are pending.

[Keras optimizers](https://keras.io/api/optimizers/) · [Keras transfer learning](https://keras.io/guides/transfer_learning/)

"""Check optimizer updates and the compatibility of the experimental classifier."""

import unittest

import numpy as np
from tensorflow import keras

from train_cropcare import IMAGE_SIZE, build_classifier, compile_classifier, enable_fine_tuning
from training_optimizers import OPTIMIZERS, make_optimizer


class TrainingTests(unittest.TestCase):
    def test_all_eight_optimizers_update_weights(self):
        self.assertEqual(len(OPTIMIZERS), 8)
        for name in OPTIMIZERS:
            with self.subTest(optimizer=name):
                model = keras.Sequential([
                    keras.layers.Input((2,)),
                    keras.layers.Dense(2, activation="softmax", kernel_initializer="zeros"),
                ])
                compile_classifier(model, name, 1e-3)
                before = model.get_weights()[0].copy()
                loss, _ = model.train_on_batch(np.ones((2, 2)), np.zeros(2, dtype=int))
                self.assertTrue(np.isfinite(loss))
                self.assertFalse(np.array_equal(before, model.get_weights()[0]))
                self.assertEqual(int(model.optimizer.iterations.numpy()), 1)
                self.assertEqual(int(make_optimizer(name, 1e-5).iterations.numpy()), 0)

    def test_mobilenet_fine_tuning_preserves_input_and_class_shapes(self):
        model, backbone = build_classifier(33, weights=None)
        self.assertEqual(model.input_shape, (None, *IMAGE_SIZE, 3))
        self.assertEqual(model.output_shape, (None, 33))
        self.assertFalse(backbone.trainable)
        enable_fine_tuning(backbone)
        self.assertTrue(backbone.trainable)
        self.assertFalse(any(layer.trainable for layer in backbone.layers[:-30]))
        self.assertTrue(any(layer.trainable_weights for layer in backbone.layers[-30:]))
        self.assertFalse(any(
            layer.trainable for layer in backbone.layers
            if isinstance(layer, keras.layers.BatchNormalization)
        ))
        scores = model(np.zeros((1, *IMAGE_SIZE, 3), dtype=np.float32), training=False).numpy()
        np.testing.assert_allclose(scores.sum(axis=1), 1, atol=1e-6)

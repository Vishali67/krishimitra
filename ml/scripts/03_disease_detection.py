import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import shutil

import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import (GlobalAveragePooling2D, Dense,
                                     Dropout, BatchNormalization)
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import (EarlyStopping, ModelCheckpoint,
                                        ReduceLROnPlateau)
from tensorflow.keras.preprocessing.image import ImageDataGenerator

print(f"TensorFlow: {tf.__version__}")
print(f"GPU: {tf.config.list_physical_devices('GPU')}")

# ── Paths ────────────────────────────────────────────
BASE_DATASET = Path("ml/datasets")
MODELS_DIR   = Path("ml/trained_models")
MODELS_DIR.mkdir(exist_ok=True)

# Find the train folder
TRAIN_DIR = None
for candidate in [
    BASE_DATASET / "New Plant Diseases Dataset(Augmented)" / "train",
    BASE_DATASET / "New Plant Diseases Dataset(Augmented)" / "New Plant Diseases Dataset(Augmented)" / "train",
    BASE_DATASET / "train",
]:
    if candidate.exists():
        TRAIN_DIR = candidate
        break

assert TRAIN_DIR is not None, f"Could not find train/ folder in {BASE_DATASET}"
print(f"Train dir: {TRAIN_DIR}")

# ── Create validation split ───────────────────────────
VALID_DIR   = BASE_DATASET / "plant_disease_valid"
SPLIT_RATIO = 0.15

if not VALID_DIR.exists():
    print("\nCreating 85/15 train/valid split...")
    VALID_DIR.mkdir(exist_ok=True)
    classes = sorted([d for d in os.listdir(TRAIN_DIR)
                      if os.path.isdir(TRAIN_DIR / d)])

    for cls in classes:
        src = TRAIN_DIR / cls
        dst = VALID_DIR / cls
        dst.mkdir(exist_ok=True)

        images = [f for f in os.listdir(src)
                  if f.lower().endswith(('.jpg','.jpeg','.png'))]
        np.random.seed(42)
        np.random.shuffle(images)

        n_valid = max(1, int(len(images) * SPLIT_RATIO))
        for img in images[:n_valid]:
            shutil.copy(src / img, dst / img)

    train_count = sum(len(list(Path(TRAIN_DIR/c).iterdir()))
                      for c in os.listdir(TRAIN_DIR)
                      if os.path.isdir(TRAIN_DIR/c))
    valid_count = sum(len(list(Path(VALID_DIR/c).iterdir()))
                      for c in os.listdir(VALID_DIR)
                      if os.path.isdir(VALID_DIR/c))
    print(f"Train images: {train_count:,}")
    print(f"Valid images: {valid_count:,}")
else:
    print("Validation split already exists, skipping")

# ── Data generators ───────────────────────────────────
IMG_SIZE   = 160    # smaller than 224 — faster on CPU
BATCH_SIZE = 16     # smaller batch — less RAM usage

train_gen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=15,
    width_shift_range=0.1,
    height_shift_range=0.1,
    horizontal_flip=True,
    zoom_range=0.1,
)
valid_gen = ImageDataGenerator(rescale=1./255)

train_data = train_gen.flow_from_directory(
    str(TRAIN_DIR),
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=True
)
valid_data = valid_gen.flow_from_directory(
    str(VALID_DIR),
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=False
)

NUM_CLASSES = len(train_data.class_indices)
print(f"\nClasses: {NUM_CLASSES}")
print(f"Train batches: {len(train_data)}")
print(f"Valid batches: {len(valid_data)}")

# ── Build model ───────────────────────────────────────
print("\nBuilding MobileNetV2 model...")
base_model = MobileNetV2(
    input_shape=(IMG_SIZE, IMG_SIZE, 3),
    include_top=False,
    weights='imagenet'
)
base_model.trainable = False

x      = base_model.output
x      = GlobalAveragePooling2D()(x)
x      = BatchNormalization()(x)
x      = Dense(256, activation='relu')(x)
x      = Dropout(0.3)(x)
output = Dense(NUM_CLASSES, activation='softmax')(x)

model = Model(inputs=base_model.input, outputs=output)
model.compile(
    optimizer=Adam(learning_rate=1e-3),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

trainable = sum([tf.size(w).numpy() for w in model.trainable_weights])
print(f"Trainable params: {trainable:,}")

# ── Callbacks ─────────────────────────────────────────
SAVE_PATH = str(MODELS_DIR / "disease_model.h5")

callbacks = [
    EarlyStopping(monitor='val_accuracy', patience=4,
                  restore_best_weights=True, verbose=1),
    ModelCheckpoint(SAVE_PATH, monitor='val_accuracy',
                    save_best_only=True, verbose=1),
    ReduceLROnPlateau(monitor='val_loss', factor=0.5,
                      patience=2, min_lr=1e-7, verbose=1)
]

# ── Phase 1 — train head only ─────────────────────────
print("\n── Phase 1: Training head (base frozen) ──")
history1 = model.fit(
    train_data,
    epochs=8,
    validation_data=valid_data,
    callbacks=callbacks,
    verbose=1
)
p1_best = max(history1.history['val_accuracy'])
print(f"Phase 1 best val accuracy: {p1_best:.4f}")

# ── Phase 2 — fine-tune top layers ────────────────────
print("\n── Phase 2: Fine-tuning top 30 layers ──")
base_model.trainable = True
for layer in base_model.layers[:-30]:
    layer.trainable = False

model.compile(
    optimizer=Adam(learning_rate=1e-4),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

history2 = model.fit(
    train_data,
    epochs=7,
    validation_data=valid_data,
    callbacks=callbacks,
    verbose=1
)
p2_best = max(history2.history['val_accuracy'])
print(f"Phase 2 best val accuracy: {p2_best:.4f}")

# ── Plot training history ─────────────────────────────
acc  = history1.history['accuracy']     + history2.history['accuracy']
val  = history1.history['val_accuracy'] + history2.history['val_accuracy']
epochs_range = range(1, len(acc) + 1)

plt.figure(figsize=(10, 4))
plt.plot(epochs_range, acc, label='Train accuracy')
plt.plot(epochs_range, val, label='Val accuracy')
plt.axvline(x=len(history1.history['accuracy']),
            color='gray', linestyle='--', label='Fine-tune start')
plt.title('Disease model — accuracy over epochs')
plt.xlabel('Epoch')
plt.ylabel('Accuracy')
plt.legend()
plt.tight_layout()
plt.savefig(str(MODELS_DIR / "disease_training_plot.png"), dpi=100)
print("Training plot saved")

# ── Save class indices ────────────────────────────────
idx_to_class = {v: k for k, v in train_data.class_indices.items()}
with open(MODELS_DIR / "disease_classes.json", "w") as f:
    json.dump(idx_to_class, f, indent=2)

print(f"\nSaved {len(idx_to_class)} class labels to disease_classes.json")

# ── Verify saved model ────────────────────────────────
print("\nVerifying saved model...")
loaded = tf.keras.models.load_model(SAVE_PATH)

sample_batch, sample_labels = next(iter(valid_data))
preds       = loaded.predict(sample_batch[:4], verbose=0)
pred_classes = [idx_to_class[np.argmax(p)] for p in preds]
true_classes = [idx_to_class[np.argmax(l)] for l in sample_labels[:4]]

print("\nSample predictions:")
for true, pred, prob in zip(true_classes, pred_classes, preds):
    confidence = np.max(prob) * 100
    match = "✓" if true == pred else "✗"
    print(f"  {match} True: {true:<40} Pred: {pred:<40} ({confidence:.1f}%)")

print(f"\nFinal best accuracy: {max(p1_best, p2_best):.4f}")
print("Disease model saved and verified")
print(f"\nFiles in {MODELS_DIR}:")
for f in sorted(MODELS_DIR.iterdir()):
    print(f"  {f.name:<45} {f.stat().st_size/1024:.1f} KB")
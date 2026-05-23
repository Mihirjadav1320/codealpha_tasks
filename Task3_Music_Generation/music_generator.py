# ===== PART 1: IMPORTS =====
import glob
import numpy as np
from music21 import converter, instrument, note, chord, stream
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.utils import to_categorical

print("✅ Libraries imported!")

# ===== PART 2: NOTES EXTRACT KARO =====
def get_notes():
    notes = []
    files = glob.glob("midi_songs/*.mid")
    print(f"Found {len(files)} MIDI files...")
    
    for file in files:
        try:
            midi = converter.parse(file)
            print(f"Parsing: {file}")
            parts = instrument.partitionByInstrument(midi)
            notes_to_parse = parts.parts[0].recurse() if parts else midi.flat.notes

            for element in notes_to_parse:
                if isinstance(element, note.Note):
                    notes.append(str(element.pitch))
                elif isinstance(element, chord.Chord):
                    notes.append('.'.join(str(n) for n in element.normalOrder))
        except Exception as e:
            print(f"Skipping {file}: {e}")
            continue

    print(f"✅ Total notes extracted: {len(notes)}")
    return notes

notes = get_notes()

# ===== PART 3: SEQUENCES BANAO =====
def prepare_sequences(notes, n_vocab):
    sequence_length = 50
    pitchnames = sorted(set(notes))
    note_to_int = {n: i for i, n in enumerate(pitchnames)}

    X, y = [], []
    for i in range(len(notes) - sequence_length):
        seq_in = notes[i:i + sequence_length]
        seq_out = notes[i + sequence_length]
        X.append([note_to_int[n] for n in seq_in])
        y.append(note_to_int[seq_out])

    n_patterns = len(X)
    X = np.reshape(X, (n_patterns, sequence_length, 1))
    X = X / float(n_vocab)
    y = to_categorical(y, num_classes=n_vocab)
    return X, y, note_to_int

n_vocab = len(set(notes))
print(f"✅ Unique notes: {n_vocab}")
X, y, note_to_int = prepare_sequences(notes, n_vocab)
print(f"✅ Training sequences ready: {X.shape}")

# ===== PART 4: MODEL BANAO =====
def build_model(X, n_vocab):
    model = Sequential([
        LSTM(128, input_shape=(X.shape[1], X.shape[2]), return_sequences=True),
        Dropout(0.3),
        LSTM(128),
        Dropout(0.3),
        Dense(64, activation='relu'),
        Dense(n_vocab, activation='softmax')
    ])
    model.compile(loss='categorical_crossentropy', optimizer='adam')
    return model

model = build_model(X, n_vocab)
model.summary()
print("✅ Model ready!")

# ===== PART 5: MODEL TRAIN KARO =====
print("\n🎵 Training shuru ho raha hai... (thoda time lagega)")
model.fit(X, y, epochs=10, batch_size=64, verbose=1)
model.save("music_model.h5")
print("✅ Model saved!")

# ===== PART 6: MUSIC GENERATE KARO =====
def generate_music(model, notes, n_vocab, note_to_int, num_notes=100):
    import random
    pitchnames = sorted(set(notes))
    int_to_note = {i: n for i, n in enumerate(pitchnames)}

    start = random.randint(0, len(notes) - 51)
    pattern = [note_to_int[n] for n in notes[start:start + 50]]
    output_notes = []

    for _ in range(num_notes):
        inp = np.reshape(pattern, (1, len(pattern), 1)) / float(n_vocab)
        prediction = model.predict(inp, verbose=0)
        index = np.argmax(prediction)
        output_notes.append(int_to_note[index])
        pattern.append(index)
        pattern = pattern[1:]

    # MIDI file banao
    midi_stream = stream.Stream()
    for pattern in output_notes:
        if '.' in pattern:
            notes_in_chord = [note.Note(int(n)) for n in pattern.split('.')]
            new_chord = chord.Chord(notes_in_chord)
            midi_stream.append(new_chord)
        else:
            new_note = note.Note(pattern)
            midi_stream.append(new_note)

    midi_stream.write('midi', fp='generated_music.mid')
    print("✅ Music generated! File: generated_music.mid")

generate_music(model, notes, n_vocab, note_to_int)
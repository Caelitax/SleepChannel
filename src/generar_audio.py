import math, random, struct, sys, wave

RATE = 44100
SEG = 30
rng = random.Random(int(sys.argv[1]))

brown = low = amp = phase = step = 0.0
frames = bytearray()

for i in range(RATE * SEG):
    white = rng.uniform(-1, 1)
    brown = 0.98 * brown + 0.02 * white
    low += 0.3 * (white - low)

    if rng.random() < 40 / RATE:
        amp = rng.uniform(0.03, 0.2)
        step = 2 * math.pi * rng.uniform(1200, 4000) / RATE

    phase += step
    drop = amp * math.sin(phase)
    amp *= 0.99

    fade = min(1, i / (3 * RATE), (RATE * SEG - i) / (3 * RATE))
    s = (3 * brown + 0.18 * (white - low) + drop) * fade
    s = max(-1, min(1, s))
    frames += struct.pack("<h", int(s * 32767))

with wave.open("lluvia.wav", "wb") as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(RATE)
    f.writeframes(frames)

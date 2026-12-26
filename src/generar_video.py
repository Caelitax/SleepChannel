import random, sys

W, H, FRAMES = 1280, 720, 200
rng = random.Random(int(sys.argv[1]))

bg = bytearray()
for y in range(H):
    t = y / H
    bg += bytes((int(6 + 10*t), int(10 + 18*t), int(24 + 26*t))) * W

drops = [(rng.randrange(W), rng.randrange(H),
          rng.randint(8, 14), rng.randint(12, 34),
          rng.randint(25, 70)) for _ in range(260)]

for f in range(FRAMES):
    img = bytearray(bg)
    for x, y0, speed, size, light in drops:
        y = y0 + speed * H * f // FRAMES
        for j in range(size):
            p = (((y + j) % H) * W + x) * 3
            a = light * j // size
            img[p] = min(255, img[p] + a)
            img[p+1] = min(255, img[p+1] + a)
            img[p+2] = min(255, img[p+2] + a)
    sys.stdout.buffer.write(img)

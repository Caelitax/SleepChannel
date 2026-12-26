import math, random, re, struct, subprocess, wave
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 12
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
font = ImageFont.truetype(FONT, 40)
texto = open("historias/prueba.txt", encoding="utf-8").read()
frases = re.split(r"(?<=\.)\s+", texto.strip())

# Narración frase por frase, para sincronizar
audio, escenas, rate = bytearray(), [], 22050
rng = random.Random(1)
for i, frase in enumerate(frases):
    subprocess.run(["venv/bin/python", "-m", "piper", "-m",
        "es_MX-ald-medium", "-f", "frase.wav", "--", frase], check=True)
    with wave.open("frase.wav") as f:
        rate = f.getframerate()
        voz = f.readframes(f.getnframes())
    golpes = bytearray()
    if i == 3:
        for n in range(int(rate * 1.8)):
            t = (n / rate) % 0.6
            s = math.sin(440 * t) + rng.uniform(-.3, .3)
            golpes += struct.pack("<h", int(17000 * s * math.exp(-22 * t)))
    parte = voz + golpes + bytes(rate)
    escenas.append((len(audio) / 2 / rate, frase))
    audio += parte
total = len(audio) / 2 / rate

with wave.open("narracion.wav", "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate)
    f.writeframes(audio)

def caja(d, x, y, w, h, c):
    d.rectangle([x, y, x + w, y + h], fill=c, outline=(8, 8, 14), width=4)

def chico(d, x, y, camisa, t):
    caja(d, x + 15, y + 250, 50, 100, (35, 38, 60))
    caja(d, x + 75, y + 250, 50, 100, (35, 38, 60))
    caja(d, x, y + 120, 140, 140, camisa)
    caja(d, x + 10, y, 120, 115, (196, 150, 118))
    caja(d, x + 4, y - 14, 132, 40, (40, 24, 20))
    ojo = 4 if t % 3 < 0.15 else 22
    for ex in (38, 84):
        caja(d, x + ex, y + 48, 18, ojo, (240, 240, 240))
    caja(d, x + 52, y + 88, 36, 8, (90, 40, 40))

def cuadro(i, t, p):
    img = Image.new("RGB", (W, H), (24, 26, 48))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 540, W, H], fill=(38, 28, 30))
    caja(d, 90, 90, 220, 200, (20, 40, 80))
    caja(d, 220, 120, 50, 50, (220, 225, 200))
    if i == 1:
        caja(d, 440, 40, 400, 520, (15, 15, 20))
        caja(d, 470, 110, 340, 250, (45, 110, 90))
        for k, linea in enumerate(["3:00", "NO ABRAS", "LA PUERTA"]):
            d.text((640, 160 + 70 * k), linea, "white", font, "mm")
    elif i == 2:
        for x in (180, 720):
            caja(d, x, 420, 380, 150, (80, 45, 55))
            caja(d, x + 20, 360, 120, 100, (196, 150, 118))
            caja(d, x + 14, 350, 132, 36, (40, 24, 20))
        d.text((880, 290 - 20 * (t % 2)), "z z z", "white", font, "mm")
    else:
        s = 8 * math.sin(t * 60) if i == 3 and t % 0.6 < 0.2 else 0
        caja(d, 800 + s, 130, 260, 430, (6, 4, 8) if i == 4 else (105, 66, 40))
        if i == 4:
            for ex in (885, 955):
                d.rectangle([ex, 250, ex + 24, 268], fill=(255, 30, 30))
        else:
            caja(d, 830 + s, 340, 26, 26, (210, 180, 80))
        chico(d, 350, 220 + 3 * math.sin(t * 2), (60, 90, 130), t)
    z = 1 + 0.12 * p
    w, h = W / z, H / z
    img = img.crop((int((W - w) / 2), int((H - h) / 2),
                    int((W + w) / 2), int((H + h) / 2))).resize((W, H))
    return img

def subtitulo(img, frase):
    d = ImageDraw.Draw(img)
    lineas, actual = [], ""
    for palabra in frase.split():
        prueba = (actual + " " + palabra).strip()
        if d.textlength(prueba, font=font) > 1100:
            lineas.append(actual); actual = palabra
        else:
            actual = prueba
    lineas.append(actual)
    for k, linea in enumerate(lineas):
        d.text((640, 670 - 52 * (len(lineas) - 1 - k)), linea, "white",
               font, "mm", stroke_width=5, stroke_fill="black")

ff = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt",
    "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-i", "narracion.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p",
    "-af", "loudnorm=I=-18:TP=-2", "-ar", "44100", "-c:a", "aac",
    "-movflags", "+faststart", "terror.mp4"], stdin=subprocess.PIPE)
fines = [e[0] for e in escenas[1:]] + [total]
for n in range(math.ceil(total * FPS)):
    ahora = n / FPS
    i = sum(ahora >= fin for fin in fines[:-1])
    ini = escenas[i][0]
    img = cuadro(i, ahora - ini, (ahora - ini) / (fines[i] - ini))
    subtitulo(img, escenas[i][1])
    ff.stdin.write(img.tobytes())
ff.stdin.close()
if ff.wait():
    raise SystemExit("FFmpeg falló")

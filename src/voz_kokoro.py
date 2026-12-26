import soundfile as sf
from kokoro_onnx import Kokoro

texto = open("historias/prueba.txt", encoding="utf-8").read()
k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
audio, sr = k.create(texto, voice="em_alex",
                     speed=0.9, lang="es-419")
sf.write("voz.wav", audio, sr)

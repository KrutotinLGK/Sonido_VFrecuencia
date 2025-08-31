import tkinter as tk
from tkinter import ttk, PhotoImage
import numpy as np
import sounddevice as sd
import threading as td
import math

modo = "generar"
muestreo = 44100
frecuencia = 440
frecuentes = 440.0
reproduccion = False
fase = 0
nota_base = 440
tecla_pres = set()
duracion = 0.05
buffer_audio = np.zeros(1024)

semitonal = {
    'a': 0,
    's': 1,
    'd': 2,
    'f': 3,
    'g': 4,
    'h': 5,
    'j': 6,
    'k': 7,
    'l': 8,
    'q': 9,
    'w': 10,
    'e': 11,
    'r': 12,
    't': 13,
    'y': 14,
    'u': 15,
    'i': 16
}

notas = ["Do", "Do#", "Re", "Re#", "Mi", "Fa", "FA#", "Sol", "Sol#", "La", "La#", "Si"]

def cambio_modo():
    global modo, reproduccion
    if modo == "generar":
        modo = "captar"
        desli.pack_forget()
        marc_botones.pack_forget()
        etic_nota.pack(pady=10)
        btn_modo.config(text="Generacion")
        reproduccion = True
        ventana.after(50, actualizar)
    else:
        modo = "generar"
        reproduccion = False
        desli.pack(pady=10)
        marc_botones.pack(pady=10)
        etic_nota.pack_forget()
        btn_modo.config(text="Captacion")

def generar_sonido_tono(frec, fr):
    global fase
    t = (np.arange(fr) + fase) / muestreo
    onda = 0.5 * np.sin(2 * np.pi * frec * t)
    fase += fr
    return onda

def audio_callback(outdata, fr, time, status):
    onda = generar_sonido_tono(frecuencia, fr)
    outdata[:] = onda.reshape(-1, 1)

def stream_audio():
    with sd.OutputStream(channels=1, samplerate=muestreo, callback=audio_callback):
        while reproduccion and modo == "generar":
            etic_frec.config(text=f"Frecuencia: {frecuencia:.2f} Hz")
            dibujar_onda(frecuencia)
            ventana.update_idletasks()

def iniciar_sonido():
    global reproduccion
    if not reproduccion and modo == "generar":
        reproduccion = True
        td.Thread(target=stream_audio, daemon=True).start()

def detener_sonido():
    global reproduccion
    reproduccion = False
    sd.stop()

def cambiar_frecuencia(val):
    global frecuencia, nota_base
    nota_base = float(val)
    if not tecla_pres and reproduccion:
        frecuencia = nota_base

def tecla_presionada(event):
    global frecuencia
    tecla = event.keysym.lower()
    if modo == "generar" and tecla in semitonal:
        if not reproduccion:
            iniciar_sonido()
        tecla_pres.add(tecla)
        semitonos = semitonal[tecla]
        frecuencia = nota_base * (2 ** (semitonos / 12))

def tecla_soltada(event):
    global frecuencia
    tecla = event.keysym.lower()
    if tecla in tecla_pres:
        tecla_pres.remove(tecla)
    if tecla_pres:
        ultima = list(tecla_pres)[-1]
        frecuencia = nota_base * (2 ** (semitonal(ultima) / 12))
    else:
        detener_sonido()

def dibujar_onda(frc):
    canvas.delete("wave")
    ancho = 800
    alto = 200
    t = np.linspace(0, 1, ancho)
    onda = np.sin(2 * np.pi * frc * t)
    puntos = []
    for x in range(ancho):
        y = alto / 2 - onda[x] * (alto / 2 - 10)
        puntos.append((x, y))
    for i in range(len(puntos) - 1):
        canvas.create_line(
                           puntos[i][0],
                           puntos[i][1],
                           puntos[i+1][0],
                           puntos[i+1][1],
                           fill="cyan",
                           tags="wave"
                           )
        
def input_callback(indata, frame, time, status):
    global buffer_audio
    buffer_audio = indata[:, 0].copy()

def frecuencia_nota(freq):
    if freq <= 0:
        return None
    n = 12 * math.log2(freq / frecuentes)
    notas_idex = int(round(n)) % 12
    octava = 4 + ((int(round(n)) + 9) // 12)
    return f"{notas[notas_idex]}{octava}"

def deteccion_frecuencia(datos, mstr):
    N = len(datos)
    espectro = np.fft.fft(datos)
    frecuencias = np.fft.fftfreq(N, 1/mstr)
    idx = np.argmax(np.abs(espectro[:N//2]))
    return abs(frecuencias[idx])

def actualizar():
    if modo == "captar" and reproduccion:
        datos = buffer_audio
        freq = deteccion_frecuencia(datos, muestreo)
        nota = frecuencia_nota(freq)
        if nota:
            etic_nota.config(text=f"{nota}\n{freq:.2f} Hz")

        canvas.delete("wave")
        w = 800
        h = 200
        escala_x = w / len(datos)
        escala_y = h / 2
        puntos = []
        for i, valor in enumerate(datos):
            x = i * escala_x
            y = h/2 - valor * escala_y
            puntos.append((x, y))
        for i in range(len(puntos) - 1):
            canvas.create_line(
                               puntos[i][0],
                               puntos[i][1],
                               puntos[i+1][0],
                               puntos[i+1][1],
                               fill="cyan",
                               tags="wave"
                               )
        ventana.after(50, actualizar)

stream = sd.InputStream(channels=1, samplerate=muestreo, blocksize=1024, callback=input_callback)
stream.start()

color_letras = "#F2F2F2"
color_botones = "#1E1E1E"
color_borde1 = "#2D2D2D"
color_borde2 = "#414141"
tamaño_borde = 3

ventana = tk.Tk()
ventana.title("Sonido FV")
ventana.configure(bg="#121212")
icono = PhotoImage(file="Icono//iconoSFV1.png")
ventana.iconphoto(True, icono)
ventana.geometry("900x500")



etic_nota = tk.Label(ventana, text="___", font=("Arial", 30), fg="cyan", bg=ventana["bg"])

etic_frec = tk.Label(ventana, text="Frecuencia: -- Hz", font=("Arial", 24),
                     bg=ventana["bg"], fg=color_letras)
etic_frec.pack(pady=10)

desli = tk.Scale(ventana, 
                 from_=100, 
                 to=1000, 
                 orient='horizontal', 
                 label="Aju ton (Hz)",
                 bg=color_botones,
                 highlightbackground=color_borde1,
                 highlightcolor=color_borde2,
                 highlightthickness=tamaño_borde,
                 fg=color_letras,
                 command=cambiar_frecuencia)
desli.set(frecuencia)
desli.pack(pady=10)

btn_modo = tk.Button(ventana,
                     text="Captación",
                     bg=color_botones,
                     highlightbackground=color_borde1,
                     highlightcolor=color_borde2,
                     highlightthickness=tamaño_borde,
                     fg=color_letras,
                     command=cambio_modo)
btn_modo.pack(pady=10)

marc_botones = tk.Frame(ventana, bg=ventana["bg"])
marc_botones.pack(pady=10)

canvas = tk.Canvas(ventana, width=800, height=200, bg="black")
canvas.pack(pady=10)

boton_inicio = tk.Button(marc_botones,
                        text="Iniciar",
                        bg=color_botones,
                        highlightbackground=color_borde1,
                        highlightcolor=color_borde2,
                        highlightthickness=tamaño_borde,
                        fg=color_letras,
                        command=iniciar_sonido
                        )

boton_detener = tk.Button(marc_botones,
                          text="Detener",
                          bg=color_botones,
                          highlightbackground=color_borde1,
                          highlightcolor=color_borde2,
                          highlightthickness=tamaño_borde,
                          fg=color_letras,
                          command=detener_sonido
                          )

boton_inicio.pack(side=tk.LEFT, padx=80)
boton_detener.pack(side=tk.LEFT, padx=80)

ventana.bind("<KeyPress>", tecla_presionada)
ventana.bind("<KeyRelease>", tecla_soltada)

ventana.mainloop()

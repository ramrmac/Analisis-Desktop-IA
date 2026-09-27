import tkinter as tk
from PIL import ImageGrab
import numpy as np
import easyocr


# ==========================================
# OCR
# ==========================================

print("Cargando OCR...")

reader = easyocr.Reader(
    ['en', 'es'],
    gpu=False
)

print("OCR listo.")


# ==========================================
# VARIABLES
# ==========================================

x1 = y1 = 0
x2 = y2 = 0
seleccionando = False


# ==========================================
# VENTANA
# ==========================================

root = tk.Tk()

root.attributes("-fullscreen", True)
root.attributes("-alpha", 0.25)
root.attributes("-topmost", True)

root.configure(bg="black")

canvas = tk.Canvas(
    root,
    cursor="cross",
    bg="black",
    highlightthickness=0
)

canvas.pack(
    fill=tk.BOTH,
    expand=True
)


# ==========================================
# INICIAR SELECCIÓN
# ==========================================

def iniciar_seleccion(event):
    global x1, y1, seleccionando

    x1 = event.x
    y1 = event.y

    seleccionando = True

    canvas.delete("rectangulo")

    canvas.create_rectangle(
        x1,
        y1,
        x1,
        y1,
        outline="red",
        width=3,
        tags="rectangulo"
    )


# ==========================================
# DIBUJAR RECTÁNGULO
# ==========================================

def dibujar_seleccion(event):

    if not seleccionando:
        return

    canvas.coords(
        "rectangulo",
        x1,
        y1,
        event.x,
        event.y
    )


# ==========================================
# TERMINAR SELECCIÓN
# ==========================================

def terminar_seleccion(event):
    global x2, y2, seleccionando

    if not seleccionando:
        return

    x2 = event.x
    y2 = event.y

    seleccionando = False

    root.withdraw()

    root.after(
        100,
        capturar
    )


# ==========================================
# CAPTURAR
# ==========================================

def capturar():

    izquierda = min(x1, x2)
    arriba = min(y1, y2)

    derecha = max(x1, x2)
    abajo = max(y1, y2)

    # Evitar selección demasiado pequeña
    if derecha - izquierda < 5 or abajo - arriba < 5:
        root.deiconify()
        return

    print("\nCapturando...")

    imagen = ImageGrab.grab(
        bbox=(
            izquierda,
            arriba,
            derecha,
            abajo
        )
    )

    # ======================================
    # OCR
    # ======================================

    #resultado = reader.readtext(
    #    imagen,
    #    detail=1
    #)

    imagen_np = np.array(imagen)

    resultado = reader.readtext(
        imagen_np,
        detail=1
    )

    print("\n==============================")
    print("      TEXTO DETECTADO")
    print("==============================")

    if not resultado:
        print("No se detectó texto.")
    else:

        for deteccion in resultado:

            texto = deteccion[1]
            confianza = deteccion[2]

            print(
                f"{texto} "
                f"(confianza: {confianza:.2f})"
            )

    print("==============================\n")

    root.deiconify()

    canvas.delete("rectangulo")


# ==========================================
# ESC
# ==========================================

def salir(event=None):
    root.destroy()


# ==========================================
# EVENTOS
# ==========================================

canvas.bind(
    "<ButtonPress-1>",
    iniciar_seleccion
)

canvas.bind(
    "<B1-Motion>",
    dibujar_seleccion
)

canvas.bind(
    "<ButtonRelease-1>",
    terminar_seleccion
)

root.bind(
    "<Escape>",
    salir
)


# ==========================================
# INICIO
# ==========================================

print()
print("==============================")
print("     SELECTOR OCR")
print("==============================")
print()
print("Arrastra sobre una palabra.")
print("Suelta el mouse para reconocerla.")
print("ESC para salir.")
print()

root.mainloop()
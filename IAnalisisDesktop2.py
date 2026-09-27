import tkinter as tk
from PIL import ImageGrab, ImageOps, ImageEnhance, ImageFilter
import easyocr
import numpy as np
import keyboard
import threading
import re


# ==================================================
# OCR
# ==================================================

print("Cargando OCR...")

reader = easyocr.Reader(
    ['es', 'en'],
    gpu=False
)

print("OCR listo.")


# ==================================================
# VARIABLES
# ==================================================

x1 = y1 = 0
x2 = y2 = 0

seleccionando = False
letra_actual = ""




# ==================================================
# VENTANA FLOTANTE
# ==================================================

root = tk.Tk()

root.title("OCR Selector")

root.geometry("220x80+20+20")

root.attributes("-topmost", True)

root.resizable(False, False)


label = tk.Label(
    root,
    text="OCR\nCTRL + LETRA",
    font=("Arial", 14),
    padx=20,
    pady=10
)

label.pack()


# ==================================================
# VENTANA DE SELECCIÓN
# ==================================================

selector = tk.Toplevel(root)

selector.withdraw()

selector.attributes("-fullscreen", True)
selector.attributes("-topmost", True)
selector.attributes("-alpha", 0.25)

selector.configure(bg="black")


canvas = tk.Canvas(
    selector,
    cursor="cross",
    bg="black",
    highlightthickness=0
)

canvas.pack(
    fill=tk.BOTH,
    expand=True
)


# ==================================================
# INICIAR SELECCIÓN
# ==================================================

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


# ==================================================
# DIBUJAR RECTÁNGULO
# ==================================================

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


# ==================================================
# TERMINAR SELECCIÓN
# ==================================================

def terminar_seleccion(event):

    global x2, y2, seleccionando

    if not seleccionando:
        return

    x2 = event.x
    y2 = event.y

    seleccionando = False

    selector.withdraw()

    root.after(
        100,
        capturar
    )


# ==================================================
# PREPROCESAMIENTO DE IMAGEN
# ==================================================

def preparar_imagen(imagen):

    # ----------------------------------------------
    # 1. Aumentar tamaño
    # ----------------------------------------------

    imagen = imagen.resize(
        (
            imagen.width * 6,
            imagen.height * 6
        ),
        Image.Resampling.LANCZOS
    )


    # ----------------------------------------------
    # 2. Escala de grises
    # ----------------------------------------------

    imagen = ImageOps.grayscale(imagen)


    # ----------------------------------------------
    # 3. Aumentar contraste
    # ----------------------------------------------

    imagen = ImageEnhance.Contrast(
        imagen
    ).enhance(3.0)


    # ----------------------------------------------
    # 4. Autocontraste
    # ----------------------------------------------

    imagen = ImageOps.autocontrast(
        imagen
    )


    # ----------------------------------------------
    # 5. Suavizado ligero
    # ----------------------------------------------

    imagen = imagen.filter(
        ImageFilter.SHARPEN
    )


    # ----------------------------------------------
    # 6. Binarización
    # ----------------------------------------------

    imagen = imagen.point(
        lambda p: 0 if p < 150 else 255
    )


    return imagen


# ==================================================
# LIMPIAR TEXTO
# ==================================================

def limpiar_texto(texto):

    # Quitar espacios
    texto = texto.replace(
        " ",
        ""
    )

    # Convertir a mayúsculas
    texto = texto.upper()

    # Mantener solamente letras
    texto = re.sub(
        r"[^A-ZÁÉÍÓÚÜÑ]",
        "",
        texto
    )

    return texto


# ==================================================
# CAPTURAR Y OCR
# ==================================================

def capturar():

    izquierda = min(x1, x2)
    arriba = min(y1, y2)

    derecha = max(x1, x2)
    abajo = max(y1, y2)


    if derecha - izquierda < 5 or abajo - arriba < 5:

        root.deiconify()

        return


    print("\n================================")
    print("CAPTURANDO...")
    print("================================")


    # ==================================================
    # CAPTURA
    # ==================================================

    imagen_original = ImageGrab.grab(
        bbox=(
            izquierda,
            arriba,
            derecha,
            abajo
        )
    )


    # ==================================================
    # PREPROCESAMIENTO
    # ==================================================

    imagen_procesada = preparar_imagen(
        imagen_original
    )


    # ==================================================
    # CONVERTIR A NUMPY
    # ==================================================

    imagen_original_np = np.array(
        imagen_original
    )

    imagen_procesada_np = np.array(
        imagen_procesada
    )


    # ==================================================
    # OCR 1 - IMAGEN ORIGINAL
    # ==================================================

    resultados = reader.readtext(
        imagen_original_np,
        detail=1,
        paragraph=False,
        mag_ratio=3,
        allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzÁÉÍÓÚÜÑáéíóúüñ"
    )


    # ==================================================
    # OCR 2 - IMAGEN PROCESADA
    # ==================================================

    resultados_procesados = reader.readtext(
        imagen_procesada_np,
        detail=1,
        paragraph=False,
        mag_ratio=2,
        allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzÁÉÍÓÚÜÑáéíóúüñ"
    )


    # ==================================================
    # COMBINAR RESULTADOS
    # ==================================================

    todos_resultados = []

    for resultado in resultados:
        todos_resultados.append(
            resultado
        )

    for resultado in resultados_procesados:
        todos_resultados.append(
            resultado
        )


    # ==================================================
    # MOSTRAR RESULTADO
    # ==================================================

    print("\n================================")
    print("RESULTADO OCR")
    print("================================")


    if not todos_resultados:

        print("No se detectó texto.")


    else:

        # Ordenar por confianza
        todos_resultados.sort(
            key=lambda x: x[2],
            reverse=True
        )


        # Mostrar los resultados
        for deteccion in todos_resultados:

            texto = deteccion[1]

            confianza = deteccion[2]

            texto_limpio = limpiar_texto(
                texto
            )


            if texto_limpio:

                print(
                    f"Texto: {texto_limpio}"
                )

                print(
                    f"Confianza: {confianza:.2f}"
                )

                print(
                    "--------------------------------"
                )


        # ==========================================
        # MEJOR RESULTADO
        # ==========================================

        mejor = None

        for deteccion in todos_resultados:

            texto = limpiar_texto(
                deteccion[1]
            )

            confianza = deteccion[2]

            if not texto:
                continue

            if mejor is None:

                mejor = (
                    texto,
                    confianza
                )

            elif confianza > mejor[1]:

                mejor = (
                    texto,
                    confianza
                )


        if mejor:

            print()
            print(
                f"MEJOR RESULTADO: {mejor[0]}"
            )

            print(
                f"CONFIANZA: {mejor[1]:.2f}"
            )


    print("================================\n")


    # ==================================================
    # VOLVER A MOSTRAR VENTANA
    # ==================================================

    root.deiconify()

    root.attributes(
        "-topmost",
        True
    )

    root.lift()


# ==================================================
# ACTIVAR SELECTOR
# ==================================================

def activar_selector(letra):

    global letra_actual

    letra_actual = letra


    print()
    print("================================")
    print(
        f"CTRL + {letra.upper()}"
    )
    print(
        "Selecciona la palabra con el mouse."
    )
    print("================================")


    root.withdraw()

    selector.deiconify()

    selector.lift()

    selector.focus_force()


# ==================================================
# CANCELAR SELECCIÓN
# ==================================================

def cancelar_seleccion(event=None):

    global seleccionando

    seleccionando = False

    selector.withdraw()

    root.deiconify()

    root.lift()


# ==================================================
# TECLAS GLOBALES
# ==================================================

def escuchar_teclas():

    for letra in "abcdefghijklmnopqrstuvwxyz":

        keyboard.add_hotkey(
            f"ctrl+{letra}",
            lambda l=letra: root.after(
                0,
                activar_selector,
                l
            )
        )


    # No usamos keyboard.wait("esc")
    # porque ESC debe cancelar la selección,
    # no cerrar inmediatamente el programa.

    keyboard.wait()


# ==================================================
# EVENTOS DEL SELECTOR
# ==================================================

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


# ==================================================
# ESC = CANCELAR SELECTOR
# ==================================================

selector.bind(
    "<Escape>",
    cancelar_seleccion
)


# ==================================================
# ESC EN VENTANA PRINCIPAL = SALIR
# ==================================================

root.bind(
    "<Escape>",
    lambda event: root.destroy()
)


# ==================================================
# INICIAR
# ==================================================

print()
print("================================")
print("        OCR SELECTOR")
print("================================")
print()
print("Ventana flotante iniciada.")
print()
print("CTRL + A-Z = seleccionar texto")
print("ESC = cancelar / salir")
print()


threading.Thread(
    target=escuchar_teclas, 
    daemon=True
).start()


root.mainloop()
"""
Interfaz_Grafica_Adivina_en_que_estoy_pensando
"""
from Logica_Adivina_en_que_estoy_pensando import *
import tkinter as tk
from tkinter import simpledialog, messagebox, filedialog

#En esta clase está todo lo de interfaz y se conecta con la jugabilidad
class JuegoAdivina(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Adivina en qué estoy pensando")
        self.geometry("1000x800")
        self.configure(bg="purple")
        self.resizable(False, False)

        #imagen
        self.imagen1=tk.PhotoImage(file="adivina1.png"). subsample(2,2)

        #modelo
        self.arbol = Arbol()
        self._cargar_defecto()
        self.ruta_actual= None
        
        try:
            self.arbol.cargar("arbol_prueba1.txt")
            
        except FileNotFoundError:
            self.arbol.raiz = Nodo.from_lista(ARBOL_INICIAL)
            self.arbol.guardar("arbol_prueba1.txt")

        #estado del recorrido
        self.actual   = None    #self.arbol.raiz
        self.padre    = None
        self.posicion = None    #"izq" o "der"

        #widgets (los frames)
        self.frame_bienvenida=self._crear_frame_bienvenida()
        self.frame_juego=self._crear_frame_juego()

        #para ir comenzando el juego (muestre algo en pantalla)
        self.mostrar_bienvenida()

    #
    def _cargar_seguro(self, ruta):
        #Que sea txt
        if not ruta.lower().endswith(".txt"):
            messagebox.showerror("Error",
                "Debes seleccionar un archivo con extensión .txt", parent=self)
            return False

        #Validar que cumpla con el formato
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                texto = f.read()
        except UnicodeDecodeError:
            messagebox.showerror("Error",
                "El archivo no está en UTF-8. Guárdalo de nuevo como UTF-8.", parent=self)
            return False
        except OSError as e:
            messagebox.showerror("Error", f"No se pudo abrir el archivo:\n{e}", parent=self)
            return False

        #Parseo (Leerlo y descomponerlo para que el programa lo pueda usar)
        try:
            data = ast.literal_eval(texto)
        except SyntaxError as e:
            messagebox.showerror(
                "Error de sintaxis",
                f"El archivo no es una expresión Python válida.\n\n"
                f"Línea {e.lineno}, columna {e.offset}: {e.msg}\n\n"
                f"Revisa comillas rectas (' o \"), comas y corchetes.",
                parent=self
            )
            return False
        except ValueError as e:
            messagebox.showerror("Error de valor",
                f"El archivo no se pudo interpretar:\n{e}", parent=self)
            return False

        #Validar la forma del árbol (intenta llamar a la función que ya teníamos para eso, si no tira error)
        #Bool
        try:
            validar_formato_arbol(data)
        except ValueError as e:
            messagebox.showerror(
                "Formato de árbol inválido",
                f"{e}\n\n"
                f"Recuerda el formato: [centro, izquierda, derecha]\n"
                f"- Hoja: 'texto'\n"
                f"- Rama vacía: []\n"
                f"- Nodo: ['pregunta', <izq>, <der>]",
                parent=self
            )
            return False
        #Todo funciona entonces ahora sí, actualiza los datos para empezar el juego
        self.arbol.raiz = Nodo.from_lista(data)
        self.ruta_actual = ruta
        return True

    #Esto es para jugar con un archivo que el usuario quiera
    def jugar_con_archivo(self):
        ruta = filedialog.askopenfilename(
            title="Selecciona un árbol",
            filetypes=[("Archivos de texto", "*.txt")]   #filtra el explorador
        )
        if not ruta:
            return #canceló
        if not self._cargar_seguro(ruta):
            return #falló alguna validación
        self.iniciar_juego() #arranca con ese árbol

    #Utilizar el archivo por defecto (arbol_prueba1.txt) 
    def jugar_con_defecto(self):
        self._cargar_defecto() #árbol de fábrica
        self.ruta_actual = RUTA_DEFECTO #aprende sobre el default
        self.iniciar_juego()

    #sube el arbol por defecto
    def _cargar_defecto(self):
        try:
            self.arbol.cargar(RUTA_DEFECTO) #respeta lo aprendido
        except FileNotFoundError:
            self.arbol.raiz = Nodo.from_lista(ARBOL_INICIAL)
            self.arbol.guardar(RUTA_DEFECTO)
        self.ruta_actual = RUTA_DEFECTO

    
    #crea el frame de bienvenida y lo utiliza
    def _crear_frame_bienvenida(self):
        frame_bienvenida=tk.Frame(self, bg="#76168a");frame_bienvenida.pack(fill="both", expand=True)

        label_bienvenida=tk.Label(frame_bienvenida, text='Bienvenido seas a \nAdivina en qué estoy pensando', font=("Harrington", 30, "bold"), fg="gold", bg="#76168a")
        label_bienvenida.pack(pady=60)

        label_instrucciones=tk.Label(frame_bienvenida, text="Responde estas preguntas de si o no y te leeré la mente", font=("Harrington", 18, "bold"), fg="gold", bg="#76168a")
        label_instrucciones.pack()

        label_imagen_bienvenida= tk.Label(frame_bienvenida, image=self.imagen1, bg="#76168a")
        label_imagen_bienvenida.place(x=270, y=420)

        boton_cargar_arbol=tk.Button(frame_bienvenida, text="¿Alguna temática en mente?\n ¡Súbela!", font=("Harrington", 15, "bold"), fg="gold", bg="#76168a", command=self.jugar_con_archivo)
        boton_cargar_arbol.place(x=80, y=380)

        boton_jugar=tk.Button(frame_bienvenida, text="¿Fan de Mob Psycho 100 \n o Naruto?\n ¡Empecemos!", font=("Harrington", 15, "bold"), fg="gold", bg="#76168a", command=self.jugar_con_defecto)
        boton_jugar.place(x=640, y=380)

        boton_salir=tk.Button(frame_bienvenida, text="Salir", font=("Harrington", 15, "bold"), bg="#76168a", fg="gold", command=self.destroy)
        boton_salir.place(x=470, y=350)

        return frame_bienvenida

    #es el segundo frame, donde transcurre todo el juego, tanto los labels como los botones están vacías porque se van a ir modificando con cada nodo
    def _crear_frame_juego(self):
        frame1 = tk.Frame(self, bg="#76168a")
        #frame1.pack(fill="both", expand=True)
        frame1.pack_forget()


        self.label = tk.Label(frame1, text="", font=("Harrington", 30), fg="gold", bg="#76168a",
                              wraplength=380, justify="center")
        self.label.pack(pady=50)

        self.btn_si = tk.Button(frame1, width=12, fg="gold", bg="purple", command=self.on_si)
        self.btn_si.place(x=150, y=350)

        self.btn_no = tk.Button(frame1, width=12, fg="gold", bg="purple", command=self.on_no)
        self.btn_no.place(x=750, y=350)

        self.label_imagen= tk.Label(frame1, image=self.imagen1, bg="#76168a")
        self.label_imagen.place(x=270, y=420)

        return frame1

    #muestra la bienvenida de tk
    def mostrar_bienvenida(self):
        self.frame_juego.pack_forget()
        self.frame_bienvenida.pack(fill="both", expand=True)

    #Cambia el frame de bienvenida por el frame1 (el que vamos a estar utilizando durante todo el juego excepto se reinicie)
    def mostrar_juego(self):
        self.frame_bienvenida.pack_forget()
        self.frame_juego.pack(fill="both", expand=True)

    #Inicia el juego
    def iniciar_juego(self):
        self.actual   = self.arbol.raiz 
        self.padre    = None
        self.posicion = None
        self.mostrar_juego()
        self.mostrar_nodo()

    #Mostrar el nodo, es decir actualizar el label y los botones con la nueva info
    def mostrar_nodo(self):
            print(f"[DEBUG] Guardando en: {self.ruta_actual}")  #Esto lo puse para asegurarme que estaba guardandolo bien en el archivo que era, despues lo borra
            if self.actual.es_hoja:
                self.label.config(text=f"¿Estabas pensando en esto?: \n{self.actual.texto}")
                self.btn_si.config(text="¡Correcto!",  state="normal",
                                   command=self.on_correcto)
                self.btn_no.config(text="Incorrecto", state="normal",
                                   command=self.on_incorrecto)
            else:
                self.label.config(text=self.actual.texto)
                self.btn_si.config(text="Sí", font=("Harrington", 15, "bold"), state="normal", command=self.on_si)
                self.btn_no.config(text="No",font=("Harrington", 15, "bold"), state="normal", command=self.on_no)
                # si falta una rama, deshabilitamos ese botón
                if self.actual.izquierda is None: self.btn_si.config(state="disabled")
                if self.actual.derecha is None: self.btn_no.config(state="disabled")


    def on_si(self): self.avanzar("izq") #solo llama a avanzar pero le dice que vaya por la derecha
    def on_no(self): self.avanzar("der") #solo llama a avanzar pero le dice que vaya por la izquierda

    #Avanza al siguiente nodo, según el botón que se haya presionado esa será la posicion/camino que vaya a tomar en el árbol
    def avanzar(self, posicion):
        self.padre    = self.actual
        self.posicion = posicion
        self.actual   = (self.actual.izquierda if posicion == "izq"
                         else self.actual.derecha)
        self.mostrar_nodo()

    #Proceso de aprendizaje si se equivoca al adivinar
    def on_incorrecto(self):
        #Primer ciclo para obtener la respuesta correcta
        while True:
            correcta = simpledialog.askstring("Aprender", "¿En qué estabas pensando?", parent=self)
            #validar que la respuesta no sea vacía
            if correcta=="":
                messagebox.showinfo("Error", "Debes ingresar un dato, intentalo de nuevo", parent=self)
            #Validar que no exista esa respuesta ya
            elif Nodo.valor_ya_existe(self.arbol.raiz, correcta):
                messagebox.showinfo("Error", "Parece que ya existe esta opción, asegúrate de haber contestado todo correctamente, intentalo de nuevo", parent=self)
            #Como todo está validado que se salga del ciclo
            else:
                break
        
        #Otro ciclo con la misma dinámica pero para ingresar la pregunta nueva
        while True:
            pregunta = simpledialog.askstring(
                "Aprender",
                f"¿Qué pregunta distingue '{correcta}' de '{self.actual.texto}'?",
                parent=self)
            #Validar que no esté vacía
            if pregunta=="":
                messagebox.showinfo("Error", "Debes ingresar un dato, intentalo de nuevo", parent=self)
            #Validar que sea una pregunta (que tenga ambos signos)
            elif pregunta[0]!="¿" or pregunta[len(pregunta)-1]!="?":
                messagebox.showinfo("Error", "Parece que no ingresaste bien la pregunta, asegúrate de que tenga los signos corresponientes, intentalo de nuevo", parent=self)
            #Cumple con todo entonces se sale del ciclo
            else:
                break

        #Tercer ciclo para poder saber si la respuesta a la pregunta es si o no
        while True:
            lado = simpledialog.askstring(
                "Aprender",
                f"Para '{correcta}', ¿la respuesta a '{pregunta}' es sí o no (s/n)?",
                parent=self)
            vieja = self.actual         #La hoja equivocada que antes era self.actual ahora es "vieja"
            nueva_hoja = Nodo(correcta)         #Creamos una nueva hoja con la nueva data
            #validar que no esté vacío
            if lado.lower()=="":
                messagebox.showinfo("Error", "Debes ingresar un dato, intentalo de nuevo", parent=self)
                continue
            #si es s o S lo manda para la izquierda
            elif lado.lower()=="s":
                nuevo = Nodo(pregunta, nueva_hoja, vieja)
                break
           #si es n o N lo manda para la derecha
            elif lado.lower()=="n":
                nuevo = Nodo(pregunta, vieja, nueva_hoja)
                break
            #Si no ingresó un dato erróneo manda un mensaje de error y no lo saca del ciclo, hasta que ingrese bien n o s
            else:
                messagebox.showinfo("Error", "Parece que no ingresaste bien la respuesta a la pregunta, intentalo de nuevo", parent=self)
        #Modificar el árbol internamente
        if self.padre is None:
            self.arbol.raiz = nuevo
        elif self.posicion == "izq":
            self.padre.izquierda = nuevo
        else:
            self.padre.derecha = nuevo
        self._guardar_actual()  #guardar los cambios actuales 
        messagebox.showinfo("Aprendido", "Ahora si lo recordaré", parent=self) #muestra un mensaje de exito
        self.reiniciar() #al aprender lo manda a reiniciar (cambia la pantalla a bienvenida)

    #Lo manda a la pantalla de inicio y reinicia el árbol
    def reiniciar(self):
        self.mostrar_bienvenida()

    #si sí acertó muestra un mensaje de éxito y le da la opción de reiniciar o de salir
    def on_correcto(self):
        self.label_imagen.config(image=self.imagen1)
        self.label.config(text="¡Sabía que adivinaría!\n¿Quieres que adivine de nuevo algo más?")
        self.btn_si.config(text="Reiniciar", command=self.reiniciar)
        self.btn_no.config(text="Salir", command=self.destroy)

    #guarda el proceso actual
    def _guardar_actual(self):
        if self.ruta_actual is None:
            self.ruta_actual = RUTA_DEFECTO
        self.arbol.guardar(self.ruta_actual)



if __name__ == "__main__":
    JuegoAdivina().mainloop()

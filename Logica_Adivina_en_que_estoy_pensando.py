"""
Logica_Adivina_en_que_estoy_pensando
"""
import ast
from pprint import pformat



####Globales####
RUTA_DEFECTO="arbol_prueba1.txt"

ARBOL_INICIAL=['¿Tu personaje es de Mob Psycho 100?',
 ['¿Tu personaje tiene poderes psíquicos?',
  ['¿Tu personaje es de apellido Kageyama?',
   ['¿Tu personaje es el protagonista?', 'Mob', 'Ritsu'],
   ['¿Tu personaje es rubio?', 'Teru', 'Serizawa']],
  ['¿Tu personaje es un espectro?',
   'Hoyuelo',
   ['¿Tu personaje es menor de edad?',
    ['¿Tu personaje es una chica?',
     ['¿Tu personaje tiene una afición por los extraterrestres?',
      'Tome Kurata',
      'Tsubomi Takane'],
     ['¿Tu personaje es el líder del club de fisicoculturismo?',
      'Musashi Goda',
      'Onigawara']],
    'Reigen']]],
 'Naruto']

#Al cargar un archivo se valida que cumpla con
#todo lo necesario para que sea funcional
#como es un árbol se hace de forma recursiva
#E:el archivo y el nivel (empieza en 0)
#S:Nada, solo muestra mensajes de error
def validar_formato_arbol(data, nivel=0):
        #La hoja debe ser un string no vacío
        if not isinstance(data, list):
            if not isinstance(data, str):
                raise ValueError(
                    f"Nivel {nivel}: una hoja debe ser texto no vacío, "
                    f"llegó {type(data).__name__} {data!r}"
                )
            if not data.strip():
                raise ValueError(
                    f"Nivel {nivel}: una hoja no puede ser texto vacío"
                    )
            return
        #Una rama vacía [] solo puede aparecer como hijo, no como raíz
        if len(data) == 0:
            if nivel == 0:
                raise ValueError("La raíz no puede ser una rama vacía []")
            return
        #Un nodo debe ser lista de exactamente 3 elementos
        if len(data) != 3:
            raise ValueError(
                f"Nivel {nivel}: un nodo debe ser [centro, izq, der], "
                f"llegó una lista de {len(data)} elementos: {data!r}"
            )
        centro, izq, der = data
        if not isinstance(centro, str) or not centro.strip():
            raise ValueError(
                f"Nivel {nivel}: el centro debe ser texto no vacío, "
                f"llegó {type(centro).__name__} {centro!r}"
            )

        if not centro.strip():
            raise ValueError(
                f"Nivel {nivel}: el centro no puede ser texto vacío"
            )
        
        validar_formato_arbol(izq, nivel + 1)
        validar_formato_arbol(der, nivel + 1)

#La clase Nodo es para recorrer el árbol y tener un mejor manejo de cada nodo
class Nodo:
    def __init__(self, texto, izquierda=None, derecha=None):
        self.texto = texto
        self.izquierda = izquierda
        self.derecha = derecha
        
    #El property es para devolver solamente un valor y no modificar el objeto como tal
    #Es para definir que si es una hoja
    @property
    def es_hoja(self):
        return self.izquierda is None and self.derecha is None

    #Sacar el texto del árbol 
    def to_lista(self):
        if self.es_hoja:
            return self.texto   #si ya llega a una hoja que esa hoja se vuelva texto
        izq = self.izquierda.to_lista() if self.izquierda else []       
        der = self.derecha.to_lista()   if self.derecha   else []
        return [self.texto, izq, der]

    #formato [centro, izq, der]
    #recorre el arbol
    @staticmethod
    def from_lista(data):
        if not isinstance(data, list):   #hoja
            return Nodo(data)
        if len(data) == 0:               #rama vacía []
            return None
        centro, izq, der = data
        return Nodo(centro, Nodo.from_lista(izq), Nodo.from_lista(der))

    @staticmethod
    #recorre el árbol pero compara si ya existe la respuesta que quiere agregar el usuario, para evitar que se agreguen respuestas incorrectas
    #E: Un nodo y el valor a comparar
    #S:Bool
    def valor_ya_existe(nodo, valor):
        if nodo is None:                        # rama vacía: no hay nada que comparar
            return False
        if nodo.es_hoja:                        # hoja: comparar
            return nodo.texto.strip().lower() == valor.strip().lower()
        # nodo con hijos: buscar en ambos lados
        return (Nodo.valor_ya_existe(nodo.izquierda, valor) or
                Nodo.valor_ya_existe(nodo.derecha,   valor))

#La clase Arbol es para modificar el árbol o subir el árbol
class Arbol:
    def __init__(self, raiz=None):
        self.raiz = raiz
        
    #Subir el árbol y pasarlo a Nodo
    #Leer el archivo txt
    def cargar(self, ruta):
        with open(ruta, "r", encoding="utf-8") as f:
            self.raiz = Nodo.from_lista(ast.literal_eval(f.read()))

    #Guarda la información del árbol
    #E: La ruta de dónde se debe guardar el árbol nuevo
    #S: Nada, modifica el árbol nada mas
    def guardar(self, ruta):
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(pformat(self.raiz.to_lista(), width=70) + "\n")

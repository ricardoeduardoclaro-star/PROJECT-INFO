# airport.py
# Clase Airport y funciones para trabajar con listas de aeropuertos.


class Airport:
    def __init__(self, code, latitude, longitude,tax):
        self.code = code            # código ICAO (4 letras)
        self.latitude = latitude    # latitud en grados (+ norte, - sur)
        self.longitude = longitude  # longitud en grados (+ este, - oeste)
        self.tax= tax #tasa que paga cada vuelo que sale o llega aquí

def PrintAirport(airport):
    # Escribe en consola los datos del aeropuerto
    print(airport.code, airport.latitude, airport.longitude)


def ConvertCoordinate(text):
    # Convierte una coordenada de texto a grados (número decimal).
    # Acepta dos formatos:
    #    41.2971              (grados decimales)
    #    N412849 / E0020442   (letra + grados, minutos y segundos)
    # Si el texto no es correcto devuelve None.
    if text == "":
        return None
    letra = text[0]
    if letra == "N" or letra == "S" or letra == "E" or letra == "W":
        numeros = text[1:]
        if not numeros.isdigit() or len(numeros) < 6:
            return None
        grados = int(numeros[0:len(numeros) - 4])
        minutos = int(numeros[len(numeros) - 4:len(numeros) - 2])
        segundos = int(numeros[len(numeros) - 2:])
        valor = grados + minutos / 60 + segundos / 3600
        if letra == "S" or letra == "W":
            valor = -valor
        return valor
    try:
        return float(text)
    except:
        return None


def LoadAirports(filename):
    # Lee el fichero línea a línea y devuelve la lista de aeropuertos
    # Formato de cada línea: CODIGO LATITUD LONGITUD
    # Si el fichero no existe devuelve una lista vacía
    # Las líneas sin el formato correcto (como la cabecera) se ignoran
    airports = []
    try:
        F = open(filename, "r")
    except:
        return airports

    line = F.readline()
    while line != "":                  # "" quiere decir que ya no hay más líneas
        trozos = line.split()
        if len(trozos) == 3 and len(trozos[0]) == 4:
            lat = ConvertCoordinate(trozos[1])
            lon = ConvertCoordinate(trozos[2])
            if lat != None and lon != None:
                airports.append(Airport(trozos[0], lat, lon,0))
        line = F.readline()
    F.close()
    return airports


def SaveAirports(airports, filename):
    # Guarda la lista de aeropuertos en el fichero (coordenadas en grados decimales)
    F = open(filename, "w")
    F.write("CODE LAT LON\n")
    i = 0
    while i < len(airports):
        a = airports[i]
        F.write(a.code + " " + str(round(a.latitude, 4)) + " " + str(round(a.longitude, 4)) + "\n")
        i = i + 1
    F.close()


def PrintAirports(airports):
    # Escribe en consola todos los aeropuertos de la lista
    i = 0
    while i < len(airports):
        PrintAirport(airports[i])
        i = i + 1


def FindAirport(airports, code):
    # Devuelve la posición del aeropuerto con ese código, o -1 si no está
    i = 0
    while i < len(airports):
        if airports[i].code == code:
            return i
        i = i + 1
    return -1
    
def GetTax(airports, code):
    # Devuelve la tasa del aeropuerto con ese código (0 si no está en la lista)
    i = FindAirport(airports, code)
    if i == -1:
        return 0
    return airports[i].tax
    

def AddAirport(airports, airport):
    # Añade el aeropuerto a la lista.
    # Devuelve 0 si lo ha añadido y -1 si ya había uno con ese código.
    if FindAirport(airports, airport.code) != -1:
        return -1
    airports.append(airport)
    return 0


def RemoveAirport(airports, code):
    # Elimina el aeropuerto con ese código.
    # Devuelve 0 si lo ha eliminado y -1 si no estaba en la lista.
    i = FindAirport(airports, code)
    if i == -1:
        return -1
    del airports[i]
    return 0


# test section
if __name__ == "__main__":
    airport = Airport("LEBL", 41.2971, 2.0785,0)
    PrintAirport(airport)

    print("--- Conversión de coordenadas ---")
    print(ConvertCoordinate("41.2971"), ConvertCoordinate("N412849"),
          ConvertCoordinate("W0022800"), ConvertCoordinate("abc"))

    print("--- Cargamos el fichero ---")
    airports = LoadAirports("Airports.txt")
    PrintAirports(airports)

    print("--- Fichero que no existe ---")
    print(LoadAirports("noexiste.txt"))

    print("--- Buscar, añadir y eliminar ---")
    print(FindAirport(airports, "EKCH"), FindAirport(airports, "XXXX"))
    print(AddAirport(airports, Airport("LEMD", 40.4719, -3.5626,0)))
    print(AddAirport(airports, Airport("LEMD", 40.4719, -3.5626,0)))   # repetido: -1
    print(RemoveAirport(airports, "LEBL"))
    print(RemoveAirport(airports, "XXXX"))                          # no existe: -1

    print("--- Guardamos y volvemos a cargar ---")
    SaveAirports(airports, "prueba_aeropuertos.txt")
    PrintAirports(LoadAirports("prueba_aeropuertos.txt"))


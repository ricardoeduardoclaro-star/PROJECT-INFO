# aircraft.py
# Clase Aircraft y funciones para trabajar con listas de aviones.


class Aircraft:
    def __init__(self, callsign, type, capacity, airport=""):
        self.callsign = callsign    # texto
        self.type = type            # texto
        self.capacity = capacity    # entero
        self.airport = airport      # código ICAO del aeropuerto inicial

def PrintAircraft(aircraft):
    # Escribe en consola los datos del avión
    print(aircraft.callsign, aircraft.type, aircraft.capacity)


def LoadAircrafts(filename):
    # Lee el fichero línea a línea y devuelve la lista de aviones.
    # Si el fichero no existe devuelve una lista vacía.
    aircrafts = []
    try:
        F = open(filename, "r")
    except:
        return aircrafts

    line = F.readline()
     # Las líneas sin el formato correcto ,como la cabecera, se ignoran, y también
    # las de un avión con un callsign que ya ha salido antes en el fichero.
    while line != "":                  # "" quiere decir que ya no hay más líneas
        trozos = line.split()
        if len(trozos) == 4 and trozos[2].isdigit():
            aircrafts.append(Aircraft(trozos[0], trozos[1], int(trozos[2]), trozos[3]))
        elif len(trozos) == 3 and trozos[2].isdigit():
            aircrafts.append(Aircraft(trozos[0], trozos[1], int(trozos[2])))
        line = F.readline()
    F.close()
    return aircrafts

def SaveAircrafts(aircrafts, filename):
    # Guarda la lista de aviones en el fichero, con el mismo formato
    F = open(filename, "w")
    F.write("CALLSIGN AC-TYPE SEATS AIRPORT\n")
    for a in aircrafts:
        F.write(a.callsign + " " + a.type + " " + str(a.capacity) + " " + a.airport + "\n")
    F.close()


def PrintAircrafts(aircrafts):
    # Escribe en consola todos los aviones de la lista
    for a in aircrafts:
        PrintAircraft(a)
        
def FindAircraft(aircrafts, callsign):
    # Devuelve la posición del avión con ese callsign, o -1 si no está.Usamos estructuras para facilitar todo
    i = 0
    while i < len(aircrafts):
        if aircrafts[i].callsign == callsign:
            return i
        i = i + 1
    return -1

def AddAircraft(aircrafts, aircraft):
    # Añade el avión a la lista
    # Devuelve 0 si lo ha añadido y -1 si ya había un avión con ese callsign
    # (no puede haber dos iguales porque los vuelos se asignan por callsign)
    if FindAircraft(aircrafts, aircraft.callsign) != -1:
        return -1
    aircrafts.append(aircraft)
    return 0


def RemoveAircraft(aircrafts, callsign):
    # Elimina el avión con ese callsign
    # Devuelve 0 si lo ha eliminado y -1 si no estaba en la lista
    i = 0  #Podriamos usar la funcion findaircraft para faciliatar todo, es el mmismo codigo.
    while i < len(aircrafts):
        if aircrafts[i].callsign == callsign:
            del aircrafts[i]
            return 0
        i = i + 1
    return -1


# test section
if __name__ == "__main__":
    aircraft = Aircraft("AAAA", "A220-100", 135)
    PrintAircraft(aircraft)

    print("--- Cargamos el fichero ---")
    aircrafts = LoadAircrafts("Aircrafts.txt")
    PrintAircrafts(aircrafts)

    print("--- Fichero que no existe ---")
    print(LoadAircrafts("noexiste.txt"))

    print("--- Añadimos AAAA y eliminamos OY-PSA ---")
    AddAircraft(aircrafts, aircraft)
    print(RemoveAircraft(aircrafts, "OY-PSA"))
    print(RemoveAircraft(aircrafts, "ZZZZ"))    # no existe: devuelve -1
    PrintAircrafts(aircrafts)

    print("--- Guardamos y volvemos a cargar ---")
    SaveAircrafts(aircrafts, "prueba_aviones.txt")
    PrintAircrafts(LoadAircrafts("prueba_aviones.txt"))


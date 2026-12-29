# flight.py
# Clase Flight y funciones para trabajar con listas de vuelos.


class Flight:
    def __init__(self, ID, departureAirport, arrivalAirport,
                 departureTime, arrivalTime, passengers=0):
        self.ID = ID                                # texto
        self.departureAirport = departureAirport    # código ICAO
        self.arrivalAirport = arrivalAirport        # código ICAO
        self.departureTime = departureTime          # "HH:MM"
        self.arrivalTime = arrivalTime              # "HH:MM"
        self.passengers = passengers                # entero
        self.aircraft = ""                          # callsign del avión asignado ("" = sin asignar)
        self.delay= 0

def PrintFlight(flight):
    # Escribe en consola los datos del vuelo
    if flight.aircraft == "":
        avion = "sin asignar"
    else:
        avion = "avión " + flight.aircraft
    retraso = ""
    if flight.delay > 0:
        retraso = "(retrasado " + str(flight.delay) + " min: sale a las " + \
                  MinutesToTime(DepartureMinutes(flight)) + ")" 
    print(flight.ID, flight.departureAirport, flight.arrivalAirport,
          flight.departureTime, flight.arrivalTime, flight.passengers, avion)


def TimeToMinutes(time):
    # Convierte "hh:mm" en minutos desde las 00:00
    trozos = time.split(":")
    return int(trozos[0]) * 60 + int(trozos[1])


def FlightDuration(flight):
    # Devuelve la duración en minutos.
    # Si llega antes de la hora de salida es que pasa la medianoche.
    
    salida = TimeToMinutes(flight.departureTime)
    llegada = TimeToMinutes(flight.arrivalTime)
    if llegada < salida:
        llegada = llegada + 24 * 60
        #Utilizado en el examen de proyecto para agilizar las funciones, importante la salida bien mencionado anteriormente
    
    return llegada - salida

def MinutesToTime(minutos):
    # Convierte minutos desde las 00:00 en "HH:MM" (si pasa de las 24:00 vuelve a empezar)
    minutos = minutos % (24 * 60)
    h = minutos // 60
    m = minutos % 60
    texto = ""
    if h < 10:
        texto = "0"
    texto = texto + str(h) + ":"
    if m < 10:
        texto = texto + "0"
    return texto + str(m)


def DepartureMinutes(flight):
    # Minuto del día en que sale de verdad el vuelo (hora programada + retraso)
    return TimeToMinutes(flight.departureTime) + flight.delay


def ArrivalMinutes(flight):
    # Minuto del día en que llega de verdad el vuelo (puede pasar de 24*60
    # si llega después de medianoche)
    return DepartureMinutes(flight) + FlightDuration(flight)


def CorrectTime(time):
    # Devuelve True si el texto tiene el formato HH:MM
    if len(time) != 5 or time[2] != ":":
        return False
    if not time[0:2].isdigit() or not time[3:5].isdigit():
        return False
    return int(time[0:2]) < 24 and int(time[3:5]) < 60


def LoadFlights(filename):
    # Lee el fichero línea a línea y devuelve la lista de vuelos.
    # Formato de cada línea: ID TIMD TIMA DEPT ARRV PASS
    # Si el fichero no existe devuelve una lista vacía.
    # Las líneas sin el formato correcto se ignoran.
    flights = []
    try:
        F = open(filename, "r")
    except:
        return flights

    line = F.readline()  #Leemos linea por linea con un while para evitr cargar de mas la memoria 
    while line != "":                  # "" quiere decir que ya no hay más líneas
        trozos = line.split()
        if len(trozos) == 6 and CorrectTime(trozos[1]) and CorrectTime(trozos[2]) and trozos[5].isdigit():
            flights.append(Flight(trozos[0], trozos[3], trozos[4],
                                  trozos[1], trozos[2], int(trozos[5])))
        line = F.readline()
    F.close()
    return flights


def SaveFlights(flights, filename):
    # Guarda la lista de vuelos en el fichero, con el mismo formato
    F = open(filename, "w")
    F.write("ID TIMD TIMA DEPT ARRV PASS\n")
    for f in flights:
        F.write(f.ID + " " + f.departureTime + " " + f.arrivalTime + " " +
                f.departureAirport + " " + f.arrivalAirport + " " +
                str(f.passengers) + "\n")# \vaciamos la ultima parte de la linea para evitar solapamiento
    F.close()


def PrintFlights(flights):
    # Escribe en consola todos los vuelos de la lista
    for f in flights:
        PrintFlight(f)

def FindFlight(flights, ID):
    # Devuelve la posición del vuelo con ese ID, o -1 si no está
    i = 0
    while i < len(flights):
        if flights[i].ID == ID:
            return i
        i = i + 1
    return -1

def AddFlight(flights, flight):
    # Añade el vuelo a la lista.
    # Devuelve 0 si lo ha añadido y -1 si ya había un vuelo con ese ID.
    if FindFlight(flights, flight.ID) != -1:
        return -1
    flights.append(flight)
    return 0

def RemoveFlight(flights, ID):
    # Elimina el vuelo con ese ID.
    # Devuelve 0 si lo ha eliminado y -1 si no estaba en la lista.
    i = FindFlight(flights, ID)
    if i == -1:
        return -1
    del flights[i]
    return 0

def SortByDeparture(flights):
    # Devuelve una lista NUEVA con los mismos vuelos ordenados por hora de salida
    # (la lista original no cambia). Usamos el método de inserción: cada vuelo
    # se coloca delante del primer vuelo que sale más tarde que él.
    ordenados = []
    i = 0
    while i < len(flights):
        vuelo = flights[i]
        j = 0
        while j < len(ordenados) and DepartureMinutes(ordenados[j]) <= DepartureMinutes(vuelo):
            j = j + 1
        ordenados.insert(j, vuelo)
        i = i + 1
    return ordenados

def ResetAssignments(flights):
    # Deja todos los vuelos sin avión asignado
    i = 0
    while i < len(flights):
        flights[i].aircraft = ""
        i = i + 1


def AssignedFlights(flights):
    # Devuelve una lista con los vuelos que tienen avión asignado
    asignados = []
    i = 0
    while i < len(flights):
        if flights[i].aircraft != "":
            asignados.append(flights[i])
        i = i + 1
    return asignados


def UnassignedFlights(flights):
    # Devuelve una lista con los vuelos que NO tienen avión asignado
    sinAsignar = []
    i = 0
    while i < len(flights):
        if flights[i].aircraft == "":
            sinAsignar.append(flights[i])
        i = i + 1
    return sinAsignar


# test section
if __name__ == "__main__":
    flight = Flight("A11", "LEBL", "EGLL", "12:30", "14:30", 135)
    PrintFlight(flight)
    print(FlightDuration(flight))

    print("--- Cargamos el fichero ---")
    flights = LoadFlights("operations.txt")
    PrintFlights(flights)

    print("--- Fichero que no existe ---")
    print(LoadFlights("noexiste.txt"))

    print("--- Añadimos A11 y eliminamos el 100 ---")
    AddFlight(flights, flight)
    print(RemoveFlight(flights, "100"))
    print(RemoveFlight(flights, "999"))     # no existe: devuelve -1

    print("--- Guardamos y volvemos a cargar ---")
    SaveFlights(flights, "prueba_vuelos.txt")
    PrintFlights(LoadFlights("prueba_vuelos.txt"))

    print("--- Asignados / sin asignar ---")
    flights[0].aircraft = "OY-PSA"         # asignamos a mano un vuelo para probar
    print(len(AssignedFlights(flights)), "asignados,", len(UnassignedFlights(flights)), "sin asignar")
    
    print("--- Ordenar por hora de salida ---")
    desordenados = [Flight("X3", "LEBL", "EGLL", "18:00", "20:00", 100),
                    Flight("X1", "LEBL", "EGLL", "06:00", "08:00", 100),
                    Flight("X2", "LEBL", "EGLL", "12:00", "14:00", 100)]
    PrintFlights(SortByDeparture(desordenados))       # X1, X2, X3
    PrintFlight(flights[0])
    flights[0].delay = 30
    ResetAssignments(flights)
    print("Después de reiniciar:", len(AssignedFlights(flights)), "asignados, retraso", flights[0].delay)

 # airline.py
# Clase Airline: asignación de aviones a vuelos, posiciones al final del día
# y gráficos.

import matplotlib.pyplot as plt
from aircraft import *
from flight import *
from airport import *


class Airline:
    def __init__(self, name, fleet, operations, airports):  #importante esta classe para poder clasificar cada uno de los vuelos de aerolineas de manera optima
        self.name = name                # texto
        self.fleet = fleet              # lista de Aircraft
        self.operations = operations    # lista de Flight
        self.airports = airports        # lista de Airport (para el mapa)


def PrintAirline(airline):
    # Escribe en consola los datos de la aerolínea
    print("Aerolínea:", airline.name)
    print("Flota:")
    PrintAircrafts(airline.fleet)
    print("Vuelos:")
    PrintFlights(airline.operations)
    print("Aeropuertos:", len(airline.airports))


# ------------------------------------------------------------------
#  ASIGNACIÓN DE AVIONES A VUELOS
# ------------------------------------------------------------------

def ArrivalMinutes(flight):
    # Minuto del día en que llega el vuelo (puede pasar de 24*60 si llega
    # después de medianoche)
    return TimeToMinutes(flight.departureTime) + FlightDuration(flight)


def AssignmentA(airline):
    # Algoritmo A: cada avión hace como mucho UN vuelo al día.
    # Recorremos los vuelos y, para cada uno, buscamos un avión libre,
    # con capacidad suficiente y que empiece el día en el aeropuerto de salida.
    # Devuelve el número de vuelos asignados.
    ResetAssignments(airline.operations)

    # usado[j] es True si el avión j ya tiene un vuelo
    usado = [False] * len(airline.fleet)
    asignados = 0

    i = 0
    while i < len(airline.operations):
        vuelo = airline.operations[i]
        j = 0
        encontrado = False
        while j < len(airline.fleet) and not encontrado:
            avion = airline.fleet[j]
            if (not usado[j] and avion.capacity >= vuelo.passengers
                    and avion.airport == vuelo.departureAirport):
                vuelo.aircraft = avion.callsign
                usado[j] = True
                encontrado = True
                asignados = asignados + 1
            j = j + 1
        i = i + 1
    return asignados


def AssignmentB(airline):
    # Algoritmo B: cada avión puede hacer hasta DOS vuelos al día.
    # Para que un avión haga un segundo vuelo:
    #   - el segundo vuelo sale del aeropuerto donde llegó el primero
    #   - hay al menos 2 horas (120 min) entre la llegada del primero y la salida del segundo
    #   - el avión tiene capacidad suficiente
    # Para cada vuelo primero intentamos encadenarlo con un avión que ya ha volado
    # (así dejamos libres los aviones que aún no han volado) y, si no hay ninguno,
    # buscamos un avión que aún no haya volado y esté en el aeropuerto de salida.
    # Devuelve el número de vuelos asignados.
    ResetAssignments(airline.operations)

    numVuelos = [0] * len(airline.fleet)      # vuelos hechos por cada avión
    ultimoVuelo = [None] * len(airline.fleet) # último vuelo asignado a cada avión
    asignados = 0

    i = 0
    while i < len(airline.operations):
        vuelo = airline.operations[i]
        salida = TimeToMinutes(vuelo.departureTime)

        # 1) Buscamos un avión que ya ha hecho un vuelo y puede encadenar este
        j = 0
        encontrado = False
        while j < len(airline.fleet) and not encontrado:
            avion = airline.fleet[j]
            if numVuelos[j] == 1 and avion.capacity >= vuelo.passengers:
                anterior = ultimoVuelo[j]
                if (anterior.arrivalAirport == vuelo.departureAirport
                        and salida >= ArrivalMinutes(anterior) + 120):
                    encontrado = True
            if not encontrado:
                j = j + 1

        # 2) Si no hay, buscamos un avión que todavía no ha volado
        if not encontrado:
            j = 0
            while j < len(airline.fleet) and not encontrado:
                avion = airline.fleet[j]
                if (numVuelos[j] == 0 and avion.capacity >= vuelo.passengers
                        and avion.airport == vuelo.departureAirport):
                    encontrado = True
                if not encontrado:
                    j = j + 1

        if encontrado:
            vuelo.aircraft = airline.fleet[j].callsign
            numVuelos[j] = numVuelos[j] + 1
            ultimoVuelo[j] = vuelo
            asignados = asignados + 1
        i = i + 1
    return asignados


def FlightsOfAircraft(airline, callsign):
    # Devuelve la lista de vuelos asignados al avión con ese callsign
    vuelos = []
    i = 0
    while i < len(airline.operations):
        if airline.operations[i].aircraft == callsign:
            vuelos.append(airline.operations[i])
        i = i + 1
    return vuelos


# ------------------------------------------------------------------
#  POSICIÓN DE LOS AVIONES AL FINAL DEL DÍA
# ------------------------------------------------------------------

def EndOfDayFleet(airline):
    # Devuelve una lista NUEVA de aviones con el aeropuerto donde acaba cada uno
    # (llegada de su último vuelo, o el aeropuerto inicial si no ha volado).
    # La flota original no se modifica.
    nuevaFlota = []
    j = 0
    while j < len(airline.fleet):
        avion = airline.fleet[j]
        vuelos = FlightsOfAircraft(airline, avion.callsign)
        aeropuerto = avion.airport
        ultimaLlegada = -1
        k = 0
        while k < len(vuelos):
            if ArrivalMinutes(vuelos[k]) > ultimaLlegada:
                ultimaLlegada = ArrivalMinutes(vuelos[k])
                aeropuerto = vuelos[k].arrivalAirport
            k = k + 1
        nuevaFlota.append(Aircraft(avion.callsign, avion.type, avion.capacity, aeropuerto))
        j = j + 1
    return nuevaFlota


def SaveEndOfDay(airline, filename):
    # Genera el fichero de aviones para el día siguiente
    SaveAircrafts(EndOfDayFleet(airline), filename)


# ------------------------------------------------------------------
#  GRÁFICOS
# ------------------------------------------------------------------

def FlightsPerHour(flights, soloAsignados):
    # Devuelve una lista de 24 números: cuántos vuelos están en el aire
    # en cada franja de una hora. Si soloAsignados es True, solo se cuentan
    # los vuelos que tienen avión asignado.
    counts = [0] * 24
    i = 0
    while i < len(flights):
        f = flights[i]
        if not soloAsignados or f.aircraft != "":
            start = TimeToMinutes(f.departureTime)
            end = start + FlightDuration(f)
            h = 0
            while h < 48:      # 48 franjas por si el vuelo pasa la medianoche
                if start < (h + 1) * 60 and end > h * 60:
                    counts[h % 24] = counts[h % 24] + 1
                h = h + 1
        i = i + 1
    return counts


def HourLabels():
    # Etiquetas "0:00", "1:00", ... "23:00" para el eje X
    hours = []
    h = 0
    while h < 24:
        hours.append(str(h) + ":00")
        h = h + 1
    return hours


def PlotFlights(airline):
    # Gráfico de barras con los vuelos programados en el aire en cada hora
    plt.bar(HourLabels(), FlightsPerHour(airline.operations, False))
    plt.title("Vuelos en el aire por hora - " + airline.name)
    plt.xlabel("Hora")
    plt.ylabel("Número de vuelos")
    plt.xticks(rotation=90)
    plt.show()


def PlotComparison(airline):
    # Compara, para cada hora, los vuelos programados con los vuelos
    # asignados por el algoritmo A y por el algoritmo B.
    # Al acabar deja las asignaciones como estaban antes.

    # Guardamos las asignaciones actuales para recuperarlas al final
    guardado = []
    i = 0
    while i < len(airline.operations):
        guardado.append(airline.operations[i].aircraft)
        i = i + 1

    programados = FlightsPerHour(airline.operations, False)
    totalA = AssignmentA(airline)
    conA = FlightsPerHour(airline.operations, True)
    totalB = AssignmentB(airline)
    conB = FlightsPerHour(airline.operations, True)

    # Recuperamos las asignaciones de antes
    i = 0
    while i < len(airline.operations):
        airline.operations[i].aircraft = guardado[i]
        i = i + 1

    # Tres barras por hora, una al lado de otra
    x1 = []
    x2 = []
    x3 = []
    h = 0
    while h < 24:
        x1.append(h - 0.27)
        x2.append(h)
        x3.append(h + 0.27)
        h = h + 1
    plt.figure(figsize=(12, 5))
    plt.bar(x1, programados, width=0.27, color="lightgray",
            label="Programados (" + str(len(airline.operations)) + ")")
    plt.bar(x2, conA, width=0.27, color="tab:blue", label="Algoritmo A (" + str(totalA) + ")")
    plt.bar(x3, conB, width=0.27, color="tab:orange", label="Algoritmo B (" + str(totalB) + ")")
    plt.xticks(range(24), HourLabels(), rotation=90)
    plt.title("Vuelos en el aire por hora: programados vs asignados - " + airline.name)
    plt.xlabel("Hora")
    plt.ylabel("Número de vuelos")
    plt.legend()
    plt.tight_layout()
    plt.show()


def PlotRoutes(airline, callsign):
    # Dibuja en un mapa (longitud en X, latitud en Y) las rutas asignadas.
    # Si callsign es "" se dibujan las rutas de todos los aviones.
    # Devuelve el número de vuelos dibujados, o -1 si falta algún aeropuerto
    # en la lista de aeropuertos.
    colores = ["tab:blue", "tab:orange", "tab:green", "tab:red", "tab:purple",
               "tab:brown", "tab:pink", "tab:olive", "tab:cyan", "black"]
    plt.figure(figsize=(9, 8))

    # Todos los aeropuertos en gris, con su nombre
    i = 0
    while i < len(airline.airports):
        a = airline.airports[i]
        plt.plot(a.longitude, a.latitude, "o", color="gray")
        plt.text(a.longitude + 0.4, a.latitude + 0.3, a.code, fontsize=8)
        i = i + 1

    dibujados = 0
    faltaAeropuerto = False
    j = 0
    while j < len(airline.fleet):
        avion = airline.fleet[j]
        if callsign == "" or callsign == avion.callsign:
            color = colores[j % len(colores)]
            vuelos = FlightsOfAircraft(airline, avion.callsign)
            primero = True
            k = 0
            while k < len(vuelos):
                v = vuelos[k]
                p1 = FindAirport(airline.airports, v.departureAirport)
                p2 = FindAirport(airline.airports, v.arrivalAirport)
                if p1 == -1 or p2 == -1:
                    faltaAeropuerto = True
                else:
                    a1 = airline.airports[p1]
                    a2 = airline.airports[p2]
                    # Flecha desde la salida hasta la llegada. La dibujamos un poco
                    # curvada para que la ida y la vuelta no queden una encima de otra.
                    plt.annotate("", xy=(a2.longitude, a2.latitude),
                                 xytext=(a1.longitude, a1.latitude),
                                 arrowprops=dict(arrowstyle="->", color=color, lw=2,
                                                 connectionstyle="arc3,rad=0.1"))
                    # Texto en medio de la ruta con el número de vuelo
                    plt.text((a1.longitude + a2.longitude) / 2, (a1.latitude + a2.latitude) / 2,
                             v.ID, color=color, fontsize=8)
                    if primero:
                        # Punto invisible solo para que salga en la leyenda
                        plt.plot([], [], color=color, lw=2, label=avion.callsign)
                        primero = False
                    dibujados = dibujados + 1
                k = k + 1
        j = j + 1

    if callsign == "":
        plt.title("Rutas de todos los aviones - " + airline.name)
    else:
        plt.title("Rutas del avión " + callsign)
    plt.xlabel("Longitud (º)")
    plt.ylabel("Latitud (º)")
    plt.grid(True, alpha=0.3)
    if dibujados > 0:
        plt.legend()
    plt.show()
    if faltaAeropuerto:
        return -1
    return dibujados


def GenerateKML(airline, callsign, filename):
    # Crea un fichero KML con las rutas asignadas para verlas en Google Earth.
    # Si callsign es "" se incluyen todos los aviones.
    # Devuelve el número de rutas escritas, o -1 si no se ha podido crear el fichero.
    colores = ["ffb4771f", "ff0e7fff", "ff2ca02c", "ff2827d6", "ffbd6794",
               "ff4b568c", "ffc277e3", "ff22bdbc"]     # formato KML: aabbggrr
    try:
        F = open(filename, "w")
    except:
        return -1
    F.write('<?xml version="1.0" encoding="UTF-8"?>\n')
    F.write('<kml xmlns="http://www.opengis.net/kml/2.2">\n<Document>\n')
    F.write("<name>Rutas " + airline.name + "</name>\n")

    # Un punto (chincheta) para cada aeropuerto
    i = 0
    while i < len(airline.airports):
        a = airline.airports[i]
        F.write("<Placemark><name>" + a.code + "</name><Point><coordinates>" +
                str(a.longitude) + "," + str(a.latitude) + "</coordinates></Point></Placemark>\n")
        i = i + 1

    # Una línea para cada vuelo asignado
    escritas = 0
    j = 0
    while j < len(airline.fleet):
        avion = airline.fleet[j]
        if callsign == "" or callsign == avion.callsign:
            vuelos = FlightsOfAircraft(airline, avion.callsign)
            k = 0
            while k < len(vuelos):
                v = vuelos[k]
                p1 = FindAirport(airline.airports, v.departureAirport)
                p2 = FindAirport(airline.airports, v.arrivalAirport)
                if p1 != -1 and p2 != -1:
                    a1 = airline.airports[p1]
                    a2 = airline.airports[p2]
                    F.write("<Placemark><name>" + avion.callsign + " - vuelo " + v.ID + "</name>\n")
                    F.write("<Style><LineStyle><color>" + colores[j % len(colores)] +
                            "</color><width>3</width></LineStyle></Style>\n")
                    F.write("<LineString><tessellate>1</tessellate><coordinates>" +
                            str(a1.longitude) + "," + str(a1.latitude) + " " +
                            str(a2.longitude) + "," + str(a2.latitude) +
                            "</coordinates></LineString></Placemark>\n")
                    escritas = escritas + 1
                k = k + 1
        j = j + 1
    F.write("</Document>\n</kml>\n")
    F.close()
    return escritas


# test section
if __name__ == "__main__":
    # Prueba con datos escritos a mano
    aircrafts = []
    aircrafts.append(Aircraft("AAAA", "A220-100", 135, "LEBL"))
    aircrafts.append(Aircraft("BBBB", "A230-100", 200, "EGLL"))
    flights = []
    flights.append(Flight("A11", "LEBL", "EGLL", "12:30", "14:30", 100))
    flights.append(Flight("A12", "EGLL", "LEBL", "16:30", "18:30", 150))  # cabe en BBBB
    flights.append(Flight("A13", "EGLL", "LEBL", "17:00", "19:00", 100))  # 2h30 después de llegar A11: en B lo puede hacer AAAA
    airline = Airline("Prueba", aircrafts, flights, LoadAirports("Airports.txt"))
    print("A asigna", AssignmentA(airline), "vuelos")
    PrintFlights(airline.operations)
    print("B asigna", AssignmentB(airline), "vuelos")
    PrintFlights(airline.operations)
    print("Final del día:")
    PrintAircrafts(EndOfDayFleet(airline))

    # Ahora con los datos de los ficheros
    airline = Airline("Mi aerolínea", LoadAircrafts("Aircrafts.txt"),
                      LoadFlights("operations.txt"), LoadAirports("Airports.txt"))
    PrintAirline(airline)

    print("\n===== Algoritmo A =====")
    print(AssignmentA(airline), "vuelos asignados")
    print("Asignados:")
    PrintFlights(AssignedFlights(airline.operations))
    print("Sin asignar:")
    PrintFlights(UnassignedFlights(airline.operations))

    print("\n===== Algoritmo B =====")
    print(AssignmentB(airline), "vuelos asignados")
    print("Asignados:")
    PrintFlights(AssignedFlights(airline.operations))
    print("Sin asignar:")
    PrintFlights(UnassignedFlights(airline.operations))
    print("Vuelos de OY-PSC:")
    PrintFlights(FlightsOfAircraft(airline, "OY-PSC"))

    print("\n===== Aviones al final del día (algoritmo B) =====")
    SaveEndOfDay(airline, "prueba_fin_dia.txt")
    PrintAircrafts(LoadAircrafts("prueba_fin_dia.txt"))

    # Gráficos
    PlotFlights(airline)
    PlotComparison(airline)
    print(PlotRoutes(airline, "OY-PSC"))
    print(PlotRoutes(airline, ""))
    print(GenerateKML(airline, "", "prueba_rutas.kml"), "rutas en el KML")


# airline.py
# Clase Airline: asignación de aviones a vuelos (algoritmos A, B, C y D),
# posiciones al final del día, beneficios, gráficos, plan del día en PDF
# y las funciones extra de la versión 4.

import math
import matplotlib.pyplot as plt
from aircraft import *
from flight import *
from airport import *
from costs import *


class Airline:
    def __init__(self, name, fleet, operations, airports):  # importante esta clase para poder clasificar cada uno de los vuelos de la aerolínea de manera óptima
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

def AssignmentA(airline):
    # Algoritmo A: cada avión hace como mucho UN vuelo al día.
    # Recorremos los vuelos y, para cada uno, buscamos un avión libre,
    # con capacidad suficiente y que empiece el día en el aeropuerto de salida.
    # Devuelve el número de vuelos asignados.
    ResetAssignments(airline.operations)

    # usado[j] es True si el avión j ya tiene un vuelo
    usado = [False] * len(airline.fleet)
    asignados = 0

    # Recorremos los vuelos por orden de hora de salida, así el resultado no
    # depende del orden en que estén escritos en el fichero
    ordenados = SortByDeparture(airline.operations)
    i = 0
    while i < len(ordenados):
        vuelo = ordenados[i]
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

    # Recorremos los vuelos por orden de hora de salida, así el resultado no
    # depende del orden en que estén escritos en el fichero
    ordenados = SortByDeparture(airline.operations)
    i = 0
    while i < len(ordenados):
        vuelo = ordenados[i]
        salida = DepartureMinutes(vuelo)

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


def AssignmentC(airline, maxDelay):
    # Algoritmo C: como el B (hasta DOS vuelos por avión) pero, si un vuelo no se
    # puede asignar, se intenta RETRASAR su salida para que cumpla las 2 horas
    # después de la llegada de otro vuelo al mismo aeropuerto.
    # maxDelay es el retraso máximo permitido (en minutos).
    # Para cada vuelo:
    #   1) encadenarlo sin retraso con un avión que ya ha volado
    #   2) si no, usar un avión que aún no ha volado y está en el aeropuerto
    #   3) si no, encadenarlo CON retraso (el menor retraso posible, <= maxDelay)
    # Devuelve el número de vuelos asignados.
    ResetAssignments(airline.operations)

    numVuelos = [0] * len(airline.fleet)      # vuelos hechos por cada avión
    ultimoVuelo = [None] * len(airline.fleet) # último vuelo asignado a cada avión
    asignados = 0

    # Recorremos los vuelos por orden de hora de salida, así el resultado no
    # depende del orden en que estén escritos en el fichero
    ordenados = SortByDeparture(airline.operations)
    i = 0
    while i < len(ordenados):
        vuelo = ordenados[i]
        salida = DepartureMinutes(vuelo)
        retraso = 0

        # 1) Avión que ya ha volado y puede encadenar este vuelo sin retraso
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

        # 2) Avión que todavía no ha volado y está en el aeropuerto de salida
        if not encontrado:
            j = 0
            while j < len(airline.fleet) and not encontrado:
                avion = airline.fleet[j]
                if (numVuelos[j] == 0 and avion.capacity >= vuelo.passengers
                        and avion.airport == vuelo.departureAirport):
                    encontrado = True
                if not encontrado:
                    j = j + 1

        # 3) Avión que ya ha volado, retrasando la salida lo mínimo posible
        if not encontrado:
            mejor = -1               # posición del mejor avión encontrado
            menorRetraso = maxDelay + 1
            k = 0
            while k < len(airline.fleet):
                avion = airline.fleet[k]
                if numVuelos[k] == 1 and avion.capacity >= vuelo.passengers:
                    anterior = ultimoVuelo[k]
                    if anterior.arrivalAirport == vuelo.departureAirport:
                        necesario = ArrivalMinutes(anterior) + 120 - salida
                        if necesario < menorRetraso:
                            menorRetraso = necesario
                            mejor = k
                k = k + 1
            if mejor != -1:
                j = mejor
                retraso = menorRetraso
                encontrado = True

        if encontrado:
            vuelo.aircraft = airline.fleet[j].callsign
            vuelo.delay = retraso
            numVuelos[j] = numVuelos[j] + 1
            ultimoVuelo[j] = vuelo
            asignados = asignados + 1
        i = i + 1
    return asignados


def AssignmentD(airline, maxDelay, costs):
    # Algoritmo D (versión 4): mismas reglas que el C (hasta dos vuelos por avión y
    # retrasos de como mucho maxDelay minutos), pero pensando en el BENEFICIO:
    #   - Los vuelos que darían pérdidas (FlightEconomics < 0) no se hacen.
    #   - Cuando varios aviones pueden hacer un vuelo, se escoge el de MENOR
    #     capacidad que quepa ("el que mejor se ajusta"). Así los aviones grandes
    #     quedan libres para los vuelos con más pasajeros.
    # Devuelve el número de vuelos asignados.
    ResetAssignments(airline.operations)

    numVuelos = [0] * len(airline.fleet)      # vuelos hechos por cada avión
    ultimoVuelo = [None] * len(airline.fleet) # último vuelo asignado a cada avión
    asignados = 0

    ordenados = SortByDeparture(airline.operations)
    i = 0
    while i < len(ordenados):
        vuelo = ordenados[i]
        salida = DepartureMinutes(vuelo)

        # Si el vuelo pierde dinero no lo asignamos
        if FlightEconomics(airline, vuelo, costs)[4] >= 0:
            mejor = -1          # posición del avión escogido (-1 = ninguno)
            retraso = 0

            # 1) Avión que ya ha volado y puede encadenar el vuelo sin retraso:
            #    de todos los que sirven, el de menor capacidad
            j = 0
            while j < len(airline.fleet):
                avion = airline.fleet[j]
                if numVuelos[j] == 1 and avion.capacity >= vuelo.passengers:
                    anterior = ultimoVuelo[j]
                    if (anterior.arrivalAirport == vuelo.departureAirport
                            and salida >= ArrivalMinutes(anterior) + 120):
                        if mejor == -1 or avion.capacity < airline.fleet[mejor].capacity:
                            mejor = j
                j = j + 1

            # 2) Avión que aún no ha volado y está en el aeropuerto: el de menor capacidad
            if mejor == -1:
                j = 0
                while j < len(airline.fleet):
                    avion = airline.fleet[j]
                    if (numVuelos[j] == 0 and avion.capacity >= vuelo.passengers
                            and avion.airport == vuelo.departureAirport):
                        if mejor == -1 or avion.capacity < airline.fleet[mejor].capacity:
                            mejor = j
                    j = j + 1

            # 3) Avión que ya ha volado, retrasando el vuelo lo mínimo posible
            #    (si hay empate en el retraso, el de menor capacidad)
            if mejor == -1:
                j = 0
                while j < len(airline.fleet):
                    avion = airline.fleet[j]
                    if numVuelos[j] == 1 and avion.capacity >= vuelo.passengers:
                        anterior = ultimoVuelo[j]
                        if anterior.arrivalAirport == vuelo.departureAirport:
                            necesario = ArrivalMinutes(anterior) + 120 - salida
                            if necesario <= maxDelay:
                                if mejor == -1 or necesario < retraso:
                                    mejor = j
                                    retraso = necesario
                                elif (necesario == retraso and
                                      avion.capacity < airline.fleet[mejor].capacity):
                                    mejor = j
                    j = j + 1

            if mejor != -1:
                vuelo.aircraft = airline.fleet[mejor].callsign
                vuelo.delay = retraso
                numVuelos[mejor] = numVuelos[mejor] + 1
                ultimoVuelo[mejor] = vuelo
                asignados = asignados + 1
        i = i + 1
    return asignados


def RunAlgorithm(airline, letra, maxDelay, costs):
    # Ejecuta el algoritmo "A", "B", "C" o "D". Devuelve el número de vuelos asignados.
    # maxDelay solo lo usan C y D, y costs solo lo usa D.
    if letra == "A":
        return AssignmentA(airline)
    elif letra == "B":
        return AssignmentB(airline)
    elif letra == "C":
        return AssignmentC(airline, maxDelay)
    else:
        return AssignmentD(airline, maxDelay, costs)


def GetAssignments(airline):
    # Devuelve una copia de las asignaciones actuales: para cada vuelo, [avión, retraso].
    # Sirve para guardarlas antes de probar otros algoritmos y recuperarlas después.
    copia = []
    i = 0
    while i < len(airline.operations):
        copia.append([airline.operations[i].aircraft, airline.operations[i].delay])
        i = i + 1
    return copia


def SetAssignments(airline, copia):
    # Vuelve a poner las asignaciones guardadas con GetAssignments
    i = 0
    while i < len(airline.operations):
        airline.operations[i].aircraft = copia[i][0]
        airline.operations[i].delay = copia[i][1]
        i = i + 1


def FlightsOfAircraft(airline, callsign):
    # Devuelve la lista de vuelos asignados al avión con ese callsign,
    # ordenados por hora de salida
    vuelos = []
    i = 0
    while i < len(airline.operations):
        if airline.operations[i].aircraft == callsign:
            vuelos.append(airline.operations[i])
        i = i + 1
    return SortByDeparture(vuelos)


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
            start = DepartureMinutes(f)      # tiene en cuenta el retraso
            end = ArrivalMinutes(f)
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


def PlotComparison(airline, maxDelay, costs):
    # Compara, para cada hora, los vuelos programados con los vuelos
    # asignados por los algoritmos A, B, C y D.
    # Al acabar deja las asignaciones como estaban antes.
    guardado = GetAssignments(airline)

    letras = ["A", "B", "C", "D"]
    colores = ["tab:blue", "tab:orange", "tab:green", "tab:purple"]
    series = [FlightsPerHour(airline.operations, False)]     # la primera: programados
    nombres = ["Programados (" + str(len(airline.operations)) + ")"]
    i = 0
    while i < 4:
        total = RunAlgorithm(airline, letras[i], maxDelay, costs)
        series.append(FlightsPerHour(airline.operations, True))
        nombres.append("Algoritmo " + letras[i] + " (" + str(total) + ")")
        i = i + 1

    SetAssignments(airline, guardado)

    # Cinco barras por hora, una al lado de otra (anchura 0.16 cada una)
    plt.figure(figsize=(14, 5))
    s = 0
    while s < 5:
        x = []
        h = 0
        while h < 24:
            x.append(h - 0.32 + s * 0.16)
            h = h + 1
        if s == 0:
            color = "lightgray"
        else:
            color = colores[s - 1]
        plt.bar(x, series[s], width=0.16, color=color, label=nombres[s])
        s = s + 1
    plt.xticks(range(24), HourLabels(), rotation=90)
    plt.title("Vuelos en el aire por hora: programados vs asignados - " + airline.name)
    plt.xlabel("Hora")
    plt.ylabel("Número de vuelos")
    plt.legend()
    plt.tight_layout()
    plt.show()


def DrawRoutes(airline, callsign):
    # Dibuja en el gráfico actual (longitud en X, latitud en Y) los aeropuertos y
    # las rutas asignadas. Si callsign es "" se dibujan las de todos los aviones.
    # Devuelve el número de vuelos dibujados, o -1 si falta algún aeropuerto
    # en la lista de aeropuertos.
    colores = ["tab:blue", "tab:orange", "tab:green", "tab:red", "tab:purple",
               "tab:brown", "tab:pink", "tab:olive", "tab:cyan", "black"]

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
                    # Número de vuelo a 1/3 del camino desde la salida (así la ida y
                    # la vuelta entre dos aeropuertos no se escriben en el mismo sitio)
                    plt.text(a1.longitude + (a2.longitude - a1.longitude) / 3,
                             a1.latitude + (a2.latitude - a1.latitude) / 3,
                             v.ID, color=color, fontsize=8, fontweight="bold")
                    if primero:
                        # Punto invisible solo para que salga en la leyenda
                        plt.plot([], [], color=color, lw=2, label=avion.callsign)
                        primero = False
                    dibujados = dibujados + 1
                k = k + 1
        j = j + 1

    plt.xlabel("Longitud (º)")
    plt.ylabel("Latitud (º)")
    plt.grid(True, alpha=0.3)
    if dibujados > 0:
        plt.legend(fontsize=8)
    if faltaAeropuerto:
        return -1
    return dibujados


def PlotRoutes(airline, callsign):
    # Muestra en una ventana el mapa con las rutas (ver DrawRoutes)
    plt.figure(figsize=(9, 8))
    resultado = DrawRoutes(airline, callsign)
    if callsign == "":
        plt.title("Rutas de todos los aviones - " + airline.name)
    else:
        plt.title("Rutas del avión " + callsign)
    plt.show()
    return resultado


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

    # Punto de vista inicial: Google Earth se abre mirando al centro de todos los
    # aeropuertos (media de latitudes y longitudes) desde 4000 km de altura
    if len(airline.airports) > 0:
        sumaLat = 0
        sumaLon = 0
        i = 0
        while i < len(airline.airports):
            sumaLat = sumaLat + airline.airports[i].latitude
            sumaLon = sumaLon + airline.airports[i].longitude
            i = i + 1
        F.write("<LookAt><longitude>" + str(sumaLon / len(airline.airports)) + "</longitude>" +
                "<latitude>" + str(sumaLat / len(airline.airports)) + "</latitude>" +
                "<range>4000000</range><tilt>0</tilt><heading>0</heading></LookAt>\n")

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




# ------------------------------------------------------------------
#  BENEFICIOS
# ------------------------------------------------------------------

def FlightEconomics(airline, flight, costs):
    # Devuelve [ingresos, tripulación, combustible, tasas, beneficio] de un vuelo:
    #   ingresos    = pasajeros * TICKET
    #   tripulación = SALARY (fijo por vuelo)
    #   combustible = FUELPERMINUTE * minutos de vuelo
    #   tasas       = tasa del aeropuerto de salida + tasa del de llegada
    # (así un avión que va de A a B y de B a C paga la tasa de A, dos veces la de B y la de C)
    ingresos = flight.passengers * costs.ticket
    tripulacion = costs.salary
    combustible = costs.fuelPerMinute * FlightDuration(flight)
    tasas = GetTax(airline.airports, flight.departureAirport) + \
            GetTax(airline.airports, flight.arrivalAirport)
    beneficio = ingresos - tripulacion - combustible - tasas
    return [ingresos, tripulacion, combustible, tasas, beneficio]


def ComputeBenefits(airline, costs):
    # Calcula el resultado económico del día con la asignación actual.
    # Solo cuentan los vuelos asignados (los no asignados no se hacen).
    # Devuelve la lista:
    # [vuelos, pasajeros, ingresos, tripulación, combustible, tasas, costes totales, beneficio]
    vuelos = 0
    pasajeros = 0
    ingresos = 0
    tripulacion = 0
    combustible = 0
    tasas = 0
    i = 0
    while i < len(airline.operations):
        f = airline.operations[i]
        if f.aircraft != "":
            e = FlightEconomics(airline, f, costs)
            vuelos = vuelos + 1
            pasajeros = pasajeros + f.passengers
            ingresos = ingresos + e[0]
            tripulacion = tripulacion + e[1]
            combustible = combustible + e[2]
            tasas = tasas + e[3]
        i = i + 1
    costesTotales = tripulacion + combustible + tasas
    return [vuelos, pasajeros, ingresos, tripulacion, combustible, tasas,
            costesTotales, ingresos - costesTotales]


def CompareBenefits(airline, costs, maxDelay):
    # Calcula los beneficios con los algoritmos A, B, C y D.
    # Devuelve una lista con los cuatro resultados de ComputeBenefits.
    # Al acabar deja las asignaciones como estaban antes.
    guardado = GetAssignments(airline)
    resultados = []
    letras = ["A", "B", "C", "D"]
    i = 0
    while i < 4:
        RunAlgorithm(airline, letras[i], maxDelay, costs)
        resultados.append(ComputeBenefits(airline, costs))
        i = i + 1
    SetAssignments(airline, guardado)
    return resultados


def PrintBenefits(resultados):
    # Escribe en consola la tabla de beneficios de los cuatro algoritmos
    nombres = ["Vuelos asignados", "Pasajeros", "Ingresos", "Tripulación",
               "Combustible", "Tasas aeropuerto", "Costes totales", "BENEFICIO"]
    print("                              A            B            C            D")
    i = 0
    while i < len(nombres):
        linea = nombres[i]
        while len(linea) < 18:
            linea = linea + " "
        j = 0
        while j < len(resultados):
            valor = str(round(resultados[j][i]))
            while len(valor) < 13:
                valor = " " + valor
            linea = linea + valor
            j = j + 1
        print(linea)
        i = i + 1


def PlotBenefits(airline, costs, maxDelay):
    # Gráfico de barras con ingresos, costes y beneficio de cada algoritmo
    r = CompareBenefits(airline, costs, maxDelay)
    letras = ["A", "B", "C", "D"]
    ingresos = []
    costes = []
    beneficios = []
    x1 = []
    x2 = []
    x3 = []
    etiquetas = []
    i = 0
    while i < 4:
        ingresos.append(r[i][2])
        costes.append(r[i][6])
        beneficios.append(r[i][7])
        x1.append(i - 0.27)
        x2.append(i)
        x3.append(i + 0.27)
        etiquetas.append("Algoritmo " + letras[i] + "\n(" + str(r[i][0]) + " vuelos)")
        i = i + 1
    plt.figure(figsize=(10, 6))
    plt.bar(x1, ingresos, width=0.27, color="tab:blue", label="Ingresos")
    plt.bar(x2, costes, width=0.27, color="tab:red", label="Costes")
    plt.bar(x3, beneficios, width=0.27, color="tab:green", label="Beneficio")
    # Escribimos el valor encima de cada barra de beneficio
    i = 0
    while i < 4:
        plt.text(x3[i], beneficios[i], str(round(beneficios[i])) + " €",
                 ha="center", va="bottom", fontsize=9, fontweight="bold")
        i = i + 1
    plt.xticks([0, 1, 2, 3], etiquetas)
    plt.axhline(0, color="black", lw=0.8)
    plt.ylabel("Euros")
    plt.title("Ingresos, costes y beneficio del día - " + airline.name)
    plt.legend()
    plt.tight_layout()
    plt.show()


# ------------------------------------------------------------------
#  PLAN DEL DÍA DE UN AVIÓN EN PDF
# ------------------------------------------------------------------

def GeneratePDF(airline, callsign, costs, algoritmo, filename):
    # Crea un PDF (una hoja A4) con el plan del día del avión: datos del avión,
    # tabla de vuelos, línea de tiempo, resultado económico y mapa de rutas.
    # Devuelve el número de vuelos del plan, 0 si el avión no tiene vuelos
    # (y entonces no se crea el PDF) o -1 si el avión no existe o no se puede guardar.
    avion = None
    j = 0
    while j < len(airline.fleet):
        if airline.fleet[j].callsign == callsign:
            avion = airline.fleet[j]
        j = j + 1
    if avion == None:
        return -1
    vuelos = FlightsOfAircraft(airline, callsign)
    if len(vuelos) == 0:
        return 0

    # Aeropuerto donde acaba el día
    final = avion.airport
    fin = EndOfDayFleet(airline)
    j = 0
    while j < len(fin):
        if fin[j].callsign == callsign:
            final = fin[j].airport
        j = j + 1

    fig = plt.figure(figsize=(8.27, 11.69))       # tamaño A4 en pulgadas

    # --- Título y datos del avión ---
    fig.text(0.5, 0.955, "Plan del día - avión " + callsign, ha="center",
             fontsize=20, fontweight="bold", color="#1f4e79")
    fig.text(0.5, 0.932, airline.name + "  -  asignación con el algoritmo " + algoritmo,
             ha="center", fontsize=11, color="gray")
    fig.text(0.08, 0.895, "Tipo: " + avion.type + "     Capacidad: " + str(avion.capacity) +
             " asientos     Vuelos hoy: " + str(len(vuelos)), fontsize=11)
    fig.text(0.08, 0.875, "Empieza el día en " + avion.airport +
             "     Acaba el día en " + final, fontsize=11)

    # --- Tabla de vuelos ---
    fig.text(0.08, 0.84, "Vuelos", fontsize=13, fontweight="bold", color="#1f4e79")
    filas = []
    k = 0
    while k < len(vuelos):
        v = vuelos[k]
        retraso = "-"
        if v.delay > 0:
            retraso = "+" + str(v.delay) + " min"
        ocupacion = str(round(100 * v.passengers / avion.capacity)) + " %"
        filas.append([v.ID, v.departureAirport + " -> " + v.arrivalAirport, v.departureTime,
                      MinutesToTime(DepartureMinutes(v)), MinutesToTime(ArrivalMinutes(v)),
                      retraso, str(FlightDuration(v)) + " min",
                      str(v.passengers) + " (" + ocupacion + ")"])
        k = k + 1
    ax = fig.add_axes([0.08, 0.72, 0.84, 0.11])
    ax.axis("off")
    tabla = ax.table(cellText=filas, loc="upper center", cellLoc="center",
                     colLabels=["Vuelo", "Ruta", "Salida\nprogr.", "Salida", "Llegada",
                                "Retraso", "Duración", "Pasajeros"],
                     colWidths=[0.08, 0.19, 0.1, 0.1, 0.1, 0.12, 0.12, 0.19])
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(9)
    tabla.scale(1, 1.8)

    # --- Línea de tiempo del día ---
    fig.text(0.08, 0.68, "Línea de tiempo", fontsize=13, fontweight="bold", color="#1f4e79")
    ax = fig.add_axes([0.08, 0.6, 0.84, 0.06])
    ultimaHora = 24
    k = 0
    while k < len(vuelos):
        v = vuelos[k]
        inicio = DepartureMinutes(v) / 60
        duracion = FlightDuration(v) / 60
        ax.barh(0, duracion, left=inicio, height=0.6, color="tab:blue")
        ax.text(inicio + duracion / 2, 0, v.ID, ha="center", va="center",
                color="white", fontsize=8, fontweight="bold")
        ax.text(inicio, 0.45, v.departureAirport, ha="center", fontsize=7)
        if inicio + duracion > ultimaHora:
            ultimaHora = inicio + duracion
        # Tiempo en tierra hasta el vuelo siguiente
        if k + 1 < len(vuelos):
            llegada = ArrivalMinutes(v) / 60
            siguiente = DepartureMinutes(vuelos[k + 1]) / 60
            ax.barh(0, siguiente - llegada, left=llegada, height=0.3, color="lightgray")
            ax.text((llegada + siguiente) / 2, -0.55, "en tierra en " + v.arrivalAirport,
                    ha="center", fontsize=7, color="gray")
        else:
            ax.text(ArrivalMinutes(v) / 60, 0.45, v.arrivalAirport, ha="center", fontsize=7)
        k = k + 1
    ax.set_xlim(0, ultimaHora)
    ax.set_ylim(-0.8, 0.8)
    ax.set_yticks([])
    marcas = []
    h = 0
    while h <= ultimaHora:
        marcas.append(h)
        h = h + 2
    ax.set_xticks(marcas)
    ax.set_xlabel("Hora del día", fontsize=8)
    ax.tick_params(labelsize=8)

    # --- Resultado económico ---
    fig.text(0.08, 0.53, "Resultado económico", fontsize=13, fontweight="bold", color="#1f4e79")
    filas = []
    total = [0, 0, 0, 0, 0]
    k = 0
    while k < len(vuelos):
        e = FlightEconomics(airline, vuelos[k], costs)
        fila = [vuelos[k].ID]
        n = 0
        while n < 5:
            fila.append(str(round(e[n])) + " €")
            total[n] = total[n] + e[n]
            n = n + 1
        filas.append(fila)
        k = k + 1
    fila = ["TOTAL"]
    n = 0
    while n < 5:
        fila.append(str(round(total[n])) + " €")
        n = n + 1
    filas.append(fila)
    ax = fig.add_axes([0.08, 0.40, 0.84, 0.12])
    ax.axis("off")
    tabla = ax.table(cellText=filas, loc="upper center", cellLoc="center",
                     colLabels=["Vuelo", "Ingresos", "Tripulación", "Combustible",
                                "Tasas", "Beneficio"])
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(9)
    tabla.scale(1, 1.6)
    # Fila del total en negrita y beneficio en verde o rojo
    n = 0
    while n < 6:
        tabla[len(filas), n].set_text_props(fontweight="bold")
        n = n + 1
    k = 1
    while k <= len(filas):
        if k < len(filas):
            valor = FlightEconomics(airline, vuelos[k - 1], costs)[4]
        else:
            valor = total[4]
        if valor >= 0:
            tabla[k, 5].set_text_props(color="green")
        else:
            tabla[k, 5].set_text_props(color="red")
        k = k + 1
    fig.text(0.08, 0.375, "Precio billete: " + str(costs.ticket) + " €   -   Tripulación: " +
             str(costs.salary) + " €/vuelo   -   Combustible: " + str(costs.fuelPerMinute) +
             " €/min", fontsize=8, color="gray")

    # --- Mapa de rutas ---
    fig.text(0.08, 0.345, "Mapa de rutas", fontsize=13, fontweight="bold", color="#1f4e79")
    ax = fig.add_axes([0.1, 0.04, 0.82, 0.29])
    plt.sca(ax)
    DrawRoutes(airline, callsign)

    try:
        fig.savefig(filename)
    except:
        plt.close(fig)
        return -1
    plt.close(fig)
    return len(vuelos)


# ------------------------------------------------------------------
#  VERSIÓN 4: FUNCIONES EXTRA
# ------------------------------------------------------------------

# CO2 que emite un avión como los de la flota por cada minuto de vuelo (kg).
# Un B737/A320 gasta unos 40 kg de combustible por minuto y cada kg de
# combustible quemado produce unos 3,16 kg de CO2.
CO2_PER_MINUTE = 40 * 3.16


def PlotFleetGantt(airline, algoritmo):
    # Diagrama de Gantt de la flota: una fila por avión y una barra por cada vuelo
    # asignado, desde la salida hasta la llegada. Si el vuelo se ha retrasado,
    # el tiempo de retraso se dibuja en rojo rayado antes de la barra.
    # Devuelve el número de vuelos dibujados.
    plt.figure(figsize=(13, 1.2 + 0.6 * len(airline.fleet)))
    dibujados = 0
    ultimaHora = 24
    nombres = []
    j = 0
    while j < len(airline.fleet):
        avion = airline.fleet[j]
        nombres.append(avion.callsign + "\n" + avion.type + " (" + str(avion.capacity) + ")")
        fila = len(airline.fleet) - 1 - j           # el primer avión arriba del todo
        vuelos = FlightsOfAircraft(airline, avion.callsign)
        if len(vuelos) == 0:
            plt.text(0.2, fila, "sin vuelos - se queda en " + avion.airport,
                     va="center", fontsize=8, color="gray")
        k = 0
        while k < len(vuelos):
            v = vuelos[k]
            inicio = DepartureMinutes(v) / 60
            duracion = FlightDuration(v) / 60
            if v.delay > 0:
                plt.barh(fila, v.delay / 60, left=TimeToMinutes(v.departureTime) / 60, height=0.5,
                         color="white", edgecolor="tab:red", hatch="///")
            plt.barh(fila, duracion, left=inicio, height=0.5, color="tab:blue")
            plt.text(inicio + duracion / 2, fila, v.ID, ha="center", va="center",
                     color="white", fontsize=8, fontweight="bold")
            plt.text(inicio, fila + 0.33, v.departureAirport, fontsize=6)
            plt.text(inicio + duracion, fila + 0.33, v.arrivalAirport, fontsize=6, ha="right")
            if inicio + duracion > ultimaHora:
                ultimaHora = inicio + duracion
            dibujados = dibujados + 1
            k = k + 1
        j = j + 1
    # Dos barras fuera de la zona visible (antes de las 0:00), solo para que
    # salgan en la leyenda
    plt.barh(0, 1, left=-5, color="tab:blue", label="Vuelo")
    plt.barh(0, 1, left=-5, color="white", edgecolor="tab:red", hatch="///", label="Retraso")
    posiciones = []
    j = len(airline.fleet) - 1
    while j >= 0:
        posiciones.append(j)
        j = j - 1
    plt.yticks(posiciones, nombres, fontsize=8)
    plt.xlim(0, ultimaHora)
    marcas = []
    h = 0
    while h <= ultimaHora:
        marcas.append(h)
        h = h + 2
    plt.xticks(marcas)
    plt.xlabel("Hora del día")
    plt.grid(True, axis="x", alpha=0.3)
    plt.title("Ocupación de la flota durante el día (algoritmo " + algoritmo + ") - " + airline.name)
    plt.legend(loc="upper right", fontsize=8)
    plt.tight_layout()
    plt.show()
    return dibujados


def SimulateDays(airline, letra, maxDelay, costs, dias):
    # Simula varios días seguidos con el mismo horario de vuelos.
    # Cada día empieza con los aviones donde acabaron el día anterior
    # (usando EndOfDayFleet, como el fichero de fin del día de la versión 2).
    # Devuelve una lista con una fila por día: [vuelos asignados, beneficio, flota del día].
    # Al acabar deja la flota y las asignaciones como estaban.
    flotaOriginal = airline.fleet
    guardado = GetAssignments(airline)
    resultados = []
    d = 0
    while d < dias:
        flotaDelDia = airline.fleet
        asignados = RunAlgorithm(airline, letra, maxDelay, costs)
        beneficio = ComputeBenefits(airline, costs)[7]
        resultados.append([asignados, beneficio, flotaDelDia])
        airline.fleet = EndOfDayFleet(airline)      # así empieza el día siguiente
        d = d + 1
    airline.fleet = flotaOriginal
    SetAssignments(airline, guardado)
    return resultados


def PlotSimulation(airline, letra, maxDelay, costs, dias):
    # Gráfico de la simulación de varios días: vuelos asignados (barras) y
    # beneficio (línea) de cada día.
    r = SimulateDays(airline, letra, maxDelay, costs, dias)
    x = []
    vuelos = []
    beneficios = []
    d = 0
    while d < len(r):
        x.append(d + 1)
        vuelos.append(r[d][0])
        beneficios.append(r[d][1])
        d = d + 1
    fig, ax1 = plt.subplots(figsize=(10, 5))
    ax1.bar(x, vuelos, color="tab:blue", alpha=0.7, label="Vuelos asignados")
    ax1.axhline(len(airline.operations), color="gray", ls="--", lw=1,
                label="Vuelos programados (" + str(len(airline.operations)) + ")")
    ax1.set_xlabel("Día")
    ax1.set_ylabel("Vuelos asignados")
    ax1.set_xticks(x)
    ax1.set_ylim(0, len(airline.operations) + 2)
    ax2 = ax1.twinx()                    # segundo eje vertical para el beneficio
    ax2.plot(x, beneficios, "o-", color="tab:green", lw=2, label="Beneficio")
    ax2.set_ylabel("Beneficio (€)", color="tab:green")
    ax2.axhline(0, color="tab:green", lw=0.5)
    # Leyenda con los elementos de los dos ejes
    l1, n1 = ax1.get_legend_handles_labels()
    l2, n2 = ax2.get_legend_handles_labels()
    ax1.legend(l1 + l2, n1 + n2, loc="lower left", fontsize=9)
    plt.title("Simulación de " + str(dias) + " días con el algoritmo " + letra +
              " (cada día los aviones empiezan donde acabaron el anterior)")
    plt.tight_layout()
    plt.show()
    return r


def Distance(airport1, airport2):
    # Distancia en km entre dos aeropuertos por el camino más corto sobre la
    # superficie de la Tierra (fórmula del haversine, radio de la Tierra 6371 km)
    lat1 = math.radians(airport1.latitude)
    lat2 = math.radians(airport2.latitude)
    dlat = lat2 - lat1
    dlon = math.radians(airport2.longitude - airport1.longitude)
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(a))


def FlightReport(airline):
    # Hace un informe de todos los vuelos: distancia, velocidad media, CO2 total
    # y CO2 por pasajero. También busca datos que parecen erróneos:
    #   - aeropuertos que no están en la lista de aeropuertos
    #   - velocidades imposibles para un avión comercial (más de 950 km/h)
    #     o demasiado bajas (menos de 250 km/h)
    #   - vuelos con más pasajeros que el avión más grande de la flota
    # Devuelve una lista de líneas de texto: primero el resumen y la revisión de los
    # datos (lo más importante) y después la tabla con todos los vuelos.
    lineas = []          # líneas de la tabla de vuelos
    avisos = []          # datos sospechosos que encontramos
    lineas.append("Vuelo  Ruta          Distancia  Velocidad   CO2 total   CO2/pasajero")

    # Capacidad del avión más grande de la flota
    maxCapacidad = 0
    j = 0
    while j < len(airline.fleet):
        if airline.fleet[j].capacity > maxCapacidad:
            maxCapacidad = airline.fleet[j].capacity
        j = j + 1

    totalKm = 0
    totalCO2 = 0
    totalPasajeros = 0
    i = 0
    while i < len(airline.operations):
        v = airline.operations[i]
        p1 = FindAirport(airline.airports, v.departureAirport)
        p2 = FindAirport(airline.airports, v.arrivalAirport)
        co2 = CO2_PER_MINUTE * FlightDuration(v)
        ruta = v.departureAirport + "-" + v.arrivalAirport
        if p1 == -1 or p2 == -1:
            lineas.append(Column(v.ID, 7) + Column(ruta, 14) + "    ?          ?      " +
                          Column(str(round(co2 / 1000, 1)) + " t", 12))
            avisos.append("Vuelo " + v.ID + ": el aeropuerto " + v.departureAirport + " o " +
                          v.arrivalAirport + " no está en la lista de aeropuertos")
        else:
            km = Distance(airline.airports[p1], airline.airports[p2])
            velocidad = 0
            if FlightDuration(v) > 0:
                velocidad = km / (FlightDuration(v) / 60)
            porPasajero = "-"
            if v.passengers > 0:
                porPasajero = str(round(co2 / v.passengers)) + " kg"
            lineas.append(Column(v.ID, 7) + Column(ruta, 14) + Column(str(round(km)) + " km", 11) +
                          Column(str(round(velocidad)) + " km/h", 12) +
                          Column(str(round(co2 / 1000, 1)) + " t", 12) + porPasajero)
            totalKm = totalKm + km
            if velocidad > 950:
                avisos.append("Vuelo " + v.ID + ": velocidad media de " + str(round(velocidad)) +
                              " km/h, imposible para un avión comercial (¿horas mal escritas?)")
            elif velocidad < 250:
                avisos.append("Vuelo " + v.ID + ": velocidad media de solo " + str(round(velocidad)) +
                              " km/h, demasiado lenta (¿horas mal escritas?)")
        if v.passengers > maxCapacidad:
            avisos.append("Vuelo " + v.ID + ": tiene " + str(v.passengers) + " pasajeros y el avión "
                          "más grande de la flota solo tiene " + str(maxCapacidad) + " asientos")
        totalCO2 = totalCO2 + co2
        totalPasajeros = totalPasajeros + v.passengers
        i = i + 1

    # Juntamos todo en el orden en que se mostrará
    informe = []
    informe.append("INFORME DE VUELOS - " + airline.name)
    informe.append("")
    informe.append("Total: " + str(len(airline.operations)) + " vuelos, " + str(round(totalKm)) +
                   " km, " + str(round(totalCO2 / 1000, 1)) + " t de CO2")
    if totalPasajeros > 0:
        informe.append("Media: " + str(round(totalCO2 / totalPasajeros)) + " kg de CO2 por pasajero")
    informe.append("(estimación: " + str(round(CO2_PER_MINUTE)) + " kg de CO2 por minuto de vuelo)")
    informe.append("")
    informe.append("REVISIÓN DE LOS DATOS")
    if len(avisos) == 0:
        informe.append("No se ha encontrado ningún dato sospechoso.")
    else:
        k = 0
        while k < len(avisos):
            informe.append("- " + avisos[k])
            k = k + 1
    informe.append("")
    k = 0
    while k < len(lineas):
        informe.append(lineas[k])
        k = k + 1
    return informe


def Column(texto, ancho):
    # Añade espacios al final del texto hasta que tenga el ancho indicado
    # (sirve para que las columnas del informe queden alineadas)
    while len(texto) < ancho:
        texto = texto + " "
    return texto


def SaveReport(lineas, filename):
    # Guarda las líneas del informe en un fichero de texto.
    # Devuelve 0 si todo va bien y -1 si no se ha podido escribir.
    try:
        F = open(filename, "w", encoding="utf-8")
    except:
        return -1
    i = 0
    while i < len(lineas):
        F.write(lineas[i] + "\n")
        i = i + 1
    F.close()
    return 0


def DeparturesPerAirport(airline):
    # Cuenta, para cada aeropuerto de salida, cuántos vuelos tienen avión y
    # cuántos se han quedado sin avión con la asignación actual.
    # Devuelve tres listas: [códigos], [asignados], [sin asignar]
    codigos = []
    asignados = []
    sinAsignar = []
    i = 0
    while i < len(airline.operations):
        v = airline.operations[i]
        # Buscamos el aeropuerto en la lista de códigos (si no está, lo añadimos)
        k = 0
        while k < len(codigos) and codigos[k] != v.departureAirport:
            k = k + 1
        if k == len(codigos):
            codigos.append(v.departureAirport)
            asignados.append(0)
            sinAsignar.append(0)
        if v.aircraft != "":
            asignados[k] = asignados[k] + 1
        else:
            sinAsignar[k] = sinAsignar[k] + 1
        i = i + 1
    return [codigos, asignados, sinAsignar]


def PlotMissingAircraft(airline, algoritmo):
    # Gráfico de barras apiladas: para cada aeropuerto, vuelos que salen de él con
    # avión (azul) y sin avión (rojo). Los aeropuertos están ordenados de más a
    # menos vuelos sin avión, así se ve dónde haría falta tener más aviones.
    r = DeparturesPerAirport(airline)
    codigos = r[0]
    asignados = r[1]
    sinAsignar = r[2]
    # Ordenamos los aeropuertos por vuelos sin avión (método de la burbuja)
    i = 0
    while i < len(codigos):
        j = 0
        while j < len(codigos) - 1 - i:
            if sinAsignar[j] < sinAsignar[j + 1]:
                aux = codigos[j]
                codigos[j] = codigos[j + 1]
                codigos[j + 1] = aux
                aux = asignados[j]
                asignados[j] = asignados[j + 1]
                asignados[j + 1] = aux
                aux = sinAsignar[j]
                sinAsignar[j] = sinAsignar[j + 1]
                sinAsignar[j + 1] = aux
            j = j + 1
        i = i + 1
    plt.figure(figsize=(11, 5))
    plt.bar(codigos, asignados, color="tab:blue", label="Con avión")
    plt.bar(codigos, sinAsignar, bottom=asignados, color="tab:red", label="Sin avión")
    plt.xticks(rotation=45)
    plt.ylabel("Vuelos que salen del aeropuerto")
    plt.title("¿Dónde faltan aviones? Salidas por aeropuerto (algoritmo " + algoritmo + ")")
    plt.legend()
    plt.tight_layout()
    plt.show()
    return codigos


# test section
if __name__ == "__main__":
    # --- Prueba de los algoritmos con datos escritos a mano ---
    # A11 llega a EGLL a las 14:30 y A12 sale de EGLL a las 15:30 (solo 1 h después).
    # B no puede asignar A12; C lo asigna retrasándolo 60 min.
    aircrafts = []
    aircrafts.append(Aircraft("AAAA", "A220-100", 135, "LEBL"))
    flights = []
    flights.append(Flight("A12", "EGLL", "LEBL", "15:30", "17:30", 120))   # desordenados a propósito
    flights.append(Flight("A11", "LEBL", "EGLL", "12:30", "14:30", 100))
    airline = Airline("Prueba", aircrafts, flights, LoadAirports("Airports.txt"))
    print("A asigna", AssignmentA(airline), "vuelos")
    print("B asigna", AssignmentB(airline), "vuelos")
    PrintFlights(airline.operations)
    print("C (retraso máx. 30 min) asigna", AssignmentC(airline, 30), "vuelos")
    print("C (retraso máx. 120 min) asigna", AssignmentC(airline, 120), "vuelos")
    PrintFlights(airline.operations)
    print("Vuelos de AAAA (por orden de salida):")
    PrintFlights(FlightsOfAircraft(airline, "AAAA"))
    print("Final del día:")
    PrintAircrafts(EndOfDayFleet(airline))
    costs = Costs(150, 2500, 35)
    print("Economía de A11 [ingresos, tripulación, combustible, tasas, beneficio]:",
          FlightEconomics(airline, flights[1], costs))
    print("Total del día:", ComputeBenefits(airline, costs))

    # Algoritmo D: con billetes a 50 € los dos vuelos pierden dinero y no se hacen
    print("D con billete a 150 € asigna", AssignmentD(airline, 120, costs), "vuelos")
    print("D con billete a 50 € asigna", AssignmentD(airline, 120, Costs(50, 2500, 35)), "vuelos")

    # D escoge el avión más pequeño que cabe
    aircrafts.append(Aircraft("GRAN", "B777", 350, "LEBL"))
    aircrafts.append(Aircraft("PEQU", "A220-100", 110, "LEBL"))
    AssignmentC(airline, 120)
    print("C asigna A11 a", flights[1].aircraft)          # AAAA (el primero que encuentra)
    AssignmentD(airline, 120, costs)
    print("D asigna A11 a", flights[1].aircraft)          # PEQU (el más pequeño que cabe)

    # --- Ahora con los datos de los ficheros ---
    airline = Airline("Mi aerolínea", LoadAircrafts("Aircrafts.txt"),
                      LoadFlights("operations.txt"), LoadAirports("Airports.txt"))
    costs = LoadCosts("costs.txt")
    PrintAirline(airline)

    letras = ["A", "B", "C", "D"]
    n = 0
    while n < 4:
        print("\n===== Algoritmo", letras[n], "=====")
        print(RunAlgorithm(airline, letras[n], 120, costs), "vuelos asignados")
        print("Asignados:")
        PrintFlights(AssignedFlights(airline.operations))
        print("Sin asignar:")
        PrintFlights(UnassignedFlights(airline.operations))
        n = n + 1

    AssignmentC(airline, 120)
    print("\nVuelos de OY-PSA con el algoritmo C:")
    PrintFlights(FlightsOfAircraft(airline, "OY-PSA"))

    print("\n===== Guardar y recuperar asignaciones =====")
    copia = GetAssignments(airline)
    AssignmentA(airline)
    SetAssignments(airline, copia)
    print(len(AssignedFlights(airline.operations)), "asignados (tienen que ser los 15 de C)")

    print("\n===== Aviones al final del día (algoritmo C) =====")
    SaveEndOfDay(airline, "prueba_fin_dia.txt")
    PrintAircrafts(LoadAircrafts("prueba_fin_dia.txt"))

    print("\n===== Beneficios =====")
    PrintBenefits(CompareBenefits(airline, costs, 120))

    print("\n===== PDF =====")
    print(GeneratePDF(airline, "OY-PSA", costs, "C", "prueba_plan.pdf"), "vuelos en el PDF")
    print(GeneratePDF(airline, "XXXX", costs, "C", "prueba_plan2.pdf"))      # no existe: -1
    AssignmentA(airline)
    print(GeneratePDF(airline, "OY-PSA", costs, "A", "prueba_plan3.pdf"))    # 1 vuelo
    ResetAssignments(airline.operations)
    print(GeneratePDF(airline, "OY-PSA", costs, "-", "prueba_plan4.pdf"))    # sin vuelos: 0
    AssignmentC(airline, 120)

    print("\n===== Versión 4 =====")
    print("Distancia LEBL-EGLL:", round(Distance(airline.airports[FindAirport(airline.airports, "LEBL")],
                                                 airline.airports[FindAirport(airline.airports, "EGLL")])),
          "km (tienen que salir unos 1150)")
    print("Columna: [" + Column("abc", 6) + "]")
    informe = FlightReport(airline)
    k = 0
    while k < len(informe):
        print(informe[k])
        k = k + 1
    print(SaveReport(informe, "prueba_informe.txt"))
    print(DeparturesPerAirport(airline))
    simulacion = SimulateDays(airline, "C", 120, costs, 5)
    d = 0
    while d < len(simulacion):
        print("Día", d + 1, ":", simulacion[d][0], "vuelos,", round(simulacion[d][1]), "€")
        d = d + 1
    print("Después de simular, OY-PSA sigue empezando en", airline.fleet[0].airport)

    # Gráficos
    PlotFlights(airline)
    PlotComparison(airline, 120, costs)
    PlotBenefits(airline, costs, 120)
    print(PlotRoutes(airline, "OY-PSA"))
    print(PlotRoutes(airline, ""))
    print(GenerateKML(airline, "", "prueba_rutas.kml"), "rutas en el KML")
    print(PlotFleetGantt(airline, "C"), "vuelos en el Gantt")
    PlotSimulation(airline, "C", 120, costs, 7)
    print(PlotMissingAircraft(airline, "C"))

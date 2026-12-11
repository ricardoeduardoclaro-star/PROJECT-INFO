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

    i = 0
    while i < len(airline.operations):
        vuelo = airline.operations[i]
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
def RunAlgorithm(airline, letra, maxDelay):
    # Ejecuta el algoritmo "A", "B" o "C". Devuelve el número de vuelos asignados.
    if letra == "A":
        return AssignmentA(airline)
    elif letra == "B":
        return AssignmentB(airline)
    else:
        return AssignmentC(airline, maxDelay)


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
    # Devuelve la lista de vuelos asignados al avión con ese callsign
    vuelos = []
    i = 0
    while i < len(airline.operations):
        if airline.operations[i].aircraft == callsign:
            vuelos.append(airline.operations[i])
        i = i + 1
    return vuelos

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


def PlotComparison(airline, maxDelay):
    # Compara, para cada hora, los vuelos programados con los vuelos
    # asignados por los algoritmos A, B y C.
    # Al acabar deja las asignaciones como estaban antes.
    guardado = GetAssignments(airline)

    programados = FlightsPerHour(airline.operations, False)
    totalA = AssignmentA(airline)
    conA = FlightsPerHour(airline.operations, True)
    totalB = AssignmentB(airline)
    conB = FlightsPerHour(airline.operations, True)
    totalC = AssignmentC(airline, maxDelay)
    conC = FlightsPerHour(airline.operations, True)

    SetAssignments(airline, guardado)

    # Cuatro barras por hora, una al lado de otra
    x1 = []
    x2 = []
    x3 = []
    x4 = []
    h = 0
    while h < 24:
        x1.append(h - 0.3)
        x2.append(h - 0.1)
        x3.append(h + 0.1)
        x4.append(h + 0.3)
        h = h + 1
    plt.figure(figsize=(13, 5))
    plt.bar(x1, programados, width=0.2, color="lightgray",
            label="Programados (" + str(len(airline.operations)) + ")")
    plt.bar(x2, conA, width=0.2, color="tab:blue", label="Algoritmo A (" + str(totalA) + ")")
    plt.bar(x3, conB, width=0.2, color="tab:orange", label="Algoritmo B (" + str(totalB) + ")")
    plt.bar(x4, conC, width=0.2, color="tab:green", label="Algoritmo C (" + str(totalC) + ")")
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
 #APARTADO DE LA VERSION 3 DE BENEFICIOS *MUY COMPLICADO
def FlightEconomics(airline, flight, costs):
    # Devuelve [ingresos, tripulación, combustible, tasas, beneficio] de un vuelo:
    #   ingresos    = pasajeros * TICKET
    #   tripulación = SALARY (fijo por vuelo)
    #   combustible = FUELPERMINUTE * minutos de vuelo
    #   tasas       = tasa del aeropuerto de salida + tasa del de llegada
    # (así un avión que va de A a B y de B a C paga A + 2·B + C)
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
    # Calcula los beneficios con los algoritmos A, B y C.
    # Devuelve una lista con los tres resultados de ComputeBenefits.
    # Al acabar deja las asignaciones como estaban antes.
    guardado = GetAssignments(airline)
    resultados = []
    letras = ["A", "B", "C"]
    i = 0
    while i < 3:
        RunAlgorithm(airline, letras[i], maxDelay)
        resultados.append(ComputeBenefits(airline, costs))
        i = i + 1
    SetAssignments(airline, guardado)
    return resultados


def PrintBenefits(resultados):
    # Escribe en consola la tabla de beneficios de los tres algoritmos
    nombres = ["Vuelos asignados", "Pasajeros", "Ingresos", "Tripulación",
               "Combustible", "Tasas aeropuerto", "Costes totales", "BENEFICIO"]
    print("                              A            B            C")
    i = 0
    while i < len(nombres):
        linea = nombres[i]
        while len(linea) < 18:
            linea = linea + " "
        j = 0
        while j < 3:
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
    ingresos = [r[0][2], r[1][2], r[2][2]]
    costes = [r[0][6], r[1][6], r[2][6]]
    beneficios = [r[0][7], r[1][7], r[2][7]]
    x1 = [-0.27, 0.73, 1.73]
    x2 = [0, 1, 2]
    x3 = [0.27, 1.27, 2.27]
    plt.figure(figsize=(9, 6))
    plt.bar(x1, ingresos, width=0.27, color="tab:blue", label="Ingresos")
    plt.bar(x2, costes, width=0.27, color="tab:red", label="Costes")
    plt.bar(x3, beneficios, width=0.27, color="tab:green", label="Beneficio")
    # Escribimos el valor encima de cada barra de beneficio
    i = 0
    while i < 3:
        plt.text(x3[i], beneficios[i], str(round(beneficios[i])) + " €",
                 ha="center", va="bottom", fontsize=9, fontweight="bold")
        i = i + 1
    plt.xticks([0, 1, 2], ["Algoritmo A\n(" + str(r[0][0]) + " vuelos)",
                           "Algoritmo B\n(" + str(r[1][0]) + " vuelos)",
                           "Algoritmo C\n(" + str(r[2][0]) + " vuelos)"])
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
    fig.text(0.5, 0.932, airline.name + "  ·  asignación con el algoritmo " + algoritmo,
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
    fig.text(0.08, 0.375, "Precio billete: " + str(costs.ticket) + " €   ·   Tripulación: " +
             str(costs.salary) + " €/vuelo   ·   Combustible: " + str(costs.fuelPerMinute) +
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


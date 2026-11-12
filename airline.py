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


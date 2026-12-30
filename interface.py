# interface.py
# ORGANIZADA Y hecha con IA para resolver de manera óptima la interfaz y que quede bonita
# Interfaz gráfica (tkinter) para gestionar la aerolínea - Versión 4
#
# Organización del fichero:
#   1. Variables globales
#   2. Funciones que se ejecutan al pulsar cada botón, agrupadas por apartados
#      (resultados, aviones, vuelos, aeropuertos, fin del día, gráficos, PDF,
#      beneficios y funciones extra de la versión 4)
#   3. Creación de la ventana principal con todos sus elementos

from tkinter import *
from tkinter import messagebox
import os
import sys
import subprocess
import webbrowser
from airline import *

# Trabajamos siempre en la carpeta donde está este fichero, así los ficheros de datos
# (Aircrafts.txt, operations.txt...) se encuentran aunque el programa se ejecute
# desde otra carpeta (por ejemplo, desde VS Code con otra carpeta abierta)
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ================= 1. Variables globales =================

# La aerolínea con la que trabaja la aplicación (empieza vacía)
airline = Airline("Mi aerolínea", [], [], [])

# Algoritmo que se ha ejecutado por última vez ("" = ninguno, "A", "B", "C" o "D")
ultimoAlgoritmo = ""

# Precios y costes (se cargan de costs.txt al empezar; None si no se ha podido)
costs = LoadCosts("costs.txt")

# Ventanas secundarias (None mientras no están abiertas)
benefitsWindow = None
reportWindow = None


# ================= 2. Funciones de los botones =================

# ---------------- Lectura de ficheros ----------------

def IgnoredLines(filename, cargados):
    # Cuenta cuántas líneas del fichero no se han podido cargar: las líneas que no
    # están vacías, menos la cabecera, menos los elementos cargados.
    # Sirve para avisar al usuario si el fichero tenía líneas con errores.
    try:
        F = open(filename, "r")
    except:
        return 0
    lineas = 0
    primera = True
    line = F.readline()
    while line != "":
        trozos = line.split()
        if len(trozos) > 0:
            # La cabecera es la primera línea si empieza por uno de estos nombres
            esCabecera = primera and (trozos[0].upper() == "CALLSIGN" or trozos[0].upper() == "ID"
                                      or trozos[0].upper() == "CODE")
            if not esCabecera:
                lineas = lineas + 1
            primera = False
        line = F.readline()
    F.close()
    return lineas - cargados


def WarnIgnoredLines(filename, cargados, que):
    # Si en el fichero había líneas que no se han podido cargar, avisa al usuario
    ignoradas = IgnoredLines(filename, cargados)
    if ignoradas > 0:
        messagebox.showwarning("Aviso", "Se han cargado " + str(cargados) + " " + que + ", pero " +
                               str(ignoradas) + " línea(s) del fichero tenían un formato incorrecto "
                               "o estaban repetidas y no se han cargado.")


# ---------------- Resultados de la asignación ----------------

def ClearResults():
    # Si cambian los aviones o los vuelos, la asignación anterior ya no vale
    global ultimoAlgoritmo
    ultimoAlgoritmo = ""
    ResetAssignments(airline.operations)
    assignedList.delete(0, END)
    unassignedList.delete(0, END)
    resultLabel.config(text="Todavía no se ha ejecutado ningún algoritmo")


def ShowResults():
    # Muestra los vuelos asignados (con su avión) y los no asignados
    assignedList.delete(0, END)
    unassignedList.delete(0, END)
    asignados = AssignedFlights(airline.operations)
    sinAsignar = UnassignedFlights(airline.operations)
    i = 0
    while i < len(asignados):
        f = asignados[i]
        texto = (f.ID + " " + f.departureAirport + "->" + f.arrivalAirport + " " +
                 MinutesToTime(DepartureMinutes(f)) + "-" + MinutesToTime(ArrivalMinutes(f)) +
                 " " + f.aircraft)
        if f.delay > 0:
            texto = texto + " +" + str(f.delay) + "'"
        assignedList.insert(END, texto)
        if f.delay > 0:
            assignedList.itemconfig(END, fg="#c0392b")    # los retrasados en rojo
        i = i + 1
    i = 0
    while i < len(sinAsignar):
        f = sinAsignar[i]
        texto = (f.ID + " " + f.departureAirport + "->" + f.arrivalAirport + " " +
                 f.departureTime + "-" + f.arrivalTime + " " + str(f.passengers) + "p")
        # Con el algoritmo D marcamos los vuelos que no se hacen porque pierden dinero
        perdidas = ultimoAlgoritmo == "D" and FlightEconomics(airline, f, costs)[4] < 0
        if perdidas:
            texto = texto + " pierde €"
        unassignedList.insert(END, texto)
        if perdidas:
            unassignedList.itemconfig(END, fg="#7f8c8d")    # en gris
        i = i + 1
    resultLabel.config(text="Algoritmo " + ultimoAlgoritmo + ": " + str(len(asignados)) +
                       " vuelos asignados y " + str(len(sinAsignar)) + " sin asignar")


def GetMaxDelay():
    # Lee el retraso máximo de la casilla. Devuelve -1 (y avisa) si no es correcto.
    texto = delayEntry.get().strip()
    if not texto.isdigit():
        messagebox.showerror("Error", "El retraso máximo tiene que ser un número entero de minutos")
        return -1
    return int(texto)


def RunAlgorithmButton(letra):
    # Ejecuta el algoritmo indicado ("A", "B", "C" o "D") y muestra el resultado
    global ultimoAlgoritmo
    if len(airline.fleet) == 0 or len(airline.operations) == 0:
        messagebox.showwarning("Aviso", "Primero carga los aviones y los vuelos")
        return
    maxDelay = GetMaxDelay()
    if maxDelay == -1:
        return
    if letra == "D" and costs == None:
        messagebox.showerror("Error", "El algoritmo D necesita los costes.\n"
                             "Cárgalos o escríbelos en 'Análisis de beneficios'.")
        return
    if letra == "D" and len(airline.airports) == 0:
        messagebox.showwarning("Aviso", "El algoritmo D necesita los aeropuertos (tienen las tasas)")
        return
    RunAlgorithm(airline, letra, maxDelay, costs)
    ultimoAlgoritmo = letra
    ShowResults()
    ShowFlights()


def AlgorithmAButton():
    # Botón del algoritmo A
    RunAlgorithmButton("A")


def AlgorithmBButton():
    # Botón del algoritmo B
    RunAlgorithmButton("B")


def AlgorithmCButton():
    # Botón del algoritmo C
    RunAlgorithmButton("C")


def AlgorithmDButton():
    # Botón del algoritmo D
    RunAlgorithmButton("D")


# ---------------- Funciones de los aviones ----------------

def ShowAircrafts():
    # Vuelve a llenar la lista de la pantalla con los aviones
    aircraftList.delete(0, END)
    for a in airline.fleet:
        aircraftList.insert(END, a.callsign + "  " + a.type + "  " + str(a.capacity) + " pax  " + a.airport)
    aircraftCount.config(text=str(len(airline.fleet)) + " aviones")


def LoadAircraftsButton():
    # Carga los aviones del fichero escrito en la casilla
    fleet = LoadAircrafts(aircraftFile.get())
    if len(fleet) == 0:
        messagebox.showerror("Error", "No se ha podido leer el fichero o no contiene aviones válidos\n"
                             "(formato: CALLSIGN TIPO ASIENTOS AEROPUERTO)")
    else:
        airline.fleet = fleet
        ShowAircrafts()
        ClearResults()
        ShowFlights()
        WarnIgnoredLines(aircraftFile.get(), len(fleet), "aviones")


def SaveAircraftsButton():
    # Guarda los aviones en el fichero escrito en la casilla.
    # Si la lista está vacía no guardamos, para no borrar sin querer el fichero
    if len(airline.fleet) == 0:
        messagebox.showwarning("Aviso", "No hay aviones que guardar")
        return
    try:
        SaveAircrafts(airline.fleet, aircraftFile.get())
        messagebox.showinfo("Guardado", "Aviones guardados en " + aircraftFile.get())
    except:
        messagebox.showerror("Error", "No se ha podido guardar el fichero")


def AddAircraftButton():
    # Comprueba los datos de las casillas y, si son correctos, añade el avión
    callsign = callsignEntry.get().strip()
    type = typeEntry.get().strip()
    capacity = capacityEntry.get().strip()
    airport = locationEntry.get().strip().upper()
    # Comprobamos los datos antes de añadir
    if callsign == "" or type == "" or " " in callsign or " " in type:
        messagebox.showerror("Error", "Escribe callsign y tipo (sin espacios)")
    elif not capacity.isdigit() or int(capacity) == 0:
        messagebox.showerror("Error", "La capacidad tiene que ser un número entero mayor que 0")
    elif len(airport) != 4 or not airport.isalpha():
        messagebox.showerror("Error", "El aeropuerto es un código ICAO de 4 letras")
    elif AddAircraft(airline.fleet, Aircraft(callsign, type, int(capacity), airport)) == -1:
        messagebox.showerror("Error", "Ya hay un avión con el callsign " + callsign)
    else:
        ShowAircrafts()
        ClearResults()
        ShowFlights()
        for e in [callsignEntry, typeEntry, capacityEntry, locationEntry]:
            e.delete(0, END)


def RemoveAircraftButton():
    # Elimina el avión seleccionado en la lista
    seleccion = aircraftList.curselection()
    if len(seleccion) == 0:
        messagebox.showwarning("Aviso", "Selecciona un avión de la lista")
    else:
        callsign = airline.fleet[seleccion[0]].callsign
        RemoveAircraft(airline.fleet, callsign)
        ShowAircrafts()
        ClearResults()
        ShowFlights()


# ---------------- Funciones de los vuelos ----------------

def ShowFlights():
    # Vuelve a llenar la lista de la pantalla con los vuelos (y su avión, si lo tienen)
    flightList.delete(0, END)
    for f in airline.operations:
        if f.aircraft == "":
            avion = "-"
        else:
            avion = f.aircraft
        if f.delay > 0:
            avion = avion + " +" + str(f.delay) + "'"
        flightList.insert(END, f.ID + "  " + f.departureAirport + " " + f.departureTime +
                          " -> " + f.arrivalAirport + " " + f.arrivalTime +
                          "  " + str(f.passengers) + " pax  " + avion)
    flightCount.config(text=str(len(airline.operations)) + " vuelos")


def LoadFlightsButton():
    # Carga los vuelos del fichero escrito en la casilla
    flights = LoadFlights(flightFile.get())
    if len(flights) == 0:
        messagebox.showerror("Error", "No se ha podido leer el fichero o no contiene vuelos válidos")
    else:
        airline.operations = flights
        ClearResults()
        ShowFlights()
        WarnIgnoredLines(flightFile.get(), len(flights), "vuelos")


def SaveFlightsButton():
    # Guarda los vuelos en el fichero escrito en la casilla.
    # Si la lista está vacía no guardamos, para no borrar sin querer el fichero
    if len(airline.operations) == 0:
        messagebox.showwarning("Aviso", "No hay vuelos que guardar")
        return
    try:
        SaveFlights(airline.operations, flightFile.get())
        messagebox.showinfo("Guardado", "Vuelos guardados en " + flightFile.get())
    except:
        messagebox.showerror("Error", "No se ha podido guardar el fichero")


def AddFlightButton():
    # Comprueba los datos de las casillas y, si son correctos, añade el vuelo
    ID = idEntry.get().strip()
    dep = depEntry.get().strip().upper()
    arr = arrEntry.get().strip().upper()
    timeD = timeDEntry.get().strip()
    timeA = timeAEntry.get().strip()
    pax = paxEntry.get().strip()
    if ID == "" or " " in ID:
        messagebox.showerror("Error", "Escribe un ID sin espacios")
    elif len(dep) != 4 or len(arr) != 4 or not dep.isalpha() or not arr.isalpha():
        messagebox.showerror("Error", "Los aeropuertos son códigos ICAO de 4 letras")
    elif dep == arr:
        messagebox.showerror("Error", "El aeropuerto de salida y el de llegada no pueden ser el mismo")
    elif not CorrectTime(timeD) or not CorrectTime(timeA):
        messagebox.showerror("Error", "Las horas tienen que tener el formato HH:MM")
    elif timeD == timeA:
        messagebox.showerror("Error", "La hora de salida y la de llegada no pueden ser la misma")
    elif not pax.isdigit():
        messagebox.showerror("Error", "Los pasajeros tienen que ser un número entero")
    elif AddFlight(airline.operations, Flight(ID, dep, arr, timeD, timeA, int(pax))) == -1:
        messagebox.showerror("Error", "Ya hay un vuelo con el ID " + ID)
    else:
        ClearResults()
        ShowFlights()
        for e in [idEntry, depEntry, arrEntry, timeDEntry, timeAEntry, paxEntry]:
            e.delete(0, END)


def RemoveFlightButton():
    # Elimina el vuelo seleccionado en la lista
    seleccion = flightList.curselection()
    if len(seleccion) == 0:
        messagebox.showwarning("Aviso", "Selecciona un vuelo de la lista")
    else:
        ID = airline.operations[seleccion[0]].ID
        RemoveFlight(airline.operations, ID)
        ClearResults()
        ShowFlights()


# ---------------- Funciones de los aeropuertos ----------------

def ShowAirports():
    # Vuelve a llenar la lista de la pantalla con los aeropuertos
    airportList.delete(0, END)
    for a in airline.airports:
        airportList.insert(END, a.code + " " + str(round(a.latitude, 2)) + " " + str(round(a.longitude, 2)) +
                           "  " + str(round(a.tax)) + "€")
    airportCount.config(text=str(len(airline.airports)) + " aeropuertos")


def LoadAirportsButton():
    # Carga los aeropuertos del fichero escrito en la casilla
    airports = LoadAirports(airportFile.get())
    if len(airports) == 0:
        messagebox.showerror("Error", "No se ha podido leer el fichero o no contiene aeropuertos válidos\n"
                             "(formato: CODIGO LATITUD LONGITUD TASA)")
    else:
        airline.airports = airports
        ShowAirports()
        WarnIgnoredLines(airportFile.get(), len(airports), "aeropuertos")


def SaveAirportsButton():
    # Guarda los aeropuertos en el fichero escrito en la casilla.
    # Si la lista está vacía no guardamos, para no borrar sin querer el fichero
    if len(airline.airports) == 0:
        messagebox.showwarning("Aviso", "No hay aeropuertos que guardar")
        return
    try:
        SaveAirports(airline.airports, airportFile.get())
        messagebox.showinfo("Guardado", "Aeropuertos guardados en " + airportFile.get())
    except:
        messagebox.showerror("Error", "No se ha podido guardar el fichero")


def AddAirportButton():
    # Comprueba los datos de las casillas y, si son correctos, añade el aeropuerto
    code = codeEntry.get().strip().upper()
    lat = ConvertCoordinate(latEntry.get().strip())
    lon = ConvertCoordinate(lonEntry.get().strip())
    tasa = taxEntry.get().strip()
    if len(code) != 4 or not code.isalpha():
        messagebox.showerror("Error", "El código ICAO tiene que tener 4 letras")
    elif lat == None or lon == None or lat < -90 or lat > 90 or lon < -180 or lon > 180:
        messagebox.showerror("Error", "Coordenadas incorrectas.\nEjemplo: 41.2971 y 2.0785")
    elif not tasa.isdigit():
        messagebox.showerror("Error", "La tasa tiene que ser un número entero de euros")
    elif AddAirport(airline.airports, Airport(code, lat, lon, int(tasa))) == -1:
        messagebox.showerror("Error", "Ya existe un aeropuerto con el código " + code)
    else:
        ShowAirports()
        for e in [codeEntry, latEntry, lonEntry, taxEntry]:
            e.delete(0, END)


def RemoveAirportButton():
    # Elimina el aeropuerto seleccionado en la lista
    seleccion = airportList.curselection()
    if len(seleccion) == 0:
        messagebox.showwarning("Aviso", "Selecciona un aeropuerto de la lista")
    else:
        RemoveAirport(airline.airports, airline.airports[seleccion[0]].code)
        ShowAirports()


# ---------------- Fin del día ----------------

def EndOfDayButton():
    # Guarda el fichero de aviones con el aeropuerto donde acaba cada uno el día
    if ultimoAlgoritmo == "":
        messagebox.showwarning("Aviso", "Primero ejecuta uno de los algoritmos (A, B, C o D)")
        return
    try:
        SaveEndOfDay(airline, endFile.get())
        messagebox.showinfo("Guardado", "Posiciones al final del día (algoritmo " + ultimoAlgoritmo +
                            ") guardadas en " + endFile.get() +
                            "\nPuedes cargar este fichero como flota del día siguiente.")
    except:
        messagebox.showerror("Error", "No se ha podido guardar el fichero")


# ---------------- Gráficos ----------------

def PlotButton():
    # Gráfico de vuelos programados en el aire en cada hora (versión 1)
    if len(airline.operations) == 0:
        messagebox.showwarning("Aviso", "Primero carga o añade algún vuelo")
    else:
        airline.name = nameEntry.get()
        PlotFlights(airline)


def ComparisonButton():
    # Gráfico que compara los vuelos programados con los asignados por cada algoritmo
    if len(airline.fleet) == 0 or len(airline.operations) == 0:
        messagebox.showwarning("Aviso", "Primero carga los aviones y los vuelos")
    elif costs == None or len(airline.airports) == 0:
        messagebox.showwarning("Aviso", "Para comparar también el algoritmo D hacen falta los "
                               "aeropuertos y los costes (ventana 'Análisis de beneficios')")
    else:
        maxDelay = GetMaxDelay()
        if maxDelay != -1:
            airline.name = nameEntry.get()
            PlotComparison(airline, maxDelay, costs)


def CheckRoutes():
    # Comprueba que se pueden dibujar rutas. Devuelve True o False.
    if ultimoAlgoritmo == "":
        messagebox.showwarning("Aviso", "Primero ejecuta uno de los algoritmos (A, B, C o D)")
        return False
    if len(airline.airports) == 0:
        messagebox.showwarning("Aviso", "Primero carga los aeropuertos (hacen falta sus coordenadas)")
        return False
    return True


def ShowRoutes(callsign):
    # Dibuja el mapa de rutas ("" = todos los aviones) y avisa si falta algún aeropuerto
    airline.name = nameEntry.get()
    if PlotRoutes(airline, callsign) == -1:
        messagebox.showwarning("Aviso", "Algún aeropuerto de las rutas no está en la lista "
                               "de aeropuertos y no se ha podido dibujar")


def RoutesSelectedButton():
    # Mapa con las rutas del avión seleccionado en la lista de la flota
    if CheckRoutes():
        seleccion = aircraftList.curselection()
        if len(seleccion) == 0:
            messagebox.showwarning("Aviso", "Selecciona un avión en la lista de la flota")
        else:
            callsign = airline.fleet[seleccion[0]].callsign
            if len(FlightsOfAircraft(airline, callsign)) == 0:
                messagebox.showinfo("Rutas", "El avión " + callsign + " no tiene vuelos asignados")
            else:
                ShowRoutes(callsign)


def RoutesAllButton():
    # Mapa con las rutas de todos los aviones
    if CheckRoutes():
        ShowRoutes("")


def OpenFile(filename):
    # Abre el fichero con el programa que el ordenador tiene asociado a ese tipo de
    # fichero (para los .kml normalmente es Google Earth Pro).
    # Devuelve 0 si lo ha podido abrir y -1 si no.
    ruta = os.path.abspath(filename)          # ruta completa del fichero
    try:
        if sys.platform.startswith("win"):            # Windows
            os.startfile(ruta)
            return 0
        elif sys.platform == "darwin":                # macOS
            resultado = subprocess.call(["open", ruta])
        else:                                         # Linux
            resultado = subprocess.call(["xdg-open", ruta])
        if resultado == 0:
            return 0
        return -1
    except:
        return -1


def KMLButton():
    # Guarda las rutas en un fichero KML y lo abre directamente con Google Earth.
    # Si el ordenador no tiene Google Earth Pro, abre Google Earth en el navegador
    # y explica cómo cargar el fichero.
    if CheckRoutes():
        airline.name = nameEntry.get()
        n = GenerateKML(airline, "", kmlFile.get())
        if n == -1:
            messagebox.showerror("Error", "No se ha podido crear el fichero " + kmlFile.get())
        elif OpenFile(kmlFile.get()) == -1:
            webbrowser.open("https://earth.google.com/web/")
            messagebox.showinfo("Google Earth", str(n) + " rutas guardadas en:\n" +
                                os.path.abspath(kmlFile.get()) +
                                "\n\nNo se ha encontrado Google Earth Pro en el ordenador, así que se "
                                "ha abierto Google Earth en el navegador. Para ver las rutas: menú "
                                "Proyectos > Abrir > Importar archivo KML desde el ordenador, y "
                                "escoge este fichero.")


# ---------------- Plan del día en PDF ----------------

def PDFButton():
    # Crea el PDF con el plan del día del avión seleccionado en la lista de la flota
    global costs
    if ultimoAlgoritmo == "":
        messagebox.showwarning("Aviso", "Primero ejecuta uno de los algoritmos (A, B, C o D)")
        return
    seleccion = aircraftList.curselection()
    if len(seleccion) == 0:
        messagebox.showwarning("Aviso", "Selecciona un avión en la lista de la flota")
        return
    if costs == None:
        costs = LoadCosts("costs.txt")
    if costs == None:
        messagebox.showerror("Error", "No se han podido leer los costes (costs.txt).\n"
                             "Escríbelos en la ventana de beneficios.")
        return
    callsign = airline.fleet[seleccion[0]].callsign
    filename = "plan_" + callsign + ".pdf"
    airline.name = nameEntry.get()
    n = GeneratePDF(airline, callsign, costs, ultimoAlgoritmo, filename)
    if n == 0:
        messagebox.showinfo("PDF", "El avión " + callsign + " no tiene vuelos asignados hoy "
                            "(algoritmo " + ultimoAlgoritmo + "), así que no hay plan que imprimir")
    elif n == -1:
        messagebox.showerror("Error", "No se ha podido crear el fichero " + filename +
                             "\n(¿está abierto en otro programa?)")
    else:
        messagebox.showinfo("PDF", "Plan del día de " + callsign + " (" + str(n) +
                            " vuelos) guardado en " + filename)


# ---------------- Ventana de beneficios ----------------

def ReadCostsEntries():
    # Lee los costes de las casillas de la ventana de beneficios.
    # Devuelve un objeto Costs, o None (y avisa) si algún valor no es correcto.
    valores = []
    for e in [ticketEntry, salaryEntry, fuelEntry]:
        try:
            v = float(e.get().strip().replace(",", "."))
        except:
            v = -1
        if v < 0:
            messagebox.showerror("Error", "Los costes tienen que ser números positivos", parent=benefitsWindow)
            return None
        valores.append(v)
    return Costs(valores[0], valores[1], valores[2])


def FillCostsEntries():
    # Escribe en las casillas los costes actuales
    for e in [ticketEntry, salaryEntry, fuelEntry]:
        e.delete(0, END)
    if costs != None:
        ticketEntry.insert(0, str(costs.ticket))
        salaryEntry.insert(0, str(costs.salary))
        fuelEntry.insert(0, str(costs.fuelPerMinute))


def LoadCostsButton():
    # Carga los costes del fichero y los escribe en las casillas
    global costs
    c = LoadCosts(costsFile.get())
    if c == None:
        messagebox.showerror("Error", "No se ha podido leer el fichero de costes\n"
                             "(tiene que tener TICKET, SALARY y FUELPERMINUTE)", parent=benefitsWindow)
    else:
        costs = c
        FillCostsEntries()


def SaveCostsButton():
    # Guarda en el fichero los costes escritos en las casillas
    global costs
    c = ReadCostsEntries()
    if c != None:
        try:
            SaveCosts(c, costsFile.get())
            costs = c
            messagebox.showinfo("Guardado", "Costes guardados en " + costsFile.get(), parent=benefitsWindow)
        except:
            messagebox.showerror("Error", "No se ha podido guardar el fichero", parent=benefitsWindow)


def CheckBenefits():
    # Comprueba que hay datos para calcular beneficios. Devuelve los costes o None.
    global costs
    if len(airline.fleet) == 0 or len(airline.operations) == 0:
        messagebox.showwarning("Aviso", "Primero carga los aviones y los vuelos", parent=benefitsWindow)
        return None
    if len(airline.airports) == 0:
        messagebox.showwarning("Aviso", "Primero carga los aeropuertos (tienen las tasas)",
                               parent=benefitsWindow)
        return None
    c = ReadCostsEntries()
    if c != None:
        costs = c
    return c


def ComputeBenefitsButton():
    # Calcula los beneficios de los cuatro algoritmos y rellena la tabla
    c = CheckBenefits()
    if c == None:
        return
    maxDelay = GetMaxDelay()
    if maxDelay == -1:
        return
    resultados = CompareBenefits(airline, c, maxDelay)
    # Buscamos el algoritmo con más beneficio para destacarlo
    mejor = 0
    j = 1
    while j < 4:
        if resultados[j][7] > resultados[mejor][7]:
            mejor = j
        j = j + 1
    # Rellenamos la tabla
    i = 0
    while i < 8:
        j = 0
        while j < 4:
            valor = round(resultados[j][i])
            if i >= 2:
                texto = str(valor) + " €"
            else:
                texto = str(valor)
            color = "black"
            if i == 7:
                if valor >= 0:
                    color = "#2e8b57"
                else:
                    color = "#c0392b"
            fondo = "white"
            if j == mejor:
                fondo = "#e3f4e8"
            tablaLabels[i][j].config(text=texto, fg=color, bg=fondo)
            j = j + 1
        i = i + 1
    letra = ["A", "B", "C", "D"][mejor]
    if resultados[mejor][7] >= 0:
        texto = "El algoritmo " + letra + " da el mayor beneficio: " + str(round(resultados[mejor][7])) + " €"
    else:
        texto = "Con estos precios todos pierden dinero; el que menos pierde es el " + letra
    conclusionLabel.config(text=texto + "  (retraso máximo en C y D: " + str(maxDelay) + " min)")


def PlotBenefitsButton():
    # Gráfico de ingresos, costes y beneficio de cada algoritmo
    c = CheckBenefits()
    if c == None:
        return
    maxDelay = GetMaxDelay()
    if maxDelay != -1:
        airline.name = nameEntry.get()
        PlotBenefits(airline, c, maxDelay)


def OpenBenefitsWindow():
    # Abre la ventana de beneficios: casillas con los costes y tabla con los
    # resultados de los cuatro algoritmos
    global benefitsWindow, ticketEntry, salaryEntry, fuelEntry, costsFile
    global tablaLabels, conclusionLabel
    # Si ya está abierta, solo la ponemos delante
    if benefitsWindow != None and benefitsWindow.winfo_exists():
        benefitsWindow.lift()
        return
    benefitsWindow = Toplevel(window)
    benefitsWindow.title("Análisis de beneficios")
    benefitsWindow.configure(bg=FONDO)

    Label(benefitsWindow, text="Beneficios del día según el algoritmo", font=("Arial", 15, "bold"),
          bg=FONDO, fg=AZUL).grid(row=0, column=0, pady=8, padx=10)

    # Costes
    costsFrame = LabelFrame(benefitsWindow, text=" Precios y costes ", font=fuenteMarco, fg=AZUL,
                            padx=8, pady=5)
    costsFrame.grid(row=1, column=0, padx=10, pady=5, sticky=W + E)
    Label(costsFrame, text="Precio del billete (TICKET, €):", font=fuente).grid(row=0, column=0, sticky=W)
    ticketEntry = Entry(costsFrame, width=10)
    ticketEntry.grid(row=0, column=1, padx=5)
    Label(costsFrame, text="Tripulación por vuelo (SALARY, €):", font=fuente).grid(row=1, column=0, sticky=W)
    salaryEntry = Entry(costsFrame, width=10)
    salaryEntry.grid(row=1, column=1, padx=5)
    Label(costsFrame, text="Combustible por minuto (FUELPERMINUTE, €):",
          font=fuente).grid(row=2, column=0, sticky=W)
    fuelEntry = Entry(costsFrame, width=10)
    fuelEntry.grid(row=2, column=1, padx=5)
    Label(costsFrame, text="Fichero:", font=fuente).grid(row=0, column=2, padx=(20, 0))
    costsFile = Entry(costsFrame, width=14)
    costsFile.insert(0, "costs.txt")
    costsFile.grid(row=0, column=3)
    Button(costsFrame, text="Cargar", width=8, bg=AZUL, fg="white",
           command=LoadCostsButton).grid(row=1, column=3, pady=2)
    Button(costsFrame, text="Guardar", width=8, bg=AZUL, fg="white",
           command=SaveCostsButton).grid(row=2, column=3, pady=2)
    Label(costsFrame, text="Las tasas de cada aeropuerto están en la lista de aeropuertos. "
          "El algoritmo D también usa estos costes.",
          font=("Arial", 9), fg="gray").grid(row=3, column=0, columnspan=4, sticky=W, pady=(4, 0))
    FillCostsEntries()

    # Tabla de resultados
    tablaFrame = LabelFrame(benefitsWindow, text=" Resultados ", font=fuenteMarco, fg=AZUL, padx=8, pady=5)
    tablaFrame.grid(row=2, column=0, padx=10, pady=5, sticky=W + E)
    titulos = ["", "Algoritmo A", "Algoritmo B", "Algoritmo C", "Algoritmo D"]
    j = 0
    while j < 5:
        Label(tablaFrame, text=titulos[j], font=("Arial", 10, "bold"), width=14).grid(row=0, column=j)
        j = j + 1
    nombres = ["Vuelos asignados", "Pasajeros", "Ingresos", "Tripulación", "Combustible",
               "Tasas aeropuerto", "Costes totales", "BENEFICIO"]
    tablaLabels = []
    i = 0
    while i < 8:
        negrita = "normal"
        if i == 7:
            negrita = "bold"
        Label(tablaFrame, text=nombres[i], font=("Arial", 10, negrita), anchor=W,
              width=16).grid(row=i + 1, column=0, sticky=W)
        fila = []
        j = 0
        while j < 4:
            l = Label(tablaFrame, text="-", font=("Arial", 10, negrita), width=14, bg="white",
                      relief=GROOVE, anchor=E, padx=6)
            l.grid(row=i + 1, column=j + 1, padx=1, pady=1)
            fila.append(l)
            j = j + 1
        tablaLabels.append(fila)
        i = i + 1
    conclusionLabel = Label(tablaFrame, text="Pulsa 'Calcular' para comparar los cuatro algoritmos",
                            font=("Arial", 10, "bold"), fg=AZUL)
    conclusionLabel.grid(row=9, column=0, columnspan=5, pady=6)

    botones = Frame(benefitsWindow, bg=FONDO)
    botones.grid(row=3, column=0, pady=8)
    Button(botones, text="Calcular", width=14, bg=VERDE, fg="white", font=("Arial", 10, "bold"),
           command=ComputeBenefitsButton).pack(side=LEFT, padx=5)
    Button(botones, text="Gráfico de beneficios", width=20, bg=NARANJA, fg="white",
           font=("Arial", 10, "bold"), command=PlotBenefitsButton).pack(side=LEFT, padx=5)


# ---------------- Funciones extra (versión 4) ----------------

def CheckAlgorithm():
    # Comprueba que se ha ejecutado algún algoritmo. Devuelve True o False.
    if ultimoAlgoritmo == "":
        messagebox.showwarning("Aviso", "Primero ejecuta uno de los algoritmos (A, B, C o D)")
        return False
    return True


def GanttButton():
    # Diagrama con la ocupación de cada avión durante el día
    if CheckAlgorithm():
        airline.name = nameEntry.get()
        PlotFleetGantt(airline, ultimoAlgoritmo)


def MissingAircraftButton():
    # Gráfico de los aeropuertos donde se quedan vuelos sin avión
    if CheckAlgorithm():
        PlotMissingAircraft(airline, ultimoAlgoritmo)


def SimulationButton():
    # Simula varios días seguidos con el último algoritmo ejecutado
    if not CheckAlgorithm():
        return
    texto = daysEntry.get().strip()
    if not texto.isdigit() or int(texto) < 2 or int(texto) > 30:
        messagebox.showerror("Error", "El número de días tiene que ser un entero entre 2 y 30")
        return
    if costs == None or len(airline.airports) == 0:
        messagebox.showwarning("Aviso", "Para calcular el beneficio de cada día hacen falta los "
                               "aeropuertos y los costes (ventana 'Análisis de beneficios')")
        return
    maxDelay = GetMaxDelay()
    if maxDelay == -1:
        return
    airline.name = nameEntry.get()
    PlotSimulation(airline, ultimoAlgoritmo, maxDelay, costs, int(texto))


def SaveReportButton():
    # Guarda el informe que se está mostrando en un fichero de texto
    lineas = FlightReport(airline)
    if SaveReport(lineas, reportFile.get()) == -1:
        messagebox.showerror("Error", "No se ha podido guardar el fichero", parent=reportWindow)
    else:
        messagebox.showinfo("Guardado", "Informe guardado en " + reportFile.get(), parent=reportWindow)


def ReportButton():
    # Abre una ventana con el informe de distancias, velocidades, CO2 y revisión de datos
    global reportWindow, reportFile
    if len(airline.operations) == 0:
        messagebox.showwarning("Aviso", "Primero carga los vuelos")
        return
    if len(airline.airports) == 0:
        messagebox.showwarning("Aviso", "Primero carga los aeropuertos (hacen falta sus coordenadas)")
        return
    airline.name = nameEntry.get()
    lineas = FlightReport(airline)

    # Si la ventana ya estaba abierta la cerramos para crearla con los datos nuevos
    if reportWindow != None and reportWindow.winfo_exists():
        reportWindow.destroy()
    reportWindow = Toplevel(window)
    reportWindow.title("Informe de vuelos, CO2 y revisión de datos")

    # Cuadro de texto con barra de desplazamiento
    marco = Frame(reportWindow)
    marco.pack(padx=8, pady=8)
    barra = Scrollbar(marco)
    barra.pack(side=RIGHT, fill=Y)
    texto = Text(marco, width=82, height=34, font=fuenteLista, wrap=WORD, yscrollcommand=barra.set)
    texto.pack(side=LEFT)
    barra.config(command=texto.yview)
    i = 0
    while i < len(lineas):
        texto.insert(END, lineas[i] + "\n")
        # Los avisos de la revisión de datos en rojo
        if lineas[i].startswith("- "):
            texto.tag_add("aviso", "end-2l", "end-1l")
        i = i + 1
    texto.tag_config("aviso", foreground="#c0392b")
    texto.config(state=DISABLED)       # para que no se pueda escribir encima

    abajo = Frame(reportWindow)
    abajo.pack(pady=(0, 8))
    Label(abajo, text="Fichero:", font=fuente).pack(side=LEFT)
    reportFile = Entry(abajo, width=24)
    reportFile.insert(0, "informe_vuelos.txt")
    reportFile.pack(side=LEFT, padx=4)
    Button(abajo, text="Guardar informe", width=16, bg=VERDE, fg="white",
           command=SaveReportButton).pack(side=LEFT, padx=4)


# ================= 3. Ventana principal =================

window = Tk()
window.title("Airline Management - Versión 4")
FONDO = "#e8eef5"
AZUL = "#1f4e79"
VERDE = "#2e8b57"
ROJO = "#c0392b"
NARANJA = "#e67e22"
MORADO = "#6c3483"
window.configure(bg=FONDO)
fuente = ("Arial", 10)
fuenteLista = ("Courier", 10)
fuenteMarco = ("Arial", 12, "bold")

# Título y nombre de la aerolínea
Label(window, text="Gestión de la aerolínea", font=("Arial", 18, "bold"),
      bg=FONDO, fg=AZUL).grid(row=0, column=0, columnspan=3, pady=(8, 2))
nameFrame = Frame(window, bg=FONDO)
nameFrame.grid(row=1, column=0, columnspan=3)
Label(nameFrame, text="Nombre de la aerolínea:", font=fuente, bg=FONDO).pack(side=LEFT)
nameEntry = Entry(nameFrame, width=25)
nameEntry.insert(0, airline.name)
nameEntry.pack(side=LEFT, padx=5)

# ---------- Flota ----------
aircraftFrame = LabelFrame(window, text=" Flota (aviones) ", font=fuenteMarco, fg=AZUL, padx=8, pady=5)
aircraftFrame.grid(row=2, column=0, padx=6, pady=6, sticky=N)

Label(aircraftFrame, text="Fichero:", font=fuente).grid(row=0, column=0, sticky=W)
aircraftFile = Entry(aircraftFrame, width=22)
aircraftFile.insert(0, "Aircrafts.txt")
aircraftFile.grid(row=0, column=1, columnspan=2)
Button(aircraftFrame, text="Cargar", width=10, bg=AZUL, fg="white",
       command=LoadAircraftsButton).grid(row=1, column=1, pady=3)
Button(aircraftFrame, text="Guardar", width=10, bg=AZUL, fg="white",
       command=SaveAircraftsButton).grid(row=1, column=2, pady=3)

aircraftList = Listbox(aircraftFrame, width=38, height=8, font=fuenteLista, exportselection=False)
aircraftList.grid(row=2, column=0, columnspan=3, pady=3)
aircraftCount = Label(aircraftFrame, text="0 aviones", font=fuente)
aircraftCount.grid(row=3, column=0, columnspan=3)

Label(aircraftFrame, text="Callsign:", font=fuente).grid(row=4, column=0, sticky=W)
callsignEntry = Entry(aircraftFrame)
callsignEntry.grid(row=4, column=1, columnspan=2)
Label(aircraftFrame, text="Tipo:", font=fuente).grid(row=5, column=0, sticky=W)
typeEntry = Entry(aircraftFrame)
typeEntry.grid(row=5, column=1, columnspan=2)
Label(aircraftFrame, text="Capacidad:", font=fuente).grid(row=6, column=0, sticky=W)
capacityEntry = Entry(aircraftFrame)
capacityEntry.grid(row=6, column=1, columnspan=2)
Label(aircraftFrame, text="Aeropuerto inicial:", font=fuente).grid(row=7, column=0, sticky=W)
locationEntry = Entry(aircraftFrame)
locationEntry.grid(row=7, column=1, columnspan=2)

Button(aircraftFrame, text="Añadir", width=10, bg=VERDE, fg="white",
       command=AddAircraftButton).grid(row=8, column=1, pady=4)
Button(aircraftFrame, text="Eliminar selec.", width=12, bg=ROJO, fg="white",
       command=RemoveAircraftButton).grid(row=8, column=2, pady=4)

# ---------- Vuelos ----------
flightFrame = LabelFrame(window, text=" Operaciones (vuelos) ", font=fuenteMarco, fg=AZUL, padx=8, pady=5)
flightFrame.grid(row=2, column=1, padx=6, pady=6, sticky=N)

Label(flightFrame, text="Fichero:", font=fuente).grid(row=0, column=0, sticky=W)
flightFile = Entry(flightFrame, width=22)
flightFile.insert(0, "operations.txt")
flightFile.grid(row=0, column=1, columnspan=3)
Button(flightFrame, text="Cargar", width=10, bg=AZUL, fg="white",
       command=LoadFlightsButton).grid(row=1, column=1, pady=3)
Button(flightFrame, text="Guardar", width=10, bg=AZUL, fg="white",
       command=SaveFlightsButton).grid(row=1, column=3, pady=3)

flightList = Listbox(flightFrame, width=46, height=8, font=fuenteLista, exportselection=False)
flightList.grid(row=2, column=0, columnspan=4, pady=3)
flightCount = Label(flightFrame, text="0 vuelos", font=fuente)
flightCount.grid(row=3, column=0, columnspan=4)

Label(flightFrame, text="ID:", font=fuente).grid(row=4, column=0, sticky=W)
idEntry = Entry(flightFrame, width=10)
idEntry.grid(row=4, column=1)
Label(flightFrame, text="Pasajeros:", font=fuente).grid(row=4, column=2, sticky=W)
paxEntry = Entry(flightFrame, width=10)
paxEntry.grid(row=4, column=3)
Label(flightFrame, text="Salida (ICAO):", font=fuente).grid(row=5, column=0, sticky=W)
depEntry = Entry(flightFrame, width=10)
depEntry.grid(row=5, column=1)
Label(flightFrame, text="Hora (HH:MM):", font=fuente).grid(row=5, column=2, sticky=W)
timeDEntry = Entry(flightFrame, width=10)
timeDEntry.grid(row=5, column=3)
Label(flightFrame, text="Llegada (ICAO):", font=fuente).grid(row=6, column=0, sticky=W)
arrEntry = Entry(flightFrame, width=10)
arrEntry.grid(row=6, column=1)
Label(flightFrame, text="Hora (HH:MM):", font=fuente).grid(row=6, column=2, sticky=W)
timeAEntry = Entry(flightFrame, width=10)
timeAEntry.grid(row=6, column=3)

Button(flightFrame, text="Añadir", width=10, bg=VERDE, fg="white",
       command=AddFlightButton).grid(row=8, column=1, pady=4)
Button(flightFrame, text="Eliminar selec.", width=12, bg=ROJO, fg="white",
       command=RemoveFlightButton).grid(row=8, column=3, pady=4)

# ---------- Aeropuertos ----------
airportFrame = LabelFrame(window, text=" Aeropuertos ", font=fuenteMarco, fg=AZUL, padx=8, pady=5)
airportFrame.grid(row=2, column=2, padx=6, pady=6, sticky=N)

Label(airportFrame, text="Fichero:", font=fuente).grid(row=0, column=0, sticky=W)
airportFile = Entry(airportFrame, width=18)
airportFile.insert(0, "Airports.txt")
airportFile.grid(row=0, column=1, columnspan=2)
Button(airportFrame, text="Cargar", width=8, bg=AZUL, fg="white",
       command=LoadAirportsButton).grid(row=1, column=1, pady=3)
Button(airportFrame, text="Guardar", width=8, bg=AZUL, fg="white",
       command=SaveAirportsButton).grid(row=1, column=2, pady=3)

airportList = Listbox(airportFrame, width=27, height=8, font=fuenteLista, exportselection=False)
airportList.grid(row=2, column=0, columnspan=3, pady=3)
airportCount = Label(airportFrame, text="0 aeropuertos", font=fuente)
airportCount.grid(row=3, column=0, columnspan=3)

Label(airportFrame, text="Código ICAO:", font=fuente).grid(row=4, column=0, sticky=W)
codeEntry = Entry(airportFrame, width=14)
codeEntry.grid(row=4, column=1, columnspan=2)
Label(airportFrame, text="Latitud:", font=fuente).grid(row=5, column=0, sticky=W)
latEntry = Entry(airportFrame, width=14)
latEntry.grid(row=5, column=1, columnspan=2)
Label(airportFrame, text="Longitud:", font=fuente).grid(row=6, column=0, sticky=W)
lonEntry = Entry(airportFrame, width=14)
lonEntry.grid(row=6, column=1, columnspan=2)
Label(airportFrame, text="Tasa (€):", font=fuente).grid(row=7, column=0, sticky=W)
taxEntry = Entry(airportFrame, width=14)
taxEntry.grid(row=7, column=1, columnspan=2)

Button(airportFrame, text="Añadir", width=8, bg=VERDE, fg="white",
       command=AddAirportButton).grid(row=8, column=1, pady=4)
Button(airportFrame, text="Eliminar", width=8, bg=ROJO, fg="white",
       command=RemoveAirportButton).grid(row=8, column=2, pady=4)

# ---------- Asignación y gráficos ----------
assignFrame = LabelFrame(window, text=" Asignación de aviones a vuelos ", font=fuenteMarco,
                         fg=AZUL, padx=8, pady=5)
assignFrame.grid(row=3, column=0, columnspan=3, padx=6, pady=6, sticky=W + E)

# Columna izquierda: algoritmos, retraso máximo y fichero de fin del día
algFrame = Frame(assignFrame)
algFrame.grid(row=0, column=0, rowspan=3, padx=4, sticky=N)
Button(algFrame, text="Algoritmo A  (1 vuelo por avión)", width=30, bg=AZUL, fg="white",
       command=AlgorithmAButton).pack(pady=2)
Button(algFrame, text="Algoritmo B  (hasta 2 vuelos)", width=30, bg=AZUL, fg="white",
       command=AlgorithmBButton).pack(pady=2)
Button(algFrame, text="Algoritmo C  (2 vuelos + retrasos)", width=30, bg=AZUL, fg="white",
       command=AlgorithmCButton).pack(pady=2)
Button(algFrame, text="Algoritmo D  (C + máximo beneficio)", width=30, bg=MORADO, fg="white",
       command=AlgorithmDButton).pack(pady=2)
delayFrame = Frame(algFrame)
delayFrame.pack(pady=2)
Label(delayFrame, text="Retraso máximo en C y D (min):", font=fuente).pack(side=LEFT)
delayEntry = Entry(delayFrame, width=6)
delayEntry.insert(0, "120")
delayEntry.pack(side=LEFT, padx=3)
Label(algFrame, text="Fichero fin del día:", font=fuente).pack(pady=(6, 0))
endFile = Entry(algFrame, width=26)
endFile.insert(0, "Aircrafts_next_day.txt")
endFile.pack()
Button(algFrame, text="Guardar flota al final del día", width=30, bg=VERDE, fg="white",
       command=EndOfDayButton).pack(pady=3)

# Centro: resultados
resultLabel = Label(assignFrame, text="Todavía no se ha ejecutado ningún algoritmo",
                    font=("Arial", 10, "bold"), fg=AZUL)
resultLabel.grid(row=0, column=1, columnspan=2)
Label(assignFrame, text="Vuelos asignados (en rojo los retrasados)", font=fuente).grid(row=1, column=1)
Label(assignFrame, text="Vuelos sin asignar", font=fuente).grid(row=1, column=2)
assignedList = Listbox(assignFrame, width=40, height=10, font=fuenteLista, exportselection=False)
assignedList.grid(row=2, column=1, padx=4)
unassignedList = Listbox(assignFrame, width=40, height=10, font=fuenteLista, exportselection=False)
unassignedList.grid(row=2, column=2, padx=4)

# Derecha: gráficos, PDF y beneficios
graphFrame = Frame(assignFrame)
graphFrame.grid(row=0, column=3, rowspan=3, padx=8, sticky=N)
Button(graphFrame, text="Análisis de beneficios", width=28, bg=VERDE, fg="white",
       font=("Arial", 10, "bold"), command=OpenBenefitsWindow).pack(pady=2)
Button(graphFrame, text="PDF plan del avión seleccionado", width=28, bg=VERDE, fg="white",
       font=("Arial", 10, "bold"), command=PDFButton).pack(pady=2)
Label(graphFrame, text="Gráficos", font=("Arial", 10, "bold"), fg=AZUL).pack(pady=(6, 0))
Button(graphFrame, text="Vuelos programados por hora", width=28, bg=NARANJA, fg="white",
       command=PlotButton).pack(pady=2)
Button(graphFrame, text="Comparar algoritmos A, B, C y D", width=28, bg=NARANJA, fg="white",
       command=ComparisonButton).pack(pady=2)
Button(graphFrame, text="Rutas del avión seleccionado", width=28, bg=NARANJA, fg="white",
       command=RoutesSelectedButton).pack(pady=2)
Button(graphFrame, text="Rutas de todos los aviones", width=28, bg=NARANJA, fg="white",
       command=RoutesAllButton).pack(pady=2)
kmlFile = Entry(graphFrame, width=28)
kmlFile.insert(0, "rutas.kml")
kmlFile.pack(pady=(4, 0))
Button(graphFrame, text="Ver rutas en Google Earth", width=28, bg=NARANJA, fg="white",
       command=KMLButton).pack(pady=2)

# ---------- Funciones extra (versión 4) ----------
extraFrame = LabelFrame(window, text=" Funciones extra ", font=fuenteMarco, fg=MORADO, padx=8, pady=5)
extraFrame.grid(row=4, column=0, columnspan=3, padx=6, pady=(0, 6), sticky=W + E)
Button(extraFrame, text="Ocupación de la flota (Gantt)", width=26, bg=MORADO, fg="white",
       command=GanttButton).pack(side=LEFT, padx=4)
Button(extraFrame, text="¿Dónde faltan aviones?", width=22, bg=MORADO, fg="white",
       command=MissingAircraftButton).pack(side=LEFT, padx=4)
Button(extraFrame, text="Informe de vuelos y CO2", width=22, bg=MORADO, fg="white",
       command=ReportButton).pack(side=LEFT, padx=4)
Label(extraFrame, text="   Simular", font=fuente).pack(side=LEFT)
daysEntry = Entry(extraFrame, width=4)
daysEntry.insert(0, "7")
daysEntry.pack(side=LEFT, padx=3)
Button(extraFrame, text="días seguidos", width=14, bg=MORADO, fg="white",
       command=SimulationButton).pack(side=LEFT, padx=4)
Label(extraFrame, text="(usan el último algoritmo ejecutado)", font=("Arial", 9),
      fg="gray").pack(side=LEFT, padx=6)

window.mainloop()

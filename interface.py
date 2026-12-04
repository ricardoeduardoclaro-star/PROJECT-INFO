#ORGANIZADA Y hecha con IA para resolver de manera optima la interfaz  y que quede bonita
# Interfaz gráfica (tkinter) para gestionar la aerolínea.
from tkinter import *
from tkinter import messagebox
from airline import *

# La aerolínea con la que trabaja la aplicación (empieza vacía)
airline = Airline("Mi aerolínea", [], [], [])

# Algoritmo que se ha ejecutado por última vez ("" = ninguno, "A" o "B")
ultimoAlgoritmo = ""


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
        assignedList.insert(END, f.ID + "  " + f.departureAirport + "->" + f.arrivalAirport +
                            "  " + f.departureTime + "-" + f.arrivalTime + "   " + f.aircraft)
        i = i + 1
    i = 0
    while i < len(sinAsignar):
        f = sinAsignar[i]
        unassignedList.insert(END, f.ID + "  " + f.departureAirport + "->" + f.arrivalAirport +
                              "  " + f.departureTime + "-" + f.arrivalTime + "  " + str(f.passengers) + " pax")
        i = i + 1
    resultLabel.config(text="Algoritmo " + ultimoAlgoritmo + ": " + str(len(asignados)) +
                       " vuelos asignados y " + str(len(sinAsignar)) + " sin asignar")


def RunAlgorithm(letra):
    global ultimoAlgoritmo
    if len(airline.fleet) == 0 or len(airline.operations) == 0:
        messagebox.showwarning("Aviso", "Primero carga los aviones y los vuelos")
        return
    if letra == "A":
        AssignmentA(airline)
    else:
        AssignmentB(airline)
    ultimoAlgoritmo = letra
    ShowResults()
    ShowFlights()


def AlgorithmAButton():
    RunAlgorithm("A")


def AlgorithmBButton():
    RunAlgorithm("B")


# ---------------- Funciones de los aviones ----------------

def ShowAircrafts():
    # Vuelve a llenar la lista de la pantalla con los aviones
    aircraftList.delete(0, END)
    for a in airline.fleet:
        aircraftList.insert(END, a.callsign + "  " + a.type + "  " + str(a.capacity) + " pax  " + a.airport)
    aircraftCount.config(text=str(len(airline.fleet)) + " aviones")


def LoadAircraftsButton():
    fleet = LoadAircrafts(aircraftFile.get())
    if len(fleet) == 0:
        messagebox.showerror("Error", "No se ha podido leer el fichero o no contiene aviones válidos\n"
                             "(formato: CALLSIGN TIPO ASIENTOS AEROPUERTO)")
    else:
        airline.fleet = fleet
        ShowAircrafts()
        ClearResults()
        ShowFlights()


def SaveAircraftsButton():
    try:
        SaveAircrafts(airline.fleet, aircraftFile.get())
        messagebox.showinfo("Guardado", "Aviones guardados en " + aircraftFile.get())
    except:
        messagebox.showerror("Error", "No se ha podido guardar el fichero")


def AddAircraftButton():
    callsign = callsignEntry.get().strip()
    type = typeEntry.get().strip()
    capacity = capacityEntry.get().strip()
    airport = locationEntry.get().strip().upper()
    # Comprobamos los datos antes de añadir
    if callsign == "" or type == "" or " " in callsign or " " in type:
        messagebox.showerror("Error", "Escribe callsign y tipo (sin espacios)")
    elif not capacity.isdigit():
        messagebox.showerror("Error", "La capacidad tiene que ser un número entero")
    elif len(airport) != 4 or not airport.isalpha():
        messagebox.showerror("Error", "El aeropuerto es un código ICAO de 4 letras")
    else:
        AddAircraft(airline.fleet, Aircraft(callsign, type, int(capacity), airport))
        ShowAircrafts()
        ClearResults()
        ShowFlights()
        for e in [callsignEntry, typeEntry, capacityEntry, locationEntry]:
            e.delete(0, END)


def RemoveAircraftButton():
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
    flightList.delete(0, END)
    for f in airline.operations:
        if f.aircraft == "":
            avion = "-"
        else:
            avion = f.aircraft
        flightList.insert(END, f.ID + "  " + f.departureAirport + " " + f.departureTime +
                          " -> " + f.arrivalAirport + " " + f.arrivalTime +
                          "  " + str(f.passengers) + " pax  " + avion)
    flightCount.config(text=str(len(airline.operations)) + " vuelos")


def LoadFlightsButton():
    flights = LoadFlights(flightFile.get())
    if len(flights) == 0:
        messagebox.showerror("Error", "No se ha podido leer el fichero o no contiene vuelos válidos")
    else:
        airline.operations = flights
        ClearResults()
        ShowFlights()


def SaveFlightsButton():
    try:
        SaveFlights(airline.operations, flightFile.get())
        messagebox.showinfo("Guardado", "Vuelos guardados en " + flightFile.get())
    except:
        messagebox.showerror("Error", "No se ha podido guardar el fichero")


def AddFlightButton():
    ID = idEntry.get().strip()
    dep = depEntry.get().strip().upper()
    arr = arrEntry.get().strip().upper()
    timeD = timeDEntry.get().strip()
    timeA = timeAEntry.get().strip()
    pax = paxEntry.get().strip()
    if ID == "" or " " in ID:
        messagebox.showerror("Error", "Escribe un ID sin espacios")
    elif len(dep) != 4 or len(arr) != 4:
        messagebox.showerror("Error", "Los aeropuertos son códigos ICAO de 4 letras")
    elif not CorrectTime(timeD) or not CorrectTime(timeA):
        messagebox.showerror("Error", "Las horas tienen que tener el formato HH:MM")
    elif not pax.isdigit():
        messagebox.showerror("Error", "Los pasajeros tienen que ser un número entero")
    else:
        AddFlight(airline.operations, Flight(ID, dep, arr, timeD, timeA, int(pax)))
        ClearResults()
        ShowFlights()
        for e in [idEntry, depEntry, arrEntry, timeDEntry, timeAEntry, paxEntry]:
            e.delete(0, END)


def RemoveFlightButton():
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
    airportList.delete(0, END)
    for a in airline.airports:
        airportList.insert(END, a.code + "  " + str(round(a.latitude, 4)) + "  " + str(round(a.longitude, 4)))
    airportCount.config(text=str(len(airline.airports)) + " aeropuertos")


def LoadAirportsButton():
    airports = LoadAirports(airportFile.get())
    if len(airports) == 0:
        messagebox.showerror("Error", "No se ha podido leer el fichero o no contiene aeropuertos válidos\n"
                             "(formato: CODIGO LATITUD LONGITUD)")
    else:
        airline.airports = airports
        ShowAirports()


def SaveAirportsButton():
    try:
        SaveAirports(airline.airports, airportFile.get())
        messagebox.showinfo("Guardado", "Aeropuertos guardados en " + airportFile.get())
    except:
        messagebox.showerror("Error", "No se ha podido guardar el fichero")


def AddAirportButton():
    code = codeEntry.get().strip().upper()
    lat = ConvertCoordinate(latEntry.get().strip())
    lon = ConvertCoordinate(lonEntry.get().strip())
    if len(code) != 4 or not code.isalpha():
        messagebox.showerror("Error", "El código ICAO tiene que tener 4 letras")
    elif lat == None or lon == None or lat < -90 or lat > 90 or lon < -180 or lon > 180:
        messagebox.showerror("Error", "Coordenadas incorrectas.\nEjemplo: 41.2971 y 2.0785")
    elif AddAirport(airline.airports, Airport(code, lat, lon)) == -1:
        messagebox.showerror("Error", "Ya existe un aeropuerto con el código " + code)
    else:
        ShowAirports()
        for e in [codeEntry, latEntry, lonEntry]:
            e.delete(0, END)


def RemoveAirportButton():
    seleccion = airportList.curselection()
    if len(seleccion) == 0:
        messagebox.showwarning("Aviso", "Selecciona un aeropuerto de la lista")
    else:
        RemoveAirport(airline.airports, airline.airports[seleccion[0]].code)
        ShowAirports()


# ---------------- Fin del día ----------------

def EndOfDayButton():
    if ultimoAlgoritmo == "":
        messagebox.showwarning("Aviso", "Primero ejecuta el algoritmo A o el B")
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
    if len(airline.operations) == 0:
        messagebox.showwarning("Aviso", "Primero carga o añade algún vuelo")
    else:
        airline.name = nameEntry.get()
        PlotFlights(airline)


def ComparisonButton():
    if len(airline.fleet) == 0 or len(airline.operations) == 0:
        messagebox.showwarning("Aviso", "Primero carga los aviones y los vuelos")
    else:
        airline.name = nameEntry.get()
        PlotComparison(airline)


def CheckRoutes():
    # Comprueba que se pueden dibujar rutas. Devuelve True o False.
    if ultimoAlgoritmo == "":
        messagebox.showwarning("Aviso", "Primero ejecuta el algoritmo A o el B")
        return False
    if len(airline.airports) == 0:
        messagebox.showwarning("Aviso", "Primero carga los aeropuertos (hacen falta sus coordenadas)")
        return False
    return True


def ShowRoutes(callsign):
    airline.name = nameEntry.get()
    if PlotRoutes(airline, callsign) == -1:
        messagebox.showwarning("Aviso", "Algún aeropuerto de las rutas no está en la lista "
                               "de aeropuertos y no se ha podido dibujar")


def RoutesSelectedButton():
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
    if CheckRoutes():
        ShowRoutes("")


def KMLButton():
    if CheckRoutes():
        n = GenerateKML(airline, "", kmlFile.get())
        if n == -1:
            messagebox.showerror("Error", "No se ha podido crear el fichero")
        else:
            messagebox.showinfo("KML", str(n) + " rutas guardadas en " + kmlFile.get() +
                                "\nÁbrelo con Google Earth para verlas sobre el mapa.")


# ================= Ventana =================

window = Tk()
window.title("Airline Management - Versión 2")
FONDO = "#e8eef5"
AZUL = "#1f4e79"
VERDE = "#2e8b57"
ROJO = "#c0392b"
NARANJA = "#e67e22"
window.configure(bg=FONDO)
fuente = ("Arial", 10)
fuenteLista = ("Courier", 10)
fuenteMarco = ("Arial", 12, "bold")

# Título y nombre de la aerolínea
Label(window, text="✈  Gestión de la aerolínea", font=("Arial", 18, "bold"),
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

aircraftList = Listbox(aircraftFrame, width=38, height=10, font=fuenteLista, exportselection=False)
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

flightList = Listbox(flightFrame, width=46, height=10, font=fuenteLista, exportselection=False)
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

airportList = Listbox(airportFrame, width=26, height=10, font=fuenteLista, exportselection=False)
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

Button(airportFrame, text="Añadir", width=8, bg=VERDE, fg="white",
       command=AddAirportButton).grid(row=8, column=1, pady=4)
Button(airportFrame, text="Eliminar", width=8, bg=ROJO, fg="white",
       command=RemoveAirportButton).grid(row=8, column=2, pady=4)

# ---------- Asignación y gráficos ----------
assignFrame = LabelFrame(window, text=" Asignación de aviones a vuelos ", font=fuenteMarco,
                         fg=AZUL, padx=8, pady=5)
assignFrame.grid(row=3, column=0, columnspan=3, padx=6, pady=6, sticky=W + E)

Button(assignFrame, text="Asignar con algoritmo A\n(1 vuelo por avión)", width=22, bg=AZUL, fg="white",
       command=AlgorithmAButton).grid(row=0, column=0, padx=4, pady=3)
Button(assignFrame, text="Asignar con algoritmo B\n(hasta 2 vuelos por avión)", width=22, bg=AZUL,
       fg="white", command=AlgorithmBButton).grid(row=1, column=0, padx=4, pady=3)
resultLabel = Label(assignFrame, text="Todavía no se ha ejecutado ningún algoritmo",
                    font=("Arial", 10, "bold"), fg=AZUL)
resultLabel.grid(row=0, column=1, columnspan=2)

Label(assignFrame, text="Vuelos asignados", font=fuente).grid(row=1, column=1)
Label(assignFrame, text="Vuelos sin asignar", font=fuente).grid(row=1, column=2)
assignedList = Listbox(assignFrame, width=38, height=7, font=fuenteLista, exportselection=False)
assignedList.grid(row=2, column=1, rowspan=4, padx=4)
unassignedList = Listbox(assignFrame, width=38, height=7, font=fuenteLista, exportselection=False)
unassignedList.grid(row=2, column=2, rowspan=4, padx=4)

# Fichero de fin del día
endFrame = Frame(assignFrame)
endFrame.grid(row=2, column=0, pady=3)
Label(endFrame, text="Fichero fin del día:", font=fuente).pack()
endFile = Entry(endFrame, width=22)
endFile.insert(0, "Aircrafts_next_day.txt")
endFile.pack()
Button(assignFrame, text="Guardar flota al final del día", width=22, bg=VERDE, fg="white",
       command=EndOfDayButton).grid(row=3, column=0, pady=3)

# Botones de gráficos
graphFrame = Frame(assignFrame)
graphFrame.grid(row=0, column=3, rowspan=6, padx=8)
Label(graphFrame, text="Gráficos", font=("Arial", 10, "bold"), fg=AZUL).pack()
Button(graphFrame, text="Vuelos programados por hora", width=26, bg=NARANJA, fg="white",
       command=PlotButton).pack(pady=2)
Button(graphFrame, text="Comparar algoritmos A y B", width=26, bg=NARANJA, fg="white",
       command=ComparisonButton).pack(pady=2)
Button(graphFrame, text="Rutas del avión seleccionado", width=26, bg=NARANJA, fg="white",
       command=RoutesSelectedButton).pack(pady=2)
Button(graphFrame, text="Rutas de todos los aviones", width=26, bg=NARANJA, fg="white",
       command=RoutesAllButton).pack(pady=2)
kmlFile = Entry(graphFrame, width=26)
kmlFile.insert(0, "rutas.kml")
kmlFile.pack(pady=(6, 0))
Button(graphFrame, text="Exportar rutas a Google Earth", width=26, bg=NARANJA, fg="white",
       command=KMLButton).pack(pady=2)

window.mainloop()



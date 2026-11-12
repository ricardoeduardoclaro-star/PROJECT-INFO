#Hecha en su mayooria con IA para que quede de manera bonita
# Interfaz gráfica (tkinter) para gestionar la aerolínea.

from tkinter import *
from tkinter import messagebox
from airline import *

# La aerolínea con la que trabaja la aplicación (empieza vacía)
airline = Airline("Mi aerolínea", [], [])


# ---------------- Funciones de los aviones ----------------

def ShowAircrafts():
    # Vuelve a llenar la lista de la pantalla con los aviones
    aircraftList.delete(0, END)
    for a in airline.fleet:
        aircraftList.insert(END, a.callsign + "   " + a.type + "   " + str(a.capacity) + " asientos")
    aircraftCount.config(text=str(len(airline.fleet)) + " aviones")


def LoadAircraftsButton():
    fleet = LoadAircrafts(aircraftFile.get())
    if len(fleet) == 0:
        messagebox.showerror("Error", "No se ha podido leer el fichero o no contiene aviones válidos")
    else:
        airline.fleet = fleet
        ShowAircrafts()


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
    # Comprobamos los datos antes de añadir
    if callsign == "" or type == "" or " " in callsign or " " in type:
        messagebox.showerror("Error", "Escribe callsign y tipo (sin espacios)")
    elif not capacity.isdigit():
        messagebox.showerror("Error", "La capacidad tiene que ser un número entero")
    else:
        AddAircraft(airline.fleet, Aircraft(callsign, type, int(capacity)))
        ShowAircrafts()
        callsignEntry.delete(0, END)
        typeEntry.delete(0, END)
        capacityEntry.delete(0, END)


def RemoveAircraftButton():
    seleccion = aircraftList.curselection()
    if len(seleccion) == 0:
        messagebox.showwarning("Aviso", "Selecciona un avión de la lista")
    else:
        callsign = airline.fleet[seleccion[0]].callsign
        RemoveAircraft(airline.fleet, callsign)
        ShowAircrafts()


# ---------------- Funciones de los vuelos ----------------

def ShowFlights():
    flightList.delete(0, END)
    for f in airline.operations:
        flightList.insert(END, f.ID + "   " + f.departureAirport + " " + f.departureTime +
                          "  ->  " + f.arrivalAirport + " " + f.arrivalTime +
                          "   " + str(f.passengers) + " pax")
    flightCount.config(text=str(len(airline.operations)) + " vuelos")


def LoadFlightsButton():
    flights = LoadFlights(flightFile.get())
    if len(flights) == 0:
        messagebox.showerror("Error", "No se ha podido leer el fichero o no contiene vuelos válidos")
    else:
        airline.operations = flights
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
        ShowFlights()


# ---------------- Gráfico ----------------

def PlotButton():
    if len(airline.operations) == 0:
        messagebox.showwarning("Aviso", "Primero carga o añade algún vuelo")
    else:
        airline.name = nameEntry.get()
        PlotFlights(airline)


# ================= Ventana =================

window = Tk()
window.title("Airline Management - Versión 1")
window.configure(bg="#e8eef5")

AZUL = "#1f4e79"
fuente = ("Arial", 10)

# Título y nombre de la aerolínea
Label(window, text="✈  Gestión de la aerolínea", font=("Arial", 18, "bold"),
      bg="#e8eef5", fg=AZUL).grid(row=0, column=0, columnspan=2, pady=10)
nameFrame = Frame(window, bg="#e8eef5")
nameFrame.grid(row=1, column=0, columnspan=2)
Label(nameFrame, text="Nombre de la aerolínea:", font=fuente, bg="#e8eef5").pack(side=LEFT)
nameEntry = Entry(nameFrame, width=25)
nameEntry.insert(0, airline.name)
nameEntry.pack(side=LEFT, padx=5)

# ---------- Columna de aviones ----------
aircraftFrame = LabelFrame(window, text=" Flota (aviones) ", font=("Arial", 12, "bold"),
                           fg=AZUL, padx=10, pady=10)
aircraftFrame.grid(row=2, column=0, padx=10, pady=10, sticky=N)

Label(aircraftFrame, text="Fichero:", font=fuente).grid(row=0, column=0, sticky=W)
aircraftFile = Entry(aircraftFrame, width=25)
aircraftFile.insert(0, "Aircrafts.txt")
aircraftFile.grid(row=0, column=1, columnspan=2)
Button(aircraftFrame, text="Cargar", width=10, bg=AZUL, fg="white",
       command=LoadAircraftsButton).grid(row=1, column=1, pady=3)
Button(aircraftFrame, text="Guardar", width=10, bg=AZUL, fg="white",
       command=SaveAircraftsButton).grid(row=1, column=2, pady=3)

aircraftList = Listbox(aircraftFrame, width=45, height=12, font=("Courier", 10))
aircraftList.grid(row=2, column=0, columnspan=3, pady=5)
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

Button(aircraftFrame, text="Añadir avión", width=14, bg="#2e8b57", fg="white",
       command=AddAircraftButton).grid(row=7, column=1, pady=5)
Button(aircraftFrame, text="Eliminar seleccionado", width=18, bg="#c0392b", fg="white",
       command=RemoveAircraftButton).grid(row=7, column=2, pady=5)

# ---------- Columna de vuelos ----------
flightFrame = LabelFrame(window, text=" Operaciones (vuelos) ", font=("Arial", 12, "bold"),
                         fg=AZUL, padx=10, pady=10)
flightFrame.grid(row=2, column=1, padx=10, pady=10, sticky=N)

Label(flightFrame, text="Fichero:", font=fuente).grid(row=0, column=0, sticky=W)
flightFile = Entry(flightFrame, width=25)
flightFile.insert(0, "operations.txt")
flightFile.grid(row=0, column=1, columnspan=3)
Button(flightFrame, text="Cargar", width=10, bg=AZUL, fg="white",
       command=LoadFlightsButton).grid(row=1, column=1, pady=3)
Button(flightFrame, text="Guardar", width=10, bg=AZUL, fg="white",
       command=SaveFlightsButton).grid(row=1, column=3, pady=3)

flightList = Listbox(flightFrame, width=50, height=12, font=("Courier", 10))
flightList.grid(row=2, column=0, columnspan=4, pady=5)
flightCount = Label(flightFrame, text="0 vuelos", font=fuente)
flightCount.grid(row=3, column=0, columnspan=4)

Label(flightFrame, text="ID:", font=fuente).grid(row=4, column=0, sticky=W)
idEntry = Entry(flightFrame, width=12)
idEntry.grid(row=4, column=1)
Label(flightFrame, text="Pasajeros:", font=fuente).grid(row=4, column=2, sticky=W)
paxEntry = Entry(flightFrame, width=12)
paxEntry.grid(row=4, column=3)
Label(flightFrame, text="Salida (ICAO):", font=fuente).grid(row=5, column=0, sticky=W)
depEntry = Entry(flightFrame, width=12)
depEntry.grid(row=5, column=1)
Label(flightFrame, text="Hora (HH:MM):", font=fuente).grid(row=5, column=2, sticky=W)
timeDEntry = Entry(flightFrame, width=12)
timeDEntry.grid(row=5, column=3)
Label(flightFrame, text="Llegada (ICAO):", font=fuente).grid(row=6, column=0, sticky=W)
arrEntry = Entry(flightFrame, width=12)
arrEntry.grid(row=6, column=1)
Label(flightFrame, text="Hora (HH:MM):", font=fuente).grid(row=6, column=2, sticky=W)
timeAEntry = Entry(flightFrame, width=12)
timeAEntry.grid(row=6, column=3)

Button(flightFrame, text="Añadir vuelo", width=14, bg="#2e8b57", fg="white",
       command=AddFlightButton).grid(row=7, column=1, pady=5)
Button(flightFrame, text="Eliminar seleccionado", width=18, bg="#c0392b", fg="white",
       command=RemoveFlightButton).grid(row=7, column=3, pady=5)

# ---------- Botón del gráfico ----------
Button(window, text="📊  Gráfico de vuelos en el aire por hora", font=("Arial", 12, "bold"),
       bg="#f39c12", fg="white", padx=10, pady=5,
       command=PlotButton).grid(row=3, column=0, columnspan=2, pady=10)

window.mainloop()


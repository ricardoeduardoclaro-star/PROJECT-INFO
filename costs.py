# costs.py
# Clase Costs: precios y costes que se usan para calcular el beneficio.


class Costs:
    def __init__(self, ticket, salary, fuelPerMinute):
        self.ticket = ticket                # precio de un billete (€)
        self.salary = salary                # sueldo de la tripulación por vuelo (€)
        self.fuelPerMinute = fuelPerMinute  # coste del combustible por minuto de vuelo (€)


def PrintCosts(costs):
    # Escribe en consola los costes
    print("TICKET:", costs.ticket, "€   SALARY:", costs.salary,
          "€   FUELPERMINUTE:", costs.fuelPerMinute, "€")


def LoadCosts(filename):
    # Lee el fichero línea a línea. Formato de cada línea:  NOMBRE VALOR
    #    TICKET 150
    #    SALARY 2500
    #    FUELPERMINUTE 35
    # Devuelve un objeto Costs, o None si el fichero no existe o le falta algún valor.
    try:
        F = open(filename, "r")
    except:
        return None

    ticket = -1
    salary = -1
    fuel = -1
    line = F.readline()
    while line != "":                  # "" quiere decir que ya no hay más líneas
        trozos = line.split()
        if len(trozos) == 2:
            try:
                valor = float(trozos[1])
            except:
                valor = -1
            nombre = trozos[0].upper()
            if nombre == "TICKET":
                ticket = valor
            elif nombre == "SALARY":
                salary = valor
            elif nombre == "FUELPERMINUTE":
                fuel = valor
        line = F.readline()
    F.close()

    if ticket < 0 or salary < 0 or fuel < 0:
        return None
    return Costs(ticket, salary, fuel)


def SaveCosts(costs, filename):
    # Guarda los costes en el fichero con el mismo formato que LoadCosts
    F = open(filename, "w")
    F.write("TICKET " + str(costs.ticket) + "\n")
    F.write("SALARY " + str(costs.salary) + "\n")
    F.write("FUELPERMINUTE " + str(costs.fuelPerMinute) + "\n")
    F.close()


# test section
if __name__ == "__main__":
    costs = Costs(150, 2500, 35)
    PrintCosts(costs)

    print("--- Cargamos costs.txt ---")
    costs = LoadCosts("costs.txt")
    PrintCosts(costs)

    print("--- Fichero que no existe ---")
    print(LoadCosts("noexiste.txt"))

    print("--- Guardamos otros valores y volvemos a cargar ---")
    SaveCosts(Costs(200, 3000, 40.5), "prueba_costes.txt")
    PrintCosts(LoadCosts("prueba_costes.txt"))

    print("--- Fichero al que le falta un valor ---")
    F = open("prueba_costes.txt", "w")
    F.write("TICKET 150\nSALARY 2500\n")
    F.close()
    print(LoadCosts("prueba_costes.txt"))

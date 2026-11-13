# PROJECT-INFO ## ✈️ Visió General del Projecte

### 📋 Versió 1: Fonaments i Gestió Bàsica
La **Versió 1** s'encarrega d'establir les bases del programa i de gestionar tota la informació essencial de la companyia aèria. D'una banda, defineix les dades clau: la flota d'avions (amb el seu model i capacitat) i els vols programats (amb els horaris i aeroports de sortida i arribada). 

Un dels punts forts d'aquesta primera etapa és que el sistema pot **llegir i desar informació automàticament des de fitxers de text**, incloent-hi filtres de seguretat per detectar errors d'escriptura i evitar que el programa falli. A més a més, tot això es connecta amb una **interfície gràfica molt visual i senzilla d'utilitzar**, la qual incorpora un gràfic de barres per veure d'un cop d'ull quants avions hi ha volant a cada hora del dia.

---

### 🔄 Versió 2: Intel·ligència, Algorismes i Rutes
La **Versió 2** dóna un salt important: passava de només mostrar informació a **prendre decisions automàtiques** per organitzar l'operativa diària de l'aerolínia. Les novetats principals són:

* **Gestió d'Aeroports:** S'afegeix un directori d'aeroports basat en codis oficials i coordenades geogràfiques reals per poder calcular posicions.
* **Algorismes d'Assignació de Vols:** El cervell d'aquesta versió són dos mètodes intel·ligents per repartir els vols entre els avions disponibles de manera automàtica:
  * **Algorisme A:** Assigna un màxim d'un vol per dia a cada avió, comprovant que tingui prou capacitat i estigui al lloc correcte.
  * **Algorisme B:** Permet que un mateix avió faci fins a dos vols al dia, exigint que l'aeroport d'arribada del primer coincideixi amb el de sortida del segon i respectant un descans mínim de dues hores.
* **Control de Fi de Jornada:** El programa calcula automàticament on es queda estacionat cada avió en acabar el dia i genera un fitxer actualitzat, preparat per fer servir com a punt de partida de la jornada següent.
* **Noves Visualitzacions:** S'incorpora un gràfic de barres comparatiu per veure l'eficiència de cada algorisme hora a hora, i un **mapa interactiu de rutes** on l'usuari pot triar un avió concret per veure tot el camí que ha recorregut.

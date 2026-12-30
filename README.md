# PROJECT-AIRLINE ## 

### Versió 1:
Serveix per començar el projecte i muntar tota la base de codi per gestionar la informació bàsica d'una aerolínia. El que fem és crear les classes principals per guardar la informació dels avions (amb el seu indicatiu, model i capacitat) i dels vols (amb codis d'aeroports, hores i passatgers). També fem funcions per llegir i desar tota aquesta informació des de fitxers de text, fent que el programa s'ocupi de gestionar errors si alguna línia està mal escrita. Per acabar, tot això es connecta amb una interfície gràfica senzilla feta amb tkinter i s'afegeix un gràfic de barres per veure quants vols hi ha a l'aire a cada hora del dia.

Link video: https://youtu.be/l8QPDRwiWh4

---

### Versió 2:
Coemença a assignar els vols programats als avions disponibles de manera automàtica. Primer de tot, afegim la ubicació inicial dels avions i un sistema per gestionar aeroports amb les seves coordenades geogràfiques. Després, implementem dos mètodes d'assignació diferents: l'algoritme A, on cada avió fa com a màxim un vol al dia, i l'algoritme B, que permet fer fins a dos vols si l'aeroport d'arribada del primer coincideix amb el de sortida del següent i hi ha un marge mínim de dues hores. A més a més, el programa calcula on acaba el dia cada avió per generar un fitxer nou actualitzat per al dia següent, i afegeix un gràfic de barres comparatiu i un mapa interactiu per veure les rutes de cada aparell.

Link video: https://youtu.be/VP_npwlhpow

---

### Versió 3:
Implementem l'algoritme C, que permet retardar la sortida d'un vol si així aconsegueix encaixar amb l'arribada d'un altre al mateix aeroport i respectar el marge mínim de dues hores. També afegim el càlcul de beneficis per als tres algorismes a partir dels ingressos (passatgers pel preu del bitllet) i de les despeses (sou fix de tripulació, combustible proporcional al temps de vol i taxes de cada aeroport, comptant dues vegades les escales), guardant aquests valors al fitxer costs.txt. També ampliem la interfície gràfica per mostrar els resultats i els beneficis de forma clara i afegim l'opció de seleccionar un avió i generar un fitxer PDF amb el seu pla de treball diari.

Link video: https://www.youtube.com/watch?v=gNnRR-2o2RE

---

### Versió 4 / VERSIÓ FINAL:
Afegim totes les funcions extres que hem pensat. En aquest cas, hem implementat un nou algoritme D, el qual està pensat per maximitzar els beneficis, aquest algoritme D també l'hem integrat als plots de les altres versions. També hem creat un nou plot estil esquema que mostra quan els avions estan ocupats fent els seus vols durant el dia, es veuen retards i temps que estan a terra. Una altra funció extra que hem posat és un plot que apareixen el número de vols per aeroport i els que falten. Seguidament, també hem creat la funció de informe de vols i de CO2, el qual són estadístiques per a cada ruta tenint en compte velocitats i distàncies. I per acabar, la última funció nova ésun simulador de dies de aerolínia, el qual posant el paràmetre de dies, et crea un plot per a cada algoritme i es veu el benefici al llarg del temps.

Link video: https://www.youtube.com/watch?v=gNnRR-2o2RE

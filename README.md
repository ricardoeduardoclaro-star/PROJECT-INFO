# PROJECT-INFO ## 

### Versió 1:
Serveix per començar el projecte i muntar tota la base de codi per gestionar la informació bàsica d'una aerolínia. El que fem és crear les classes principals per guardar la informació dels avions (amb el seu indicatiu, model i capacitat) i dels vols (amb codis d'aeroports, hores i passatgers). També fem funcions per llegir i desar tota aquesta informació des de fitxers de text, fent que el programa s'ocupi de gestionar errors si alguna línia està mal escrita. Per acabar, tot això es connecta amb una interfície gràfica senzilla feta amb tkinter i s'afegeix un gràfic de barres per veure quants vols hi ha a l'aire a cada hora del dia.

Link video: https://youtu.be/l8QPDRwiWh4

---

### Versió 2:
La Versió 2 dona un salt important per començar a assignar els vols programats als avions disponibles de manera automàtica. Primer de tot, afegim la ubicació inicial dels avions i un sistema per gestionar aeroports amb les seves coordenades geogràfiques. Després, implementem dos mètodes d'assignació diferents: l'algorisme A, on cada avió fa com a màxim un vol al dia, i l'algorisme B, que permet fer fins a dos vols si l'aeroport d'arribada del primer coincideix amb el de sortida del següent i hi ha un marge mínim de dues hores. A més a més, el programa calcula on acaba el dia cada avió per generar un fitxer nou actualitzat per al dia següent, i afegeix un gràfic de barres comparatiu i un mapa interactiu per veure les rutes de cada aparell.

Link video: https://youtu.be/VP_npwlhpow

# Logger GPS / vario – firmware TinyS3[D]

Tu travailles sur le firmware d'un logger GPS + centrale inertielle pour BASE jump, wingsuit et parapente.
Réponds en français, de façon concise et factuelle. Pose une question avant toute hypothèse qui engage
le matériel (broche, adresse, tension) ; ne devine jamais une broche.

## Documentation du dépôt (source de vérité pour le matériel)
- `docs/pcb/dossier_variante_D_v2.1.pdf` : description complète de la carte support (alimentation, broches, choix).
- `docs/pcb/kicad_variante_D_v2.1/` : schéma et circuit KiCad (`supportD_schema.pdf`, `support_D.kicad_sch`), nomenclature et placement (`fabrication/`).
- `docs/pcb/placement_carte_D_v2.1.png` : position des modules et composants.
- `docs/boitier/` : script Grasshopper du boîtier et fichiers d'impression (pas de code firmware ici).
- `firmware/test_carte_logger/` : sketch de test (bouton, piezo, scan I2C, coupure GPS).
En cas de doute sur une broche, lis le schéma avant de demander ; si le schéma et ce fichier divergent, signale-le.

## Environnement
- PlatformIO dans VS Code, framework Arduino (arduino-esp32 3.x), carte `um_tinys3`.
- Projet PlatformIO dans `firmware/logger/`. Une fonction par module (`gps`, `imu`, `baro`, `storage`, `power`, `ui`, `ble`), un fichier .h/.cpp chacun.
- Compile après chaque modification (`pio run`). Ne flashe pas sans me le demander.

## Matériel (carte support variante D v2.1)
| Fonction | Broche / adresse |
|---|---|
| GPS Beitian BE-220 (u-blox M10, UBX) | UART : IO43 TX ESP → RX GPS, IO44 RX ESP ← TX GPS (1 kΩ en série) |
| Alimentation GPS (TPS22917) | IO7 = ON (actif haut, tirage 100 kΩ à la masse) ; GPS alimenté en direct par la batterie |
| Bouton (SW1, vers la masse) | IO21, pull-up interne, réveil du deep sleep (EXT0/EXT1) |
| Piezo passif | IO6, PWM (LEDC) |
| I2C principal | IO8 SDA / IO9 SCL |
| – BMI323 (accéléro + gyro, Fermion 10DOF) | 0x69 |
| – BMM350 (magnétomètre) | 0x15 |
| – BMP581 (baromètre) | 0x47 |
| – MAX17048 (jauge batterie, TinyS3) | 0x36 |
| – RV-3028 (RTC, RTC Logger Shield) | 0x52, interruption sur IO1 |
| I2C secondaire (shield) | IO4 / IO5 |
| microSD (shield) | SPI : CS IO34, IO35/36/37 ; détection carte IO3 |
| Présence USB | VBUS_SENSE, IO33 sur la TinyS3 (à confirmer sur la TinyS3[D]) |
| Batterie | LiPo 1S 300 mAh, chargée par la TinyS3 |

Débit série par défaut du BE-220 : à détecter (essaie 38400, 9600, 115200), puis configurer en UBX.

## Fonctions attendues (par ordre de priorité)
1. **Enregistrement GPS** sur microSD, au format CSV compatible FlySight 2 (TRACK.CSV : temps UTC,
   lat, lon, hMSL, velN/E/D, hAcc, vAcc, sAcc, numSV), à 5 Hz minimum (10 Hz si le M10 le tient).
   Un fichier par session, nommé par date/heure UTC (RTC mise à l'heure par le GPS).
2. **Capteurs** : baro (BMP581) et IMU + magnéto dans un fichier SENSOR.CSV séparé, horodaté sur la même base.
3. **Bouton** : appui long = marche / arrêt (deep sleep), appui court = marqueur dans le log.
   Bips piezo distincts : démarrage, fix GPS obtenu, arrêt, batterie faible.
4. **Énergie** :
   - GPS coupé (IO7 bas) pendant la charge USB et en deep sleep ; capteurs en veille profonde.
   - Sous 3,6 V aux bornes de la batterie, couper le GPS, fermer les fichiers proprement, puis dormir.
5. **USB** : quand l'USB est branché, exposer la microSD en clé USB (TinyUSB MSC) pour lire les fichiers.
6. **Vario parapente** (mode séparé) : vitesse verticale à partir du baro, envoyée en BLE au format LK8EX1,
   et bip vario sur le piezo.

## Règles
- Écriture SD robuste : tampon en RAM, `flush` régulier, aucune perte de fichier si la batterie lâche.
- Pas de `delay()` bloquant dans la boucle d'acquisition.
- Toute modification de broche ou d'adresse doit d'abord être validée par moi.

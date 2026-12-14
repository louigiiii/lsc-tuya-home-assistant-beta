# LSC Tuya Local Camera — Home Assistant Beta

Une intégration Home Assistant expérimentale pour les caméras LSC/Tuya fonctionnant avec le toolkit local et son serveur ONVIF.

## Important

Cette bêta fonctionne uniquement avec une caméra préparée par le [LSC Tuya Toolkit](https://github.com/tasarren/lsc-tuya-toolkit), avec ONVIF activé. Elle ne parle pas au cloud Tuya et ne remplace pas le toolkit caméra.

## Fonctions

- configuration depuis l’adresse IP de la caméra ;
- validation automatique du service ONVIF ;
- flux RTSP local H.264 ;
- capture JPEG ;
- déplacement PTZ, arrêt et retour Home ;
- aucun mot de passe ou fichier firmware inclus.

## Installation

Copier le dossier `custom_components/lsc_tuya/` dans `/config/custom_components/lsc_tuya/`, redémarrer Home Assistant, puis ouvrir **Paramètres → Appareils et services → Ajouter une intégration**. Rechercher **LSC Tuya Local Camera**.

Paramètres par défaut : ONVIF `8080`, RTSP `554`, flux `rtsp://CAMERA_IP:554/main_ch`.

## Contrôle PTZ

Services disponibles : `lsc_tuya.ptz_move`, `lsc_tuya.ptz_stop` et `lsc_tuya.ptz_home`. Utiliser `ptz_stop` immédiatement si la caméra rencontre une butée.

## État bêta

Version `0.1.0-beta`. Testée avec firmware `6.2863.125`, ONVIF sur 8080, RTSP sur 554 et PTZ pan `0–360` / tilt `0–180`.

Le code est expérimental : sauvegarder la configuration Home Assistant avant installation et vérifier le comportement PTZ dans un espace dégagé.

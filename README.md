# LSC Tuya Local Camera — Home Assistant Beta

Une intégration Home Assistant expérimentale pour les caméras LSC/Tuya fonctionnant avec le toolkit local et son serveur ONVIF.

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=louigiiii&repository=lsc-tuya-home-assistant-beta&category=integration)


## Important

Cette bêta fonctionne uniquement avec une caméra préparée par le [LSC Tuya Toolkit](https://github.com/tasarren/lsc-tuya-toolkit), avec ONVIF activé. Elle ne parle pas au cloud Tuya et ne remplace pas le toolkit caméra.

## Fonctions

- configuration depuis l’adresse IP de la caméra ;
- validation automatique du service ONVIF ;
- flux RTSP local H.264 ;
- capture JPEG ;
- déplacement PTZ, arrêt et retour Home ;
- aucun mot de passe, fichier firmware ou adresse IP privée inclus.

## Installation via Marketplace

1. Ouvrir **Paramètres → Marketplace → Ajouter depuis un lien**.
2. Coller l’URL du dépôt : `https://github.com/louigiiii/lsc-tuya-home-assistant-beta`.
3. Installer l’intégration, puis redémarrer Home Assistant si demandé.
4. Ajouter **LSC Tuya Local Camera** dans **Paramètres → Appareils et services**.

Le bouton ci-dessus ouvre directement le flux de configuration après installation.

## Configuration

- Adresse caméra : `CAMERA_IP`
- Port ONVIF : `8080`
- Port RTSP : `554`
- Flux : `rtsp://CAMERA_IP:554/main_ch`

## Contrôle PTZ

Services disponibles : `lsc_tuya.ptz_move`, `lsc_tuya.ptz_stop` et `lsc_tuya.ptz_home`.

## État bêta

Version expérimentale `0.1.0`. Testée avec firmware `6.2863.125`, ONVIF sur 8080, RTSP sur 554 et PTZ pan `0–360` / tilt `0–180`. Vérifier le comportement PTZ dans un espace dégagé.

Aucun mot de passe de caméra, fichier firmware ou donnée privée n’est inclus dans ce dépôt.

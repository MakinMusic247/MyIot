# MyIoT Self-Hosted IoT Platform

## Overview
This project allows you to host your own IoT platform for:
*   Device registration/provisioning
*   Real time-telemitry and data storage
*   Monitoring dashboards for IoT devices
*   Events, rule-based (IFTT)
*   OTA updates

It is a docker based platform allowing you to deploy on your own network, connecting to and managing your own IoT devices without exposing them to the internet. The main components are:
*   nginx: reverse proxy, gateway between devices and backend, handles mTLS client certificate verification. 
*   Mosquitto: MQTT broker for IoT device connection
*   backend: python FastAPI based backend
*   databases: device registration and time series data
*   frontend: IoT device dasboard. View charts, create alert rules, etc

## Get started
1.  Prerequisites: Install git and docker
*   Git: https://git-scm.com/install/
*   Docker: https://www.docker.com/get-started/
<br></br>
2.  Clone the repository
*   *git clone https://github.com/MakinMusic247/MyIot.git*
*   *cd '/MyIoT/src'*
<br></br>
3.  Configure the environment
*   create a .env file in MyIoT/src (copy contents of .env.example and set a password)
*   Create a passwd file for mosquitto (MyIot/src/mosquitto/passwd) with the format "MQTT_USERNAME:MQTT_PASSWORD". Replace with your generated username and password from the previous step
<br></br>
4.  Run the application
*   *docker compose -f docker-compose.yml up -d --build* or *docker compose -f docker-compose.minimal.yml up -d --build*
*   docker-compose.yml: main build with nginx, Mosquitto, FastAPI backend, PostgreSQL, Adminer, frontend
*   docker-compose.minimal.yml: lightweight build with nginx, Mosquitto, FastAPI backend (SQLite database), frontend



## Troubleshooting

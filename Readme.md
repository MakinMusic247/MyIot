# MyIoT Self-Hosted IoT Platform

## Overview
This project allows you to host your own IoT platform for:
*   Device registration/provisioning
*   Real time-telemitry and data storage
*   Monitoring dashboards for IoT devices
*   Events, rule-based (IFTT)
*   OTA updates

It is a docker based platform allowing you to deploy on your own network, connecting to and managing your own IoT devices without exposing them to the internet. The main components are:
*   nginx: webserver that routes requests and hosts the frontend 
*   Mosquitto: MQTT broker for IoT device messaging
*   backend: Python FastAPI based backend
*   database: device registration and time series data
*   frontend: React/Typescript IoT device dasboard. View charts, create alert rules, etc


<video src="Resources/my-iot-dashboard-live-recording.mp4" width="100%" controls></video>


### How It Works
<image src="Resources/my_iot_architecture_high_level.png"></image>

1.  The MyIot frontend, backend, MQTT broker and database are built and run in docker containers using docker-compose 
2.  IoT devices, such as an ESP32 send telemetry to the MQTT broker (Mosquitto) container. Mosquitto subscribes to any messages in the device/# topic
    *   On device startup publish an MQTT message to the topic <b>device/{device id}/hello</b> with the json body <b>{ id: "...", "ip: "...", type: "...", inputs: [...], ... }</b>. The backend checks if a device with {device_id} already exists and adds it to the database with status = pending
    *   If successful, the device then begins periodically sending telemetry to Mosquitto to the topic <b>device/{device id}/telemetry</b> with the json body <b>{ id: "...", time: "...", metrics: "[...]", values: "[...]", unit: "[...]", "..." }</b>
3.  The MQTT messages are forwarded to the Python backend, which routes the MQTT messages to the relevant database table and publishes an event on the EventBus. subscribers can receive the event and process other tasks (e.g. alerts, analytics, trigger other devices, etc)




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
*   *docker compose -f docker-compose.yml up -d --build* or *docker compose -f docker-compose.lite.yml up -d --build*
*   docker-compose.yml: main build with nginx, Mosquitto, FastAPI backend, PostgreSQL, Adminer, frontend
*   docker-compose.lite.yml: lightweight build with nginx, Mosquitto, FastAPI backend (SQLite database), frontend
*   docker-compose.pi.yml: lightweight build with nginx, Mosquitto, FastAPI backend (SQLite database), frontend. Resource-limited devices like the Raspberry Pi are slow to build some containers, so the images are built and pushed to the Raspberry Pi






## Troubleshooting
### Docker Container Issues
*   Check that containers are running: <i>docker compose -f docker-compose.yml ps</i>
*   View container logs: <i>docker compose -f docker-compose.lite.yml logs -f</i>

### Docker Networking Issues


### Mosquitto MQTT Messaging Issues
*   Subscribe/publish a test MQTT message:
1.  cd ~/MyIoT/src
2.  set -a; . ./.env set +a
3.  docker exec mosquitto mosquitto_sub -h localhost -u "$MQTT_USERNAME" -P "$MQTT_PASSWORD" -t 'test/#' -v
4.  mosquitto_pub -h my-iot-pi.local -p 1883 -u sensors -P '{password}' -t devices/0/hello -m "hello with auth"
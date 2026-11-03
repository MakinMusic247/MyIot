# Mosquitto MQTT Broker

## Overview
An MQTT broker that listens for data sent from IoT devices

## Testing
### Publish a message with the Client ID "my_docker_client"
docker run --rm -it eclipse-mosquitto mosquitto_pub -h 172.17.0.1 -t "test/topic" -m "Hello" -i "my_docker_client"

### Terminal 1: subscribe
docker compose exec mosquitto mosquitto_sub -t "devices/#" -v
### Terminal 2: publish a test message
docker compose exec mosquitto mosquitto_pub -t "devices/test-01/telemetry" -m '{"v":1,"readings":[]}'

#!/bin/sh
set -e

rm -f /mosquitto/passwd
mosquitto_passwd -c -b /mosquitto/passwd "$MQTT_USERNAME" "$MQTT_PASSWORD"
chown mosquitto:mosquitto /mosquitto/passwd
chmod 0700 /mosquitto/passwd

exec mosquitto -c /mosquitto/config/mosquitto.conf
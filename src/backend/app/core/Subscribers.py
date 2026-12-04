""" EventBus initial subscribers """



class MqttTelemetryListener:
    """ Subscribe to any new MQTT telemetry """
    name = "mqtt_telemetry_listener"
    event = "humidity"

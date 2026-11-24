'''
    MQTT client that listens to the mosquitto container
    reference: https://github.com/eclipse-paho/paho.mqtt.python/tree/master
'''

# import context  # Ensures paho is in PYTHONPATH
import paho.mqtt.client as mqtt
import os


# BROKER_HOST = 'host.docker.internal'  # Update this with your broker's address if necessary
# BROKER_PORT = 1883
# TOPIC = '/devices'
BROKER_HOST = os.environ.get("MQTT_HOST", "mosquitto")
BROKER_PORT = int(os.environ.get("MQTT_PORT", "1883"))
TOPIC = "devices/#" # receive any message in the /devices topic (e.g. devices/<id>/hello, devices/<id>/humidity)
USERNAME = os.environ.get("MQTT_USERNAME", "sensors")
PASSWORD = os.environ.get("MQTT_PASSWORD", "change-me")



class MQTTClient(mqtt.Client):

    def on_connect(self, mqttc, obj, flags, reason_code, properties):
        print("rc: "+str(reason_code))
        self.subscribe(TOPIC, qos=1)

    def on_connect_fail(self, mqttc, obj):
        print("Connect failed")

    def on_message(self, mqttc, obj, msg):
        print(msg.topic+" "+str(msg.qos)+" "+str(msg.payload))
        # TODO: split message by sub topic and trigger actions

    def on_publish(self, mqttc, obj, mid, reason_codes, properties):
        print("mid: "+str(mid))

    def on_subscribe(self, mqttc, obj, mid, reason_code_list, properties):
        print("Subscribed: "+str(mid)+" "+str(reason_code_list))


    def start(self):
        self.connect_async(BROKER_HOST, BROKER_PORT, keepalive=60)
        self.loop_start()


    # set the username and password
    def setup(self):
        if USERNAME and PASSWORD:
            self.username_pw_set(USERNAME, PASSWORD)
        print("Username and password not set")
    

    # def on_log(self, mqttc, obj, level, string):
    #     print(string)

    # def run(self):
    #     self.connect_async(BROKER_HOST, BROKER_PORT, keepalive=60)
    #     # self.subscribe("$SYS/#", 0)
    #     self.subscribe(TOPIC)

    #     rc = 0
    #     while rc == 0:
    #         rc = self.loop()
    #     return rc


# If you want to use a specific client id, use
# mqttc = MyMQTTClass("client-id")
# but note that the client id must be unique on the broker. Leaving the client
# id parameter empty will generate a random id for you.
# mqttc = MyMQTTClass(mqtt.CallbackAPIVersion.VERSION2)
# rc = mqttc.run()
# print("rc: "+str(rc))
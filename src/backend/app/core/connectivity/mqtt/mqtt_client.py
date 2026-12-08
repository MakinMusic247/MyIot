'''
    MQTT client that listens to the mosquitto container
    reference: https://github.com/eclipse-paho/paho.mqtt.python/tree/master
'''

# import context  # Ensures paho is in PYTHONPATH
import paho.mqtt.client as mqtt
import os
import logging
from app.core.connectivity.mqtt.message_router import MessageRouter, get_message_router
import asyncio


# BROKER_HOST = 'host.docker.internal'  # Update this with your broker's address if necessary
# BROKER_PORT = 1883
# TOPIC = '/devices'
BROKER_HOST = os.environ.get("MQTT_HOST", "mosquitto")
BROKER_PORT = int(os.environ.get("MQTT_PORT", "1883"))
TOPIC = "devices/#" # receive any message in the /devices topic (e.g. devices/<id>/hello, devices/<id>/humidity)
USERNAME = os.environ.get("MQTT_USERNAME", "sensors")
PASSWORD = os.environ.get("MQTT_PASSWORD", "change-me")


logger = logging.getLogger(__name__)


class MQTTClient(mqtt.Client):

    def __init__(self, *args, loop: asyncio.AbstractEventLoop, **kwargs):
        super().__init__(*args, **kwargs)
        self._event_loop = loop # lets the MQTT client use FastAPIs running event loop
        self._router = get_message_router() # get the message router which routes the messages
        self._setup = False


    def on_connect(self, mqttc, obj, flags, reason_code, properties):
        print("rc: "+str(reason_code))
        self.subscribe(TOPIC, qos=1)

    def on_connect_fail(self, mqttc, obj):
        print("Connect failed")

    def on_message(self, mqttc, obj, msg):
        try:
            print(msg.topic+" "+str(msg.qos)+" "+str(msg.payload))
            payload_string = ""
            try:
                payload_string = msg.payload.decode("utf-8")
            except UnicodeDecodeError:
                logger.warning("Non-UTF-8 payload on %s: %r", msg.topic, msg.payload[:80])
                payload_string = msg.payload.decode("latin-1") # Fallback if not text

            payload_string = str(payload_string) # ensure string
    
            # Send the message and topic for routing to relevant services
            asyncio.run_coroutine_threadsafe(
                self._router.submit(msg.topic, payload_string), self._event_loop
            )
        except:
            logger.exception("Error handling MQTT message on %s", msg.topic)
        

    def on_publish(self, mqttc, obj, mid, reason_codes, properties):
        print("mid: "+str(mid))

    def on_subscribe(self, mqttc, obj, mid, reason_code_list, properties):
        print("Subscribed: "+str(mid)+" "+str(reason_code_list))


    def start(self):
        if not self._setup:
            self.setup()
        self.connect_async(BROKER_HOST, BROKER_PORT, keepalive=60)
        self.loop_start()


    # set the username and password
    def setup(self):
        if USERNAME and PASSWORD:
            self.username_pw_set(USERNAME, PASSWORD)
        else:
            logger.warning("MQTT username/password not set")
    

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
""" 
    EventHandler services
    Async functions that process events
"""


import asyncio
import logging
import json
from typing import Dict, Any
import operator

from app.core.EventBus import Event
from app.core.connectivity.ui.ui_service import UIService, get_ui_service
from app.core.services.TelemetryService import TelemetryService, get_telemetry_service
from app.core.services.DeviceService import DeviceService, get_device_service
from app.core.services.RuleService import RuleService, get_rule_service
from app.core.services.NotificationService import NotificationService, get_notification_service
from app.core.database.models import Telemetry, Rule, utcnow
from app.core.database.schemas import TelemetryDTO, TelemetryData, DeviceCreateDTO, RuleDTO, RuleAction, NotificationDTO, Operator, RuleActionType, RuleAlertChannel

logger = logging.getLogger(__name__)


operators = {
    ">": operator.gt,
    "<": operator.lt,
    ">=": operator.ge,
    "<=": operator.le,
    "==": operator.eq,
    "!=": operator.ne
}



class DeviceTelemetryService:
    """ Handles device-related events - initial registration, telemetry, actions """

    def __init__(self, loop: asyncio.AbstractEventLoop):
        self._event_loop = loop # lets the service use FastAPIs running event loop
        self._ui_service = get_ui_service()


    async def on_device_connected(self, event:Event) -> None:
        """ initial device connection - check if already exists or add to database with status = pending """
        try:
            payload = event.payload
            print("device connected: ", payload)
            device_id = payload.get("device_id")
            message = payload.get("raw_message")

            logger.info(f"Device with {device_id} connected. Checking if registered")
            print(f"Device with {device_id} connected. Checking if registered")
            print("message: ", message)

            existing = get_device_service().get(device_id)
            if existing:
                logger.info(f"Device {device_id} already exists")
                print(f"Device {device_id} already exists")
                return None

            # convert payload raw json into json object --> DeviceCreateDTO
            data_dict = json.loads(message)
            device = DeviceCreateDTO(**data_dict)
            
            new_device = get_device_service().create(device)
            print(f"Device created: {new_device}")
            return new_device
        
        except Exception as ex:
            logger.error(f"Error: {ex}")

        return None

    
    async def on_device_telemetry(self, event:Event) -> None:
        """ receive telemetry from device """
        print(f"Telemetry received from device")

        try:
            payload = event.payload
            device_id = payload.get("device_id")
            raw_telemetry = payload.get("raw_telemetry")

            logger.info(f"Telemetry received from device {device_id}")
            print(f"Telemetry received from device {device_id}: {raw_telemetry}")

            # Add telemetry to database
            try:
                telemetry = TelemetryDTO.model_validate_json(raw_telemetry)
                await asyncio.to_thread(
                    get_telemetry_service().add,
                    telemetry,
                )
            except Exception as ex:
                print("Error saving telemetry:", ex)

            # broadcast the server-sent event to connected web clients
            await self._ui_service.broadcast_sse(event="telemetry", message=raw_telemetry)
        except Exception as ex:
            print("Error:", ex)
        



class DeviceRulesService:
    """ Handles device-related rules - if condition is met trigger downstream notifications/alerts/actions """

    def __init__(self, loop: asyncio.AbstractEventLoop):
        self._event_loop = loop         # lets the service use FastAPIs running event loop
        self.rules = self.get_rules()   # get rules from DB
        self._ui_service = get_ui_service()


    def get_rules(self) -> list[RuleDTO]:
        # Get rules from rules database table
        rules = get_rule_service().get_all()
        return [RuleDTO.model_validate(r) for r in rules] # convert database model to DTO schema (easier access to nested props)


    async def on_device_telemetry(self, event:Event) -> None:
        """ receive telemetry from device """
        print(f"Telemetry received from device - checking rules")

        try:
            self.rules = self.get_rules()

            if not self.rules:
                print(f"No rules to check")
                return

            payload = event.payload
            device_id = payload.get("device_id")
            raw_telemetry = payload.get("raw_telemetry")

            logger.info(f"Telemetry received from device {device_id}")
            print(f"Telemetry received from device {device_id}: {raw_telemetry}")

            # check the rules and trigger actions/alerts
            telemetry = TelemetryDTO.model_validate_json(raw_telemetry)
            actions, notifications = self.check_rules(telemetry)

            # bulk send notifications
            if notifications:
                await asyncio.gather(*(self.send_notification(n) for n in notifications))

        except Exception as ex:
            print("Error:", ex)



    def check_rules(self, telemetry: TelemetryDTO):
        """ Check if incoming telemetry meets any rule conditions """
        print(f"Checking rule conditions")

        # 1. Get all rules that match the incoming device_id [ { "name": "humidity rule", "device_ids": [ "1", "2"... ] }, ... ]
        #   Any device_id listed in a rule can be triggered (e.g. any bedroom humidity too high triggers the rule)
        #   Now have a list of rules (humidity, temperature, etc)
        # 2. Need to get all of the samples that match any of the rules (reject samples that don't have targeted metrics)
        #   Get all samples with one of the target metrics (e.g. temp/humidity)
        #   Loop through each sample - check against the rule (e.g. above threshold)
        #   todo: handle window and cooldown
        # 3. Return a set of notification and actions to perform
        #   Don't duplicate actions (e.g. notify twice, turn on aircon twice)

        actions: list[RuleAction] = []              # actions to complete
        notifications: list[NotificationDTO] = []   # notifications to send


        # 1. Get any rules for the incoming device
        device_rules = [rule for rule in self.rules if telemetry.device_id in rule.device_ids] # get rules where device_id matches telemetry device_id
        if not device_rules:
            print(f"No matching rules to device_id {telemetry.device_id}")
            return

        print(f"matching device rules = {device_rules}")

        # 2. Check the target metric matches from the current rules
        # target_metrics = {
        #     metric for rule in device_rules for metric in rule.metric # create a set of metrics from the device_rules
        # }
        metrics = [rule.metric for rule in self.rules]
        print(f"target metrics = {metrics}")
        matching_samples = [ sample for sample in telemetry.data if sample.metric in metrics ]
        print(f"matching samples = {matching_samples}")

        # 3. for each sample in telemetry.data --> check if the matching rules has a condition met
        for i, sample in enumerate(matching_samples):
            print(f"samples[{i}]: {sample.metric} = {sample.value} {sample.unit}")
            # check rule conditions
            rules = [rule for rule in self.rules if sample.metric == rule.metric] # get rules that match the current sample metric
            print(f"matching rules to check: {[rule.label for rule in rules]}")
            # loop through each rule for this metric and check the condition is met
            for rule in rules:
                if self.check_condition(sample, rule): # check if the rule condition is met
                    # rule condition met --> add the actions and create notifications
                    print("condition met")
                    actions.append(rule.actions) # append the actions to the list
                    notifications.append(self.create_notification(rule))
                    

        # ensure actions and notifications unique
        # TODO: check cases where duplicate actions could interrupt (e.g. temperature and humidity rules both trigger an airconditioner on action)
        print(actions, "\n" , notifications)

        return (actions, notifications)
        
        
                        
    def check_condition(self, data: TelemetryData, rule: RuleDTO):
        """ check an incoming telemetry sample against the matching rules """

        print(f"Checking incoming {data.metric} vs rule ({rule.label})")

        # check condition matches
        # res = operators[rule.operator.value](data.value, rule.threshold) # check the result
        if rule.operator == Operator.GREATER_THAN:
            print(f"Checking {data.value} > {rule.threshold}")
            return data.value > rule.threshold
        elif rule.operator == Operator.LESS_THAN:
            print(f"Checking {data.value} < {rule.threshold}")
            return data.value < rule.threshold
        if rule.operator == Operator.GREATER_THAN_OR_EQUAL_TO:
            print(f"Checking {data.value} >= {rule.threshold}")
            return data.value >= rule.threshold
        elif rule.operator == Operator.LESS_THAN_OR_EQUAL_TO:
            print(f"Checking {data.value} <= {rule.threshold}")
            return data.value <= rule.threshold
        if rule.operator == Operator.EQUAL:
            print(f"Checking {data.value} == {rule.threshold}")
            return data.value == rule.threshold
        elif rule.operator == Operator.NOT_EQUAL:
            print(f"Checking {data.value} != {rule.threshold}")
            return data.value != rule.threshold
        else:
            return False
        

    def create_notification(self, rule: RuleDTO) -> NotificationDTO:
        print("creating notification")
        notification = NotificationDTO(
            message=rule.label,
            context_id=rule.id,
            context_type=rule.name
        )

        # add notification to database
        _notification = get_notification_service().create(notification)

        return notification


    async def send_notification(self, notification: NotificationDTO):
        # Send server sent event to frontend
        await self._ui_service.broadcast_sse(event="notification", message=notification.model_dump_json())

        




    


    



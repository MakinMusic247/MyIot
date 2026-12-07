/* Get the device info from the backend DB */

import type { Device } from "../../data/devices";
import { INITIAL_DEVICES_STORE } from "../../data/devices";

export function useDevices(): Device[] {
    return INITIAL_DEVICES_STORE; // TODO: hardcoded - replace with API call
}
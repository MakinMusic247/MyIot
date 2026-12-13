/* Helper function to fetch devices data */

import type { Device } from "../data/devices";


/* fetch devices from backend */
export async function fetchDevices(): Promise<Device[]> {
    const res = await fetch(`/api/devices`);
    if (!res.ok) throw new Error(`Device request failed: ${res.status}`);
    return res.json();
}


export async function fetchDevice(deviceId: string): Promise<Device> {
    const res = await fetch(`/api/devices?device_id=${encodeURIComponent(deviceId)}`);
    if (!res.ok) throw new Error(`Device request failed: ${res.status}`);
    return res.json();
}


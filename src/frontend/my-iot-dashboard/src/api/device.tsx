/* Helper function to fetch devices data */

import type { Device } from "../data/devices";

export type DeviceUpdate = Partial<Omit<Device, 'id'>>;


/* fetch devices from backend */
export async function fetchDevices(): Promise<Device[]> {
    const res = await fetch(`/api/devices`);
    if (!res.ok) throw new Error(`Device request failed: ${res.status}`);
    return res.json();
}


export async function fetchDevice(deviceId: string): Promise<Device> {
    // const res = await fetch(`/api/devices?device_id=${encodeURIComponent(deviceId)}`);
    const res = await fetch(`/api/devices/${encodeURIComponent(deviceId)}`);
    if (!res.ok) throw new Error(`Device request failed: ${res.status}`);
    return res.json();
}



export async function createDevice(device: Device): Promise<Device> {
    const res = await fetch(`/api/devices`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(device),
    });
    if (!res.ok) throw new Error(`Device request failed: ${res.status}`);
    return res.json();
}


export async function updateDevice(deviceId: string, device: DeviceUpdate): Promise<Device> {
    const res = await fetch(`/api/devices/${encodeURIComponent(deviceId)}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(device),
    });
    if (!res.ok) throw new Error(`Device request failed: ${res.status}`);
    return res.json();
}


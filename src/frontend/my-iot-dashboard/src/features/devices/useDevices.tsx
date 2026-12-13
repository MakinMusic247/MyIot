/* Get the device info from the backend DB */

import type { Device } from "../../data/devices";
import { INITIAL_DEVICES_STORE } from "../../data/devices";
import { fetchDevices } from "../../api/device";
import { useQuery, keepPreviousData } from '@tanstack/react-query';
import { data } from "react-router";

import { USE_MOCKS } from "../../config";


export function useDevices(): Device[] {
    if(USE_MOCKS) return INITIAL_DEVICES_STORE; // local dev mock data 

    /* query the backend to fetch all devices */
    const { data: devices = [], isLoading, error } = useQuery({
        queryKey: ['devices'],
        queryFn: () => fetchDevices(),
        placeholderData: keepPreviousData,
    });

    return devices;

}
/* Get the device info from the backend DB */

import type { Room } from "../../data/rooms";
import { INITIAL_ROOMS_STORE } from "../../data/rooms";

export function useRooms(): Room[] {
    return INITIAL_ROOMS_STORE; // TODO: hardcoded - replace with API call
}
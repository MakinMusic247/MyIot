/* Helper function to fetch rooms data */

import type { Room } from "../data/rooms";


/* fetch rooms from backend */
export async function fetchRooms(): Promise<Room[]> {
    const res = await fetch(`/api/rooms`);
    if (!res.ok) throw new Error(`Room request failed: ${res.status}`);
    return res.json();
}


export async function fetchRoom(roomId: number): Promise<Room> {
    const res = await fetch(`/api/rooms?id=${encodeURIComponent(roomId)}`);
    if (!res.ok) throw new Error(`Room request failed: ${res.status}`);
    return res.json();
}


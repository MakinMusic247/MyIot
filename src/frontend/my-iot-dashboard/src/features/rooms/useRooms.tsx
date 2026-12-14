/* Get the device info from the backend DB */

import { useQuery, keepPreviousData } from '@tanstack/react-query';
import { data } from "react-router";

import type { Room } from "../../data/rooms";
import { INITIAL_ROOMS_STORE } from "../../data/rooms";
import { USE_MOCKS } from "../../config";
import { fetchRooms } from '../../api/room';


export function useRooms(): Room[] {
    if(USE_MOCKS) return INITIAL_ROOMS_STORE; // local dev mock data 
    
        /* query the backend to fetch all rooms */
        const { data: rooms = [], isLoading, error } = useQuery({
            queryKey: ['rooms'],
            queryFn: () => fetchRooms(),
            placeholderData: keepPreviousData,
        });
    
        return rooms;
}
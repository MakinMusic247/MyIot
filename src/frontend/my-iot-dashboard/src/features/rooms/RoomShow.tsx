import * as React from 'react';
import { useNavigate, useParams } from 'react-router';

import Box from '@mui/material/Box';

import { useDialogs } from '../../templates/dashboard/hooks/useDialogs/useDialogs';
import useNotifications from '../../templates/dashboard/hooks/useNotifications/useNotifications';
import PageContainer from '../../templates/dashboard/components/PageContainer';

import {
  deleteOne as deleteRoom,
  getOne as getRoom,
} from '../../data/rooms';
import type { Room } from '../../data/rooms';




/*
    Create a new room
*/
export default function RoomShow(){

    const { roomId } = useParams(); // Get the room id from the nav params
    const navigate = useNavigate();

    const dialogs = useDialogs();
    const notifications = useNotifications();

    // Create the states
    const [room, setRoom] = React.useState<Room | null>(null);
    const [isLoading, setIsLoading] = React.useState(true);
    const [error, setError] = React.useState<Error | null>(null);


    const pageTitle = `Room ${roomId}`;

    return(
        <PageContainer
            title={pageTitle}
            breadcrumbs={[
                { title: 'Rooms', path: '/rooms' },
                { title: pageTitle },
            ]}
        >
            {/* <Box sx={{ display: 'flex', flex: 1, width: '100%' }}>{renderShow}</Box> */}
        </PageContainer>
    );

}
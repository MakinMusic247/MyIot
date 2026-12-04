import * as React from 'react';
import { useNavigate, useParams } from 'react-router';

import Box from '@mui/material/Box';

import { useDialogs } from '../../templates/dashboard/hooks/useDialogs/useDialogs';
import useNotifications from '../../templates/dashboard/hooks/useNotifications/useNotifications';
import PageContainer from '../../templates/dashboard/components/PageContainer';





/*
    Create a new room
*/
export default function RoomEdit(){

    const { roomId } = useParams(); // Get the room id from the nav params
    const navigate = useNavigate();

    const dialogs = useDialogs();
    const notifications = useNotifications();

    
    return(
        <PageContainer
            title={`Edit Room ${roomId}`}
            breadcrumbs={[
                { title: 'Rooms', path: '/rooms' },
                { title: `Room ${roomId}`, path: `/rooms/${roomId}` },
                { title: 'Edit' },
            ]}
        >
        </PageContainer>
    );

}
import * as React from 'react';
import { useNavigate, useParams } from 'react-router';

import Box from '@mui/material/Box';

import { useDialogs } from '../../templates/dashboard/hooks/useDialogs/useDialogs';
import useNotifications from '../../templates/dashboard/hooks/useNotifications/useNotifications';
import PageContainer from '../../templates/dashboard/components/PageContainer';





/*
    Create a new room
*/
export default function RoomCreate(){

    
    return(
        <PageContainer  title="New Room" breadcrumbs={[{ title: 'Rooms', path: '/rooms' }, { title: 'New' }]} >

            <Box>
                <label>New room</label>
            </Box>

            {/* <RoomForm
                formState={formState}
                onFieldChange={handleFormFieldChange}
                onSubmit={handleFormSubmit}
                onReset={handleFormReset}
                submitButtonLabel="Create" /> */}
        </PageContainer>
    );

}
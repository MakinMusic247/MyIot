import * as React from 'react';
import { useNavigate, useParams } from 'react-router';

import Box from '@mui/material/Box';

import { useDialogs } from '../../templates/dashboard/hooks/useDialogs/useDialogs';
import useNotifications from '../../templates/dashboard/hooks/useNotifications/useNotifications';
import PageContainer from '../../templates/dashboard/components/PageContainer';





/*
    Create a new device
*/
export default function DeviceEdit(){

    const { deviceId } = useParams(); // Get the device id from the nav params
    const navigate = useNavigate();

    const dialogs = useDialogs();
    const notifications = useNotifications();

    
    return(
        <PageContainer
            title={`Edit Device ${deviceId}`}
            breadcrumbs={[
                { title: 'Devices', path: '/devices' },
                { title: `Device ${deviceId}`, path: `/devices/${deviceId}` },
                { title: 'Edit' },
            ]}
        >
        </PageContainer>
    );

}
import * as React from 'react';
import { useNavigate, useParams } from 'react-router';

import Box from '@mui/material/Box';

import { useDialogs } from '../../templates/dashboard/hooks/useDialogs/useDialogs';
import useNotifications from '../../templates/dashboard/hooks/useNotifications/useNotifications';
import PageContainer from '../../templates/dashboard/components/PageContainer';

import {
  deleteOne as deleteDevice,
  getOne as getDevice,
} from '../../data/devices';
import type { Device } from '../../data/devices';




/*
    Create a new device
*/
export default function DeviceShow(){

    const { deviceId } = useParams(); // Get the device id from the nav params
    const navigate = useNavigate();

    const dialogs = useDialogs();
    const notifications = useNotifications();

    // Create the states
    const [device, setDevice] = React.useState<Device | null>(null);
    const [isLoading, setIsLoading] = React.useState(true);
    const [error, setError] = React.useState<Error | null>(null);


    const pageTitle = `Device ${deviceId}`;

    return(
        <PageContainer
            title={pageTitle}
            breadcrumbs={[
                { title: 'Devices', path: '/devices' },
                { title: pageTitle },
            ]}
        >
            {/* <Box sx={{ display: 'flex', flex: 1, width: '100%' }}>{renderShow}</Box> */}
        </PageContainer>
    );

}
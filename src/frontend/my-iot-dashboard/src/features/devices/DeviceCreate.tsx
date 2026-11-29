import * as React from 'react';
import { useNavigate, useParams } from 'react-router';

import Box from '@mui/material/Box';

import { useDialogs } from '../../templates/dashboard/hooks/useDialogs/useDialogs';
import useNotifications from '../../templates/dashboard/hooks/useNotifications/useNotifications';
import PageContainer from '../../templates/dashboard/components/PageContainer';





/*
    Create a new device
*/
export default function DeviceCreate(){

    
    return(
        <PageContainer  title="New Device" breadcrumbs={[{ title: 'Devices', path: '/devices' }, { title: 'New' }]} >

            <Box>
                <label>New device</label>
            </Box>

            {/* <DeviceForm
                formState={formState}
                onFieldChange={handleFormFieldChange}
                onSubmit={handleFormSubmit}
                onReset={handleFormReset}
                submitButtonLabel="Create" /> */}
        </PageContainer>
    );

}
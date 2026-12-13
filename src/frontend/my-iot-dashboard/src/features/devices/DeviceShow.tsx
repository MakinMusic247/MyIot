import * as React from 'react';
import Alert from '@mui/material/Alert';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import CircularProgress from '@mui/material/CircularProgress';
import Divider from '@mui/material/Divider';
import Grid from '@mui/material/Grid';
import Paper from '@mui/material/Paper';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import EditIcon from '@mui/icons-material/Edit';
import DeleteIcon from '@mui/icons-material/Delete';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { useNavigate, useParams } from 'react-router';


import { useDialogs } from '../../templates/dashboard/hooks/useDialogs/useDialogs';
import useNotifications from '../../templates/dashboard/hooks/useNotifications/useNotifications';
import PageContainer from '../../templates/dashboard/components/PageContainer';

import {
    deleteOne as deleteDevice,
    getOne as getDevice,
} from '../../data/devices';
import type { Device } from '../../data/devices';



export default function DeviceShow() {
    const { deviceId } = useParams();
    const navigate = useNavigate();

    const dialogs = useDialogs();
    const notifications = useNotifications();

    const [device, setDevice] = React.useState<Device | null>(null);
    const [isLoading, setIsLoading] = React.useState(true);
    const [error, setError] = React.useState<Error | null>(null);

    const loadData = React.useCallback(async () => {
        setError(null);
        setIsLoading(true);

        try {
            if (!deviceId) return;
            const showData = await getDevice(deviceId?.toString());
            setDevice(showData ?? null);
        } catch (showDataError) {
            setError(showDataError as Error);
        }
        setIsLoading(false);
    }, [deviceId]);

    React.useEffect(() => {
        loadData();
    }, [loadData]);

    const handleDeviceEdit = React.useCallback(() => {
        navigate(`/devices/${deviceId}/edit`);
    }, [navigate, deviceId]);

    const handleDeviceDelete = React.useCallback(async () => {
        if (!device) {
            return;
        }

        const confirmed = await dialogs.confirm(
            `Do you wish to delete ${device.name}?`,
            {
                title: `Delete device?`,
                severity: 'error',
                okText: 'Delete',
                cancelText: 'Cancel',
            },
        );

        if (confirmed) {
            setIsLoading(true);
            try {
                if (!deviceId) return;
                await deleteDevice(deviceId);

                navigate('/devices');

                notifications.show('Device deleted successfully.', {
                    severity: 'success',
                    autoHideDuration: 3000,
                });
            } catch (deleteError) {
                notifications.show(
                    `Failed to delete device. Reason:' ${(deleteError as Error).message}`,
                    {
                        severity: 'error',
                        autoHideDuration: 3000,
                    },
                );
            }
            setIsLoading(false);
        }
    }, [device, dialogs, deviceId, navigate, notifications]);

    const handleBack = React.useCallback(() => {
        navigate('/devices');
    }, [navigate]);

    const renderShow = React.useMemo(() => {
        if (isLoading) {
            return (
                <Box
                    sx={{
                        flex: 1,
                        display: 'flex',
                        flexDirection: 'column',
                        alignItems: 'center',
                        justifyContent: 'center',
                        width: '100%',
                        m: 1,
                    }}
                >
                    <CircularProgress />
                </Box>
            );
        }
        if (error) {
            return (
                <Box sx={{ flexGrow: 1 }}>
                    <Alert severity="error">{error.message}</Alert>
                </Box>
            );
        }

        return device ? (
            <Box sx={{ flexGrow: 1, width: '100%' }}>
                <Grid container spacing={2} sx={{ width: '100%' }}>
                    <Grid size={{ xs: 12, sm: 6 }}>
                        <Paper sx={{ px: 2, py: 1 }}>
                            <Typography variant="overline">Name</Typography>
                            <Typography variant="body1" sx={{ mb: 1 }}>
                                {device.name}
                            </Typography>
                        </Paper>
                    </Grid>
                    <Grid size={{ xs: 12, sm: 6 }}>
                        <Paper sx={{ px: 2, py: 1 }}>
                            <Typography variant="overline">Inputs</Typography>
                            <Typography variant="body1" sx={{ mb: 1 }}>
                                {device.inputs?.map((i) => `${i.metric} (${i.unit})`).join(', ')}
                            </Typography>
                        </Paper>
                    </Grid>
                    <Grid size={{ xs: 12, sm: 6 }}>
                        <Paper sx={{ px: 2, py: 1 }}>
                            <Typography variant="overline">Connected Date</Typography>
                            <Typography variant="body1" sx={{ mb: 1 }}>
                                {device.created_at}
                            </Typography>
                        </Paper>
                    </Grid>
                    <Grid size={{ xs: 12, sm: 6 }}>
                        <Paper sx={{ px: 2, py: 1 }}>
                            <Typography variant="overline">Outputs</Typography>
                            <Typography variant="body1" sx={{ mb: 1 }}>
                                {/* {device.outputs?.map((o) => `${o.name} (${o.actions})`).join(', ')} */}
                                {/* {device.outputs?.map((o) => `${o.name} (${o.actions?.map((a) => a.name)})`).join(', ')} */}
                                { JSON.stringify(device.outputs) }
                            </Typography>
                        </Paper>
                    </Grid>
                    <Grid size={{ xs: 12, sm: 6 }}>
                        <Paper sx={{ px: 2, py: 1 }}>
                            <Typography variant="overline">Active?</Typography>
                            <Typography variant="body1" sx={{ mb: 1 }}>
                                {device.is_active ? 'Yes' : 'No'}
                            </Typography>
                        </Paper>
                    </Grid>
                </Grid>
                <Divider sx={{ my: 3 }} />
                <Stack direction="row" spacing={2} sx={{ justifyContent: 'space-between' }}>
                    <Button
                        variant="contained"
                        startIcon={<ArrowBackIcon />}
                        onClick={handleBack}
                    >
                        Back
                    </Button>
                    <Stack direction="row" spacing={2}>
                        <Button
                            variant="contained"
                            startIcon={<EditIcon />}
                            onClick={handleDeviceEdit}
                        >
                            Edit
                        </Button>
                        <Button
                            variant="contained"
                            color="error"
                            startIcon={<DeleteIcon />}
                            onClick={handleDeviceDelete}
                        >
                            Delete
                        </Button>
                    </Stack>
                </Stack>
            </Box>
        ) : null;
    }, [
        isLoading,
        error,
        device,
        handleBack,
        handleDeviceEdit,
        handleDeviceDelete,
    ]);

    const pageTitle = `Device ${deviceId}`;

    return (
        <PageContainer
            title={pageTitle}
            breadcrumbs={[
                { title: 'Devices', path: '/devices' },
                { title: pageTitle },
            ]}
        >
            <Box sx={{ display: 'flex', flex: 1, width: '100%' }}>{renderShow}</Box>
        </PageContainer>
    );
}



/*
    Create a new device
*/
// export default function DeviceShow(){

//     const { deviceId } = useParams(); // Get the device id from the nav params
//     const navigate = useNavigate();

//     const dialogs = useDialogs();
//     const notifications = useNotifications();

//     // Create the states
//     const [device, setDevice] = React.useState<Device | null>(null);
//     const [isLoading, setIsLoading] = React.useState(true);
//     const [error, setError] = React.useState<Error | null>(null);


//     const pageTitle = `Device ${deviceId}`;

//     return(
//         <PageContainer
//             title={pageTitle}
//             breadcrumbs={[
//                 { title: 'Devices', path: '/devices' },
//                 { title: pageTitle },
//             ]}
//         >
//             {/* <Box sx={{ display: 'flex', flex: 1, width: '100%' }}>{renderShow}</Box> */}
//         </PageContainer>
//     );

// }
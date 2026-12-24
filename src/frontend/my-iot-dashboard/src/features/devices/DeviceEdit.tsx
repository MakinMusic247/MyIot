import * as React from 'react';
import Alert from '@mui/material/Alert';
import Box from '@mui/material/Box';
import CircularProgress from '@mui/material/CircularProgress';
import { useNavigate, useParams } from 'react-router';
import useNotifications from '../../templates/dashboard/hooks/useNotifications/useNotifications';
import {
  getOne as getDevice,
  updateOne as updateDevice,
  validate as validateDevice,
} from '../../data/devices';
import type { Device } from '../../data/devices';
import DeviceForm from './DeviceForm';
import type { FormFieldValue, DeviceFormState } from './DeviceForm';
import PageContainer from '../../templates/dashboard/components/PageContainer';

function DeviceEditForm({
  initialValues,
  onSubmit,
}: {
  initialValues: Partial<DeviceFormState['values']>;
  onSubmit: (formValues: Partial<DeviceFormState['values']>) => Promise<void>;
}) {
  const { deviceId } = useParams();
  const navigate = useNavigate();

  const notifications = useNotifications();

  const [formState, setFormState] = React.useState<DeviceFormState>(() => ({
    values: initialValues,
    errors: {},
  }));
  const formValues = formState.values;
  const formErrors = formState.errors;

  const setFormValues = React.useCallback(
    (newFormValues: Partial<DeviceFormState['values']>) => {
      setFormState((previousState) => ({
        ...previousState,
        values: newFormValues,
      }));
    },
    [],
  );

  const setFormErrors = React.useCallback(
    (newFormErrors: Partial<DeviceFormState['errors']>) => {
      setFormState((previousState) => ({
        ...previousState,
        errors: newFormErrors,
      }));
    },
    [],
  );

  const handleFormFieldChange = React.useCallback(
    (name: keyof DeviceFormState['values'], value: FormFieldValue) => {
      const validateField = async (values: Partial<DeviceFormState['values']>) => {
        const { issues } = validateDevice(values);
        setFormErrors({
          ...formErrors,
          [name]: issues?.find((issue) => issue.path?.[0] === name)?.message,
        });
      };

      const newFormValues = { ...formValues, [name]: value };

      setFormValues(newFormValues);
      validateField(newFormValues);
    },
    [formValues, formErrors, setFormErrors, setFormValues],
  );

  const handleFormReset = React.useCallback(() => {
    setFormValues(initialValues);
  }, [initialValues, setFormValues]);

  const handleFormSubmit = React.useCallback(async () => {
    const { issues } = validateDevice(formValues);
    if (issues && issues.length > 0) {
      setFormErrors(
        Object.fromEntries(issues.map((issue) => [issue.path?.[0], issue.message])),
      );
      return;
    }
    setFormErrors({});

    try {
      await onSubmit(formValues);
      notifications.show('Device edited successfully.', {
        severity: 'success',
        autoHideDuration: 3000,
      });

      navigate('/devices');
    } catch (editError) {
      notifications.show(
        `Failed to edit device. Reason: ${(editError as Error).message}`,
        {
          severity: 'error',
          autoHideDuration: 3000,
        },
      );
      throw editError;
    }
  }, [formValues, navigate, notifications, onSubmit, setFormErrors]);

  return (
    <DeviceForm
      formState={formState}
      onFieldChange={handleFormFieldChange}
      onSubmit={handleFormSubmit}
      onReset={handleFormReset}
      submitButtonLabel="Save"
      backButtonPath={`/devices/${deviceId}`}
    />
  );
}

export default function DeviceEdit() {
  const { deviceId } = useParams();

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

  const handleSubmit = React.useCallback(
    async (formValues: Partial<DeviceFormState['values']>) => {
        if (!deviceId) return;
      const updatedData = await updateDevice(deviceId?.toString(), formValues);
      setDevice(updatedData ?? null);
    },
    [deviceId],
  );

  const renderEdit = React.useMemo(() => {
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
      <DeviceEditForm initialValues={device} onSubmit={handleSubmit} />
    ) : null;
  }, [isLoading, error, device, handleSubmit]);

  return (
    <PageContainer
      title={`Edit Device ${deviceId}`}
      breadcrumbs={[
        { title: 'Devices', path: '/devices' },
        { title: `Device ${deviceId}`, path: `/devices/${deviceId}` },
        { title: 'Edit' },
      ]}
    >
      <Box sx={{ display: 'flex', flex: 1 }}>{renderEdit}</Box>
    </PageContainer>
  );
}




// /*
//     edit an existing device
// */
// export default function DeviceEdit(){

//     const { deviceId } = useParams(); // Get the device id from the nav params
//     const navigate = useNavigate();

//     const dialogs = useDialogs();
//     const notifications = useNotifications();

    
//     return(
//         <PageContainer
//             title={`Edit Device ${deviceId}`}
//             breadcrumbs={[
//                 { title: 'Devices', path: '/devices' },
//                 { title: `Device ${deviceId}`, path: `/devices/${deviceId}` },
//                 { title: 'Edit' },
//             ]}
//         >
//         </PageContainer>
//     );

// }
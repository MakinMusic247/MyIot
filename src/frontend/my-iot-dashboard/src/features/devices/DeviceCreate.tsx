import * as React from 'react';
import { useNavigate } from 'react-router';
import useNotifications from '../../templates/dashboard/hooks/useNotifications/useNotifications';
import {
  createOne as createDevice,
  validate as validateDevice,
} from '../../data/devices';
import type { Device } from '../../data/devices';
import DeviceForm from './DeviceForm';
import type { FormFieldValue, DeviceFormState } from './DeviceForm';
import PageContainer from '../../templates/dashboard/components/PageContainer';

const INITIAL_FORM_VALUES: Partial<DeviceFormState['values']> = {
//   role: 'Market',
//   isFullTime: true,
};



export default function DeviceCreate() {
  const navigate = useNavigate();

  const notifications = useNotifications();

  const [formState, setFormState] = React.useState<DeviceFormState>(() => ({
    values: INITIAL_FORM_VALUES,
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
    setFormValues(INITIAL_FORM_VALUES);
  }, [setFormValues]);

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
      await createDevice(formValues as Omit<Device, 'id'>);
      notifications.show('Device created successfully.', {
        severity: 'success',
        autoHideDuration: 3000,
      });

      navigate('/devices');
    } catch (createError) {
      notifications.show(
        `Failed to create device. Reason: ${(createError as Error).message}`,
        {
          severity: 'error',
          autoHideDuration: 3000,
        },
      );
      throw createError;
    }
  }, [formValues, navigate, notifications, setFormErrors]);

  return (
    <PageContainer
      title="New Device"
      breadcrumbs={[{ title: 'Devices', path: '/devices' }, { title: 'New' }]}
    >
      <DeviceForm
        formState={formState}
        onFieldChange={handleFormFieldChange}
        onSubmit={handleFormSubmit}
        onReset={handleFormReset}
        submitButtonLabel="Create"
      />
    </PageContainer>
  );
}



// import * as React from 'react';
// import { useNavigate, useParams } from 'react-router';

// import Box from '@mui/material/Box';

// import { useDialogs } from '../../templates/dashboard/hooks/useDialogs/useDialogs';
// import useNotifications from '../../templates/dashboard/hooks/useNotifications/useNotifications';
// import PageContainer from '../../templates/dashboard/components/PageContainer';

// /*
//     Create a new device
// */
// export default function DeviceCreate(){

    
//     return(
//         <PageContainer  title="New Device" breadcrumbs={[{ title: 'Devices', path: '/devices' }, { title: 'New' }]} >

//             <Box>
//                 <label>New device</label>
//             </Box>

//             {/* <DeviceForm
//                 formState={formState}
//                 onFieldChange={handleFormFieldChange}
//                 onSubmit={handleFormSubmit}
//                 onReset={handleFormReset}
//                 submitButtonLabel="Create" /> */}
//         </PageContainer>
//     );

// }
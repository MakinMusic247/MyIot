import * as React from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Checkbox from '@mui/material/Checkbox';
import FormControl from '@mui/material/FormControl';
import FormControlLabel from '@mui/material/FormControlLabel';
import FormGroup from '@mui/material/FormGroup';
import FormHelperText from '@mui/material/FormHelperText';
import Grid from '@mui/material/Grid';
import InputLabel from '@mui/material/InputLabel';
import MenuItem from '@mui/material/MenuItem';
import type { SelectChangeEvent, SelectProps } from '@mui/material/Select';
import Select from '@mui/material/Select';
import Stack from '@mui/material/Stack';
import TextField from '@mui/material/TextField';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { useNavigate } from 'react-router';
import type { Dayjs } from 'dayjs';
// import dayjs from 'dayjs';
import type { Device } from '../../data/devices';
import { useRooms } from '../rooms/useRooms';
import { createDevice } from '../../api/device';
import { useQuery } from '@tanstack/react-query';
import { USE_MOCKS } from '../../config';
import { INITIAL_DEVICES_STORE } from '../../data/devices';


export interface DeviceFormState {
  values: Partial<Omit<Device, 'id'>>;
  errors: Partial<Record<keyof DeviceFormState['values'], string>>;
}

export type FormFieldValue = string | string[] | number | boolean | File | null;


let mockStore: Device[] = structuredClone(INITIAL_DEVICES_STORE);

export async function CreateDevice(device: Device): Promise<Device | null> {
    if(USE_MOCKS){
        const created: Device = {
        ...device,
        id: Date.now(),
        created_at: new Date().toISOString(),
        last_updated: new Date().toISOString(),
        is_active: true,
        } as Device;
        mockStore.push(created);       // so the list and show pages can find it
        return created;
    }

    const out_device = createDevice(device); // create the device on the backend
    return out_device;
}



export interface DeviceFormProps {
  formState: DeviceFormState;
  onFieldChange: (
    name: keyof DeviceFormState['values'],
    value: FormFieldValue,
  ) => void;
  onSubmit: (formValues: Partial<DeviceFormState['values']>) => Promise<void>;
  onReset?: (formValues: Partial<DeviceFormState['values']>) => void;
  submitButtonLabel: string;
  backButtonPath?: string;
}

export default function DeviceForm(props: DeviceFormProps) {
  const {
    formState,
    onFieldChange,
    onSubmit,
    onReset,
    submitButtonLabel,
    backButtonPath,
  } = props;

  const formValues = formState.values;
  const formErrors = formState.errors;

  const rooms = useRooms(); // Get rooms to populate list

  const navigate = useNavigate();

  const [isSubmitting, setIsSubmitting] = React.useState(false);

  const handleSubmit = React.useCallback(
    async (event: React.SubmitEvent<HTMLFormElement>) => {
      event.preventDefault();

      setIsSubmitting(true);
      try {
        await onSubmit(formValues);
      } finally {
        setIsSubmitting(false);
      }
    },
    [formValues, onSubmit],
  );

  const handleTextFieldChange = React.useCallback(
    (event: React.ChangeEvent<HTMLInputElement>) => {
      onFieldChange(
        event.target.name as keyof DeviceFormState['values'],
        event.target.value,
      );
    },
    [onFieldChange],
  );

  const handleNumberFieldChange = React.useCallback(
    (event: React.ChangeEvent<HTMLInputElement>) => {
      onFieldChange(
        event.target.name as keyof DeviceFormState['values'],
        Number(event.target.value),
      );
    },
    [onFieldChange],
  );

  const handleCheckboxFieldChange = React.useCallback(
    (event: React.ChangeEvent<HTMLInputElement>, checked: boolean) => {
      onFieldChange(event.target.name as keyof DeviceFormState['values'], checked);
    },
    [onFieldChange],
  );

  const handleDateFieldChange = React.useCallback(
    (fieldName: keyof DeviceFormState['values']) => (value: Dayjs | null) => {
      if (value?.isValid()) {
        onFieldChange(fieldName, value.toISOString() ?? null);
      } else if (formValues[fieldName]) {
        onFieldChange(fieldName, null);
      }
    },
    [formValues, onFieldChange],
  );

  const handleSelectFieldChange = React.useCallback(
    (event: SelectChangeEvent) => {
      onFieldChange(
        event.target.name as keyof DeviceFormState['values'],
        event.target.value,
      );
    },
    [onFieldChange],
  );

  const handleReset = React.useCallback(() => {
    if (onReset) {
      onReset(formValues);
    }
  }, [formValues, onReset]);

  const handleBack = React.useCallback(() => {
    navigate(backButtonPath ?? '/devices');
  }, [navigate, backButtonPath]);

  return (
    <Box
      component="form"
      onSubmit={handleSubmit}
      noValidate
      autoComplete="off"
      onReset={handleReset}
      sx={{ width: '100%' }}
    >
      <FormGroup>
        <Grid container spacing={2} sx={{ mb: 2, width: '100%' }}>
          <Grid size={{ xs: 12, sm: 6 }} sx={{ display: 'flex' }}>
            <TextField
              value={formValues.name ?? ''}
              onChange={handleTextFieldChange}
              name="name"
              label="Name"
              error={!!formErrors.name}
              helperText={formErrors.name ?? ' '}
              fullWidth
            />
          </Grid>
          {/* <Grid size={{ xs: 12, sm: 6 }} sx={{ display: 'flex' }}>
            <TextField
              type="number"
              value={formValues.device_id ?? ''}
              onChange={handleNumberFieldChange}
              name="device_id"
              label="Device Id"
              error={!!formErrors.device_id}
              helperText={formErrors.device_id ?? 'Unique id of the device'}
              fullWidth
            />
          </Grid> */}
          
          <Grid size={{ xs: 12, sm: 6 }} sx={{ display: 'flex' }}>
            <FormControl error={!!formErrors.room} fullWidth>
              <InputLabel id="device-role-label">Room</InputLabel>
              <Select
                value={formValues.room ?? ''}
                onChange={handleSelectFieldChange as SelectProps['onChange']}
                labelId="device-role-label"
                name="room"
                label="Room"
                defaultValue=""
                fullWidth
              >
                <MenuItem value="">Room</MenuItem>
                {rooms.map((room) => (
                    <MenuItem key={room.id} value={room.id}>{room.name}</MenuItem>
                ))}
              </Select>
              <FormHelperText>{formErrors.room ?? ' '}</FormHelperText>
            </FormControl>
          </Grid>
          
        </Grid>
      </FormGroup>
      <Stack direction="row" spacing={2} sx={{ justifyContent: 'space-between' }}>
        <Button
          variant="contained"
          startIcon={<ArrowBackIcon />}
          onClick={handleBack}
        >
          Back
        </Button>
        <Button
          type="submit"
          variant="contained"
          size="large"
          loading={isSubmitting}
        >
          {submitButtonLabel}
        </Button>
      </Stack>
    </Box>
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
// export default function DeviceForm(){

    
//     return(
//         <Box>
//             <label>Add a device</label>
//         </Box>
//     );

// }
import React from 'react';
import { useState } from 'react';
import { styled } from '@mui/material/styles';
import Box from '@mui/material/Box';
import Paper from '@mui/material/Paper';
import Grid from '@mui/material/Grid';
import Typography from '@mui/material/Typography';
import ToggleButtonGroup from '@mui/material/ToggleButtonGroup';
import ToggleButton from '@mui/material/ToggleButton';
import Button from '@mui/material/Button';
import Card from '@mui/material/Card';
import CardContent from '@mui/material/CardContent';

import PageContainer from '../templates/dashboard/components/PageContainer';
import CardView from '../components/CardView'
import useLiveTelemetry from '../features/telemetry/useLiveTelemetry';
import { useDevices } from '../features/devices/useDevices';
import { useRooms } from '../features/rooms/useRooms';
import TelemetryChart from '../features/telemetry/telemetryChart';
import type { TimeRange } from '../features/telemetry/telemetryChart';
import { useRules } from '../features/rules/useRules';


const Item = styled(Paper)(({ theme }) => ({
  backgroundColor: '#fff',
  ...theme.typography.body2,
  padding: theme.spacing(1),
  textAlign: 'center',
  color: (theme.vars ?? theme).palette.text.secondary,
  ...theme.applyStyles('dark', {
    backgroundColor: '#1A2027',
  }),
}));


// type Range = '1d' | '1w' | '1m' | '1y'; // time range filters



export default function OverviewPage() {

  const devices = useDevices(); // Get the devices
  const telemetry = useLiveTelemetry(); // Open the telemetry stream connection to the backend to receive live data from devices
  const rooms = useRooms();
  const rules = useRules();

  const [range, setRange] = useState<TimeRange>('1d'); // set date range of all charts

  return (
    <PageContainer maxWidth={false} title="" breadcrumbs={[{ title: '' }]}>
      {/* page content */}

      <Box sx={{ flexGrow: 1, width: '100%' }}>
        <Grid container spacing={4} columns={8}>

          {/* First row: overview cards */}
          <Grid size={2}>
            <CardView title='Devices' text={devices.length.toString()}></CardView>
          </Grid>
          <Grid size={2}>
            <CardView title='Sensors' text={devices.flatMap((d) => d.inputs).length.toString()}></CardView>
          </Grid>
          <Grid size={2}>
            <CardView title='Rules' text={rules.length.toString()}></CardView>
          </Grid>
          <Grid size={2}>
            <CardView title='Rooms' text={rooms.length.toString()}></CardView>
          </Grid>



          {/* <Card sx={{ width: '100%', maxWidth: 'none' }}>
            <CardContent> */}
              {devices.length > 0 && (
                <Grid size={8}>
                  <Box sx={{ display: 'flex', justifyContent: 'center' }}>
                    <ToggleButtonGroup exclusive value={range} onChange={(_, next: TimeRange | null) => next && setRange(next)}
                      size="small" aria-label="Small sizes" >
                      <ToggleButton value="1y">1Y</ToggleButton>
                      <ToggleButton value="1m">1M</ToggleButton>
                      <ToggleButton value="1w">1W</ToggleButton>
                      <ToggleButton value="1d">1D</ToggleButton>
                      <ToggleButton value="live">LIVE</ToggleButton>
                    </ToggleButtonGroup>
                  </Box>
                </Grid>
              )}

              {/* Second row: create a chart for each device */}
              {devices.map((d) => (
                <Grid key={d.device_id} size={{ xs: 8, lg: 4, md: 4 }} >
                  <TelemetryChart
                    device={d}
                    telemetry={telemetry}
                    range={range}
                  />
                </Grid>
              ))}

            {/* </CardContent>
          </Card> */}


        </Grid>
      </Box>

    </PageContainer >
  );
}

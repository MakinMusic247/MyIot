import React from 'react';
import { styled } from '@mui/material/styles';
import Box from '@mui/material/Box';
import Paper from '@mui/material/Paper';
import Grid from '@mui/material/Grid';

import PageContainer from '../templates/dashboard/components/PageContainer';
import LiveLineChart from '../features/telemetry/LiveLineChart'
import CardView from '../components/CardView'
import useLiveTelemetry from '../features/telemetry/useLiveTelemetry';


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


export default function OverviewPage() {

  useLiveTelemetry();   // Open the telemetry stream connection to the backend to receive live data from devices

  return (
    <PageContainer maxWidth={false} title="" breadcrumbs={[{ title: '' }]}>
      {/* page content */}

      <Box sx={{ flexGrow: 1, width: '100%' }}>
        <Grid container spacing={4} columns={8}>

        {/* First row: overview cards */}
        <Grid size={2}>
          <CardView title='Humidity' text='60%'></CardView>
          {/* <Item>size=8</Item> */}
        </Grid>
        <Grid size={2}>
          <CardView title='Temperature' text='26°C'></CardView>
          {/* <Item>size=8</Item> */}
        </Grid>
        <Grid size={2}>
          <CardView title='Rooms' text='0'></CardView>
          {/* <Item>size=8</Item> */}
        </Grid>
        <Grid size={2}>
          <CardView title='Devices' text='0'></CardView>
          {/* <Item>size=8</Item> */}
        </Grid>
        

        {/* Second row: charts */}
        <Grid size={4}>
          <LiveLineChart title='Humidity'></LiveLineChart>
        </Grid>
        <Grid size={2}>
          <CardView title='Devices' text='0'></CardView>
          {/* <Item>size=8</Item> */}
        </Grid>

        
      </Grid>
    </Box>

    </PageContainer>
  );
}

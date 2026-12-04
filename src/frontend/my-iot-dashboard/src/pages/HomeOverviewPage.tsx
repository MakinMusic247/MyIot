import * as React from 'react';

import Grid from '@mui/material/Grid';
import Item from '@mui/material/ListItem'
import Box from '@mui/material/Box';
import { DataGrid, GridActionsCellItem, gridClasses } from '@mui/x-data-grid';
import { lightBlue } from '@mui/material/colors';

import PageContainer from '../templates/dashboard/components/PageContainer';
import CardView from '../components/CardView'


/* Home overview page - shows floorplan of home with connected devices */
export default function HomeOverviewPage() {
    return (
    <PageContainer maxWidth="md" title="" breadcrumbs={[{ title: '' }]}>
      {/* page content */}

      <Box sx={{ flexGrow: 1, width: '100%' }}>
        <Grid container spacing={{ xs: 2, md: 2}} columns={{ xs: 4, sm: 8, md: 16}}>

        {Array.from(Array(40)).map((_, index) => (
            <Grid key={index} size={{ xs: 12, sm: 6, md: 2}}>
                <Box sx={{ aspectRatio: '1 / 1', borderColor: lightBlue[300], border: '1px solid', p: 2, borderRadius: 2, boxShadow: 2 }}></Box>
            </Grid>
        ))
        }
        
      </Grid>
    </Box>

    </PageContainer>
  );
}
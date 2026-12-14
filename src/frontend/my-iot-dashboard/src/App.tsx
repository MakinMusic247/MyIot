import { useState } from 'react'
import { createHashRouter, RouterProvider } from 'react-router';

import {
  QueryClient,
  QueryClientProvider,
  useQuery,
} from '@tanstack/react-query'
import { ReactQueryDevtools } from '@tanstack/react-query-devtools'
import { RGProvider } from '@relation-graph/react';

// Import components
import OverviewPage from './pages/OverviewPage'
import DevicesPage from './pages/DevicesPage'
import DeviceShow from './features/devices/DeviceShow';
import DeviceEdit from './features/devices/DeviceEdit';
import DeviceForm from './features/devices/DeviceForm';
import RoomsPage from './pages/RoomsPage'
import RoomShow from './features/rooms/RoomShow';
import RoomEdit from './features/rooms/RoomEdit';
import RoomForm from './features/rooms/RoomForm';
import RulesPage from './pages/RulesPage';

// import dashboard template
import CssBaseline from '@mui/material/CssBaseline';
import DashboardLayout from './templates/dashboard/components/DashboardLayout';
import AppTheme from './templates/shared-theme/AppTheme';
import { sidebarCustomizations } from './templates/dashboard/theme/customizations';
import NotificationsProvider from './templates/dashboard/hooks/useNotifications/NotificationsProvider';
import DialogsProvider from './templates/dashboard/hooks/useDialogs/DialogsProvider';
import DeviceCreate from './features/devices/DeviceCreate';
import RoomCreate from './features/rooms/RoomCreate';


// import './App.css'



const router = createHashRouter([
  {
    Component: DashboardLayout,
    children: [
      {
        path: '/overview',
        Component: OverviewPage,
      },
      {
        path: '/devices',
        Component: DevicesPage,
      },
      {
        path: '/devices/:deviceId',
        Component: DeviceShow,
      },
      {
        path: '/devices/new',
        Component: DeviceCreate,
      },
      {
        path: '/devices/:deviceId/edit',
        Component: DeviceEdit,
      },
      {
        path: '/rooms',
        Component: RoomsPage,
      },
      // {
      //   path: '/rooms/:roomId',
      //   Component: RoomsPage,
      // },
      {
        path: '/rooms/new',
        Component: RoomCreate,
      },
      {
        path: '/rooms/:roomId/edit',
        Component: RoomEdit,
      },
      {
        path: '/rules',
        Component: RulesPage,
      },
      // {
      //   path: '/rules/:ruleId',
      //   Component: RulesPage, // TODO
      // },
      // {
      //   path: '/rules/new',
      //   Component: RulesPage, // TODO
      // },
      // {
      //   path: '/rules/:ruleId/edit',
      //   Component: RulesPage, // TODO
      // },
      // Fallback route for the example routes in dashboard sidebar items
      {
        path: '*',
        Component: OverviewPage,
      },
    ],
  },
]);


const themeComponents = {
  ...sidebarCustomizations,
};


/* Use TanStack for handling API calls */
// reference: https://tanstack.com/query/latest/docs/framework/react/quick-start
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      refetchOnWindowFocus: false
    },
  },
})


export default function MyApp(props: { disableCustomTheme?: boolean }) {
  return (
    <AppTheme {...props} themeComponents={themeComponents}>
      <CssBaseline enableColorScheme />
      <QueryClientProvider client={queryClient}>
        <ReactQueryDevtools />
        <NotificationsProvider>
          <DialogsProvider>
            <RGProvider>
              <RouterProvider router={router} />
            </RGProvider>
          </DialogsProvider>
        </NotificationsProvider>
      </QueryClientProvider>
    </AppTheme>
  );
}


// export default function MyApp() {
//   return (
//     <div>
//       <h1>Welcome to my app</h1>
//       <MyButton />
//       <MyButton />
//       <MyButton />
//     </div>
//   );
// }



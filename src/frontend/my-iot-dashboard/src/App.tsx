import { useState } from 'react'
import { createHashRouter, RouterProvider } from 'react-router';

// Import assets
// import heroImg from './assets/hero.png'
// import reactLogo from './assets/react.svg'
// import viteLogo from './assets/vite.svg'

// Import components
import OverviewPage from './pages/OverviewPage'
import DevicesPage from './pages/DevicesPage'
import DeviceShow from './features/devices/DeviceShow';
import DeviceEdit from './features/devices/DeviceEdit';
import DeviceForm from './features/devices/DeviceForm';
// import { MyButton } from './components/Button'

// import dashboard template
import CssBaseline from '@mui/material/CssBaseline';
import DashboardLayout from './templates/dashboard/components/DashboardLayout';
import AppTheme from './templates/shared-theme/AppTheme';
import { sidebarCustomizations } from './templates/dashboard/theme/customizations';
import NotificationsProvider from './templates/dashboard/hooks/useNotifications/NotificationsProvider';
import DialogsProvider from './templates/dashboard/hooks/useDialogs/DialogsProvider';
import DeviceCreate from './features/devices/DeviceCreate';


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


export default function MyApp(props: { disableCustomTheme?: boolean }) {
  return (
    <AppTheme {...props} themeComponents={themeComponents}>
      <CssBaseline enableColorScheme />
      <NotificationsProvider>
        <DialogsProvider>
          <RouterProvider router={router} />
        </DialogsProvider>
      </NotificationsProvider>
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



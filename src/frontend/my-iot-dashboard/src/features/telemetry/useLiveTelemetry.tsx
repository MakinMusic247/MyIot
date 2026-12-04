/* 
    Hook for incoming telemetry arriving via Server-Sent Event (SSE) from the backend
    References:
        https://kanishk-dev.vercel.app/blog/exploring-server-sent-events/
*/


import { useEffect, useState } from "react";
import { ToastContainer, toast } from 'react-toastify';
import { API_BASE } from "../../api/config";

import useNotifications from "../../templates/dashboard/hooks/useNotifications/useNotifications";



const EVENT_SOURCE_URL = `${API_BASE}/stream`;

const SAMPLE_TELEMETRY = [
  { id: 1, data: [ {"ts": "2025-07-16T00:00:00.000Z", "metric": "Humidity", "value": "61", "unit": "%" } ] },
  { id: 2, data: [ {"ts": "2025-07-16T00:00:00.000Z", "metric": "Humidity", "value": "61", "unit": "%" } ] },
  { id: 3, data: [ {"ts": "2025-07-16T00:00:00.000Z", "metric": "Humidity", "value": "61", "unit": "%" } ] },
];

const useLiveTelemetry = () => {
  const [telemetry, setTelemetry] = useState(SAMPLE_TELEMETRY);
  const notifications = useNotifications();

  useEffect(() => {
    const eventSource = new EventSource(EVENT_SOURCE_URL);

    eventSource.onopen = () => {
      console.log("Connection to server opened.");
    };

    eventSource.onerror = () => {
      console.log("Error occurred while connecting.");
    };

    eventSource.onmessage = (event) => {
    //   toast("You have new telemetry!");

      try {
        const data = JSON.parse(event.data);
        setTelemetry((prevData) => [data, ...prevData]);
        console.log("Received data:", data);
        notifications.show(event.data, {
          severity: 'success',
          autoHideDuration: 1000,
        });
      } catch {
        console.log("Something went wrong while receiving data");
      }
    };

    return () => {
      eventSource.close();
    };
  }, []);

  return telemetry;
};

export default useLiveTelemetry;
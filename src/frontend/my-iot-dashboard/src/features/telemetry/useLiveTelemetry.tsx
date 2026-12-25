/* 
    Hook for incoming telemetry arriving via Server-Sent Event (SSE) from the backend
    References:
        https://kanishk-dev.vercel.app/blog/exploring-server-sent-events/
*/


import { useEffect, useState } from "react";
import { ToastContainer, toast } from 'react-toastify';
import { API_BASE } from "../../api/config";

import useNotifications from "../../templates/dashboard/hooks/useNotifications/useNotifications";
import { Notification } from "../../data/notification";


/* A single sample of telemetry */
export type TelemetrySample = {
  ts: string;
  metric: string;
  value: number;
  unit: string;
}

/* An incoming telemetry message from a device */
export type TelemetryMessage = {
  device_id: string;
  data: TelemetrySample[];
}

/* Telemetry row data from database - has device_id and a single sample of data */
export type TelemetryData = {
  device_id: string;
  ts: string;
  metric: string;
  value: number;
  unit: string;
}

/* Store the telemetry data for each device in a Key-Value pair of <device_id, samples> */
export type Telemetry = Record<string, TelemetrySample[]>;

const MAX_SAMPLES = 300;  // max number of samples to display on chart
const EVENT_SOURCE_URL = `${API_BASE}/stream`;
const TELEMETRY_URL = `${API_BASE}/telemetry`;

const SAMPLE_TELEMETRY_MESSAGE = [
  { device_id: "1", data: [{ "ts": "2025-07-16T00:00:00.000Z", "metric": "Humidity", "value": "61", "unit": "%" }] },
  { device_id: "2", data: [{ "ts": "2025-07-16T00:00:00.000Z", "metric": "Humidity", "value": "61", "unit": "%" }] },
  { device_id: "1", data: [{ "ts": "2025-07-17T00:00:00.000Z", "metric": "Humidity", "value": "67", "unit": "%" }] },
];

const SAMPLE_TELEMETRY: Record<string, TelemetrySample[]> = {
  "1": [
    { ts: "2025-07-16T00:00:00.000Z", "metric": "Humidity", "value": 61, "unit": "%" },
    { ts: "2025-07-17T00:00:00.000Z", "metric": "Temperature", "value": 25, "unit": "°C" }
  ],
  "2": [
    { ts: "2025-07-16T00:00:00.000Z", "metric": "Humidity", "value": 55, "unit": "%" },
    { ts: "2025-07-18T00:00:00.000Z", "metric": "Temperature", "value": 26, "unit": "°C" }
  ],
}


/* Hook to receive live telemetry from Server-Side Events and package data for rendering on chart */
export default function useLiveTelemetry(): Telemetry {

  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);
  const [telemetry, setTelemetry] = useState<Telemetry>({}); // state triggered by new incoming telemetry
  const notifications = useNotifications();

  /* Get historical data using /telemetry API */
  useEffect(() => {
    const fetchTodos = async () => {
      try {
        setIsLoading(true);
        setError(null); // Clear previous errors

        const response = await fetch(TELEMETRY_URL);

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data: TelemetryData[] = await response.json();
        setTelemetry(telemetryDataToTelemetry(data));

      } catch (err) {
        // Type guard to ensure we have an Error object
        if (err instanceof Error) {
          setError(err);
        } else {
          setError(new Error('An unknown error occurred'));
        }
      } finally {
        setIsLoading(false);
      }
    };

    fetchTodos();
  }, []);


  /* Get live data using SSE stream API */
  useEffect(() => {
    const eventSource = new EventSource(EVENT_SOURCE_URL);

    eventSource.onopen = () => {
      console.log("Connection to server opened.");
    };

    eventSource.onerror = () => {
      console.log("Error occurred while connecting.");
    };

    // Telemetry event listener
    eventSource.addEventListener('telemetry', (e) => {
      // const incoming = JSON.parse((e as MessageEvent).data) as TelemetryMessage;
      try {
        const incoming: TelemetryMessage = JSON.parse((e as MessageEvent).data) as TelemetryMessage;
        console.log("Received incoming message:", incoming);

        // package data in record
        setTelemetry((prevData) => ({
          ...prevData,
          [incoming.device_id]: [...(prevData[incoming.device_id] ?? []), ...incoming.data].slice(-MAX_SAMPLES), // append to exist device_id or add new. Ensure samples < MAX_SAMPLES
        }));


      } catch {
        console.log("Something went wrong while receiving data");
      }

    });


    // Notifications event listener
    eventSource.addEventListener('notification', (e) => {
      try {
        const notification = JSON.parse((e as MessageEvent).data) as Notification;
        console.log(notification)
        notifications.show(notification.message, {
          severity: 'success',
          autoHideDuration: 1000,
        });
      } catch (error) {
        console.log("Something went wrong while receiving data");
      }
    });

    // eventSource.onmessage = (event) => {
    //   try {
    //     const incoming: TelemetryMessage = JSON.parse(event.data);
    //     console.log("Received incoming message:", incoming);

    //     // package data in record
    //     setTelemetry((prevData) => ({
    //       ...prevData,
    //       [incoming.device_id]: [...(prevData[incoming.device_id] ?? []), ...incoming.data].slice(-MAX_SAMPLES), // append to exist device_id or add new. Ensure samples < MAX_SAMPLES
    //     }));

    //     // notifications.show("new data", {
    //     //   severity: 'success',
    //     //   autoHideDuration: 1000,
    //     // });
    //   } catch {
    //     console.log("Something went wrong while receiving data");
    //   }
    // };

    return () => {
      eventSource.close();
    };
  }, []);


  return telemetry;

}


function telemetryDataToTelemetry(data: TelemetryData[]): Telemetry {
  const telemetry: Telemetry = {}

  for (const { device_id, ...sample } of data) {
    (telemetry[device_id] ??= []).push(sample);
  }

  return telemetry;
}

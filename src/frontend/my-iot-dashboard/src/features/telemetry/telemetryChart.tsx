/* 
    Live telemetry chart for an IoT device
    References:
        https://next.mui.com/x/react-charts/lines/
        https://next.mui.com/x/react-data-grid/demos/real-time-data/
*/

import * as React from 'react';
import { useMemo } from 'react';
import Box from '@mui/material/Box';
import Card from '@mui/material/Card';
import CardContent from '@mui/material/CardContent';
import Button from '@mui/material/Button';
import { LineChart } from '@mui/x-charts/LineChart';

import type { Telemetry } from './useLiveTelemetry';
import Typography from '@mui/material/Typography';
import type { Device, DeviceInput, DeviceOutput } from '../../data/devices';


// interface TelemetryChartProps {
//     device_id: string;
//     title: string;
//     metrics: string[];
//     units: string[];
//     telemetry: Telemetry;
// }

interface TelemetryChartProps {
    device: Device;
    telemetry: Telemetry;
}


/* Live Telemetry chart for IoT sensors */
// TODO: add zoom in/out - use material UI <LineChartPro> type which handles sampling large datasets
export default function TelemetryChart( { device, telemetry }: TelemetryChartProps) { // device_id, title, metrics, units, telemetry

    const device_id = device.device_id;
    const title = device.name;
    const metrics = device.inputs?.map((d) => d.metric) ?? [];
    const units = device.inputs?.map((d) => d.unit) ?? [];

    /* useMemo caches the result of a calculation between re-renders - only recomputes when a dependency changes */
    const {xAxis, lines, yAxis} = useMemo(() => {

        const samples = telemetry[device_id] ?? []; // get the telemetry from the relevant device only

        /* Get the time axis - a sorted shared timeline from this device's telemetry timestamps */
        const timestamps = [...new Set(samples.map((s) => s.ts))].sort((a, b) => Date.parse(a) - Date.parse(b));
        

        /* Get the y axis lines */
        
        const chartData = metrics?.map((metric, i) => { // split the data by metric (e.g. temperature, humidity)

            const byTime = new Map(
                samples.filter((s) => s.metric === metric).map((s) => [s.ts, s.value] as const) // filter to ensure the correct metric
            );

            return {
                id: metric,
                label: `${metric} (${units[i]})`,
                data: timestamps.map((t) => byTime.get(t) ?? null),
                yAxisId: `axis-${units[i]}`,
                showMark: false,
                connectNulls: true, // handle missing values
            }

        });

        // Create the axes - 1 per metric
        const axes = [...new Set(units)].map((u, i) => ({
            id: `axis-${u}`,
            label: u,
            position: i === 0 ? ('left' as const) : ('right' as const),
            labelStyle: { transform: 'rotate(0deg)' },
            width: 35,
        }));

        return { xAxis: timestamps.map((t) => new Date(t)), lines: chartData, yAxis: axes }


    }, [device, telemetry]);





    return (
        <Box sx={{ width: '100%' }}>
            <Card>
                <CardContent>

                    <Typography variant='subtitle1'>{title}</Typography>
                    <LineChart  height={300} 
                                xAxis={[{ data: xAxis, scaleType: 'time' }]} 
                                yAxis={yAxis}
                                series={lines}
                                grid={{ vertical: true, horizontal: true }}>
                    </LineChart>

                </CardContent>
            </Card>
        </Box>
    );
}


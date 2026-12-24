/* 
    Live telemetry chart for an IoT device
    References:
        https://next.mui.com/x/react-charts/lines/
        https://next.mui.com/x/react-data-grid/demos/real-time-data/
*/

import * as React from 'react';
import { useMemo, useState } from 'react';
import Box from '@mui/material/Box';
import Card from '@mui/material/Card';
import CardContent from '@mui/material/CardContent';
import Button from '@mui/material/Button';
import ToggleButtonGroup from '@mui/material/ToggleButtonGroup';
import Stack from '@mui/material/Stack';
import Grid from '@mui/material/Grid';
import { LineChart } from '@mui/x-charts/LineChart';
import { useQuery, keepPreviousData } from '@tanstack/react-query';
import { subHours, subDays, subWeeks, subMonths, format } from 'date-fns';
import { tz } from "@date-fns/tz";

import type { Telemetry, TelemetrySample } from './useLiveTelemetry';
import Typography from '@mui/material/Typography';
import type { Device, DeviceInput, DeviceOutput } from '../../data/devices';
import { fetchTelemetry } from '../../api/telemetry';


export type TimeRange = '1d' | '1w' | '1m' | '1y' | 'live'; // time range filters


interface TelemetryChartProps {
    device: Device;
    telemetry: Telemetry;
    range: TimeRange
}


const timeZone = 'Australia/Sydney';

const RANGE_MS: Record<TimeRange, number> = {
    '1d': 86_400_000, '1w': 7 * 86_400_000, '1m': 30 * 86_400_000, '1y': 365 * 86_400_000, 'live': 60_000,
};


/* Live Telemetry chart for IoT sensors */
export default function TelemetryChart({ device, telemetry, range }: TelemetryChartProps) { // device_id, title, metrics, units, telemetry

    const device_id = device.device_id;
    const title = device.name;
    const metrics = device.inputs?.map((d) => d.metric) ?? [];
    const units = device.inputs?.map((d) => d.unit) ?? [];

    /* Fetch telemetry data from backend */
    const { data: history = [], isLoading, error } = useQuery({
        queryKey: ['telemetry', device.device_id, range],
        queryFn: () => fetchTelemetry(device.device_id, range),
        placeholderData: keepPreviousData,
        enabled: range !== 'live',
    });


    /* useMemo caches the result of a calculation between re-renders - only recomputes when a dependency changes */
    const { xAxis, lines, yAxis, xMin, xMax } = useMemo(() => {

        const live_samples = telemetry[device_id] ?? []; // get the telemetry from the relevant device only

        const live_cutoff = Date.now() - RANGE_MS[range]; // time to cutoff the live chart

        /* check the selected time range and select historical or live data */
        let samples: TelemetrySample[] = []
        if(range == 'live') samples = mergeSamples([], live_samples).filter((s) => Date.parse(s.ts) >= live_cutoff); // take all
        else if(range === '1d') samples = mergeSamples(history, live_samples); // if 1d time range - combine last 24 hours + live telemetry
        else samples = mergeSamples(history, []); // else just take history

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
                connectNulls: false, // handle missing values
            }

        });

        // Create the axes - 1 per metric
        const axes = [...new Set(units)].map((u, i) => ({
            id: `axis-${u}`,
            label: u,
            position: i === 0 ? ('left' as const) : ('right' as const),
            labelStyle: { transform: 'rotate(0deg)' },
            width: 35,
            min: Math.min(...samples.map((s) => s.value)) - 5, 
            max: Math.max(...samples.map((s) => s.value)) + 5,
        }));


        const now = Date.now();
        return {
            xAxis: timestamps.map((t) => new Date(t)),
            lines: chartData,
            yAxis: axes,
            xMin: new Date(now - RANGE_MS[range]),
            xMax: new Date(now),
        };

        // return { xAxis: timestamps.map((t) => new Date(t)), lines: chartData, yAxis: axes }


    }, [device, telemetry, history, range]);



    return (
        <Box sx={{ width: '100%' }}>
            <Card>
                <CardContent>

                    <Typography variant='h3' align="center">{title}</Typography>

                    <LineChart height={300}
                        xAxis={[{
                            data: xAxis,
                            scaleType: 'time',
                            min: xMin,
                            max: xMax,
                            valueFormatter: (d: Date) =>
                                range === '1d' || range === 'live'
                                    ? d.toLocaleTimeString()
                                    : d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' }),
                        }]}
                        yAxis={yAxis}
                        series={lines}
                        grid={{ vertical: true, horizontal: true }}>
                    </LineChart>

                </CardContent>
            </Card>
        </Box>
    );
}



function mergeSamples(a: TelemetrySample[], b: TelemetrySample[]): TelemetrySample[] {

    const byKey = new Map<string, TelemetrySample>();
    for(const s of [...a, ...b]) {
        const ts = new Date(s.ts).toISOString();
        byKey.set(`${s.metric}|${ts}`, { ...s, ts });
    }

    return [...byKey.values()]

}



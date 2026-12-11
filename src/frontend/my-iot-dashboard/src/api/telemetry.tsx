/* Helper function to fetch telemetry data */

import type { TelemetryData } from "../features/telemetry/useLiveTelemetry";
import type { TimeRange } from "../features/telemetry/telemetryChart";


/* fetch telemetry from backend */
export async function fetchTelemetry(deviceId: string, range: TimeRange): Promise<TelemetryData[]> {
    const start = rangeToDatetime(range);
    const res = await fetch(`/api/telemetry?device_id=${encodeURIComponent(deviceId)}&start=${encodeURIComponent(start)}`);
    if (!res.ok) throw new Error(`Telemetry request failed: ${res.status}`);
    return res.json();
}



/* Convert time filter '1d' | '1w' | '1m' | '1y' to datetime */
function rangeToDatetime(range: TimeRange): string {

    if(range === '1d')
        return new Date(Date.now() - 24 * 3_600_000).toISOString();        
        // return format(subDays(now, 1), 'yyyy-MM-dd HH:mm:ss zzz', { in: tz(timeZone) });
    else if(range === '1w')
        return new Date(Date.now() - 24 * 7 * 3_600_000).toISOString();  
    else if(range === '1m')
        return new Date(Date.now() - 24 * 30 * 3_600_000).toISOString();  
    else if(range === '1y')
        return new Date(Date.now() - 24 * 365 * 3_600_000).toISOString();  
    else
        return new Date(Date.now() - 24 * 3_600_000).toISOString(); 
}
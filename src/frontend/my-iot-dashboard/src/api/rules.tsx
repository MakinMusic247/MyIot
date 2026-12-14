/* Helper function to fetch Rules data */

import type { Rule } from "../data/rules";


/* fetch Rules from backend */
export async function fetchRules(): Promise<Rule[]> {
    const res = await fetch(`/api/rules`);
    if (!res.ok) throw new Error(`Rule request failed: ${res.status}`);
    return res.json();
}


export async function fetchRule(roomId: number): Promise<Rule> {
    const res = await fetch(`/api/Rules?id=${encodeURIComponent(roomId)}`);
    if (!res.ok) throw new Error(`Rule request failed: ${res.status}`);
    return res.json();
}


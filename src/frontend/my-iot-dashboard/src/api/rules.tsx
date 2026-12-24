/* Helper function to fetch Rules data */

import type { Rule } from "../data/rules";


/* fetch Rules from backend */
export async function fetchRules(): Promise<Rule[]> {
    const res = await fetch(`/api/rules`);
    if (!res.ok) throw new Error(`Rule request failed: ${res.status}`);
    return res.json();
}


export async function fetchRule(ruleId: number): Promise<Rule> {
    const res = await fetch(`/api/rules/${encodeURIComponent(ruleId)}`);
    if (!res.ok) throw new Error(`Rule request failed: ${res.status}`);
    return res.json();
}


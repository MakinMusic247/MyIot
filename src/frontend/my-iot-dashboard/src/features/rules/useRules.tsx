import type { Rule } from "../../data/rules";
import { INITIAL_RULES_STORE } from "../../data/rules";

export function useRules(): Rule[] {
    return INITIAL_RULES_STORE; // TODO: hardcoded - replace with API call
}
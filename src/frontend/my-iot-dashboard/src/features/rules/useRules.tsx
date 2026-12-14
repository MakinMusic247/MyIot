import { useQuery, keepPreviousData } from '@tanstack/react-query';
import { data } from "react-router";

import type { Rule } from "../../data/rules";
import { INITIAL_RULES_STORE } from "../../data/rules";
import { USE_MOCKS } from "../../config";
import { fetchRules } from "../../api/rules";

export function useRules(): Rule[] {
    if(USE_MOCKS) return INITIAL_RULES_STORE; // local dev mock data 
    
        /* query the backend to fetch all Rules */
        const { data: rules = [], isLoading, error } = useQuery({
            queryKey: ['rules'],
            queryFn: () => fetchRules(),
            placeholderData: keepPreviousData,
        });
    
        return rules;
}
/**
 * React Query hooks for API calls
 */

import { useMutation, useQuery } from '@tanstack/react-query';
import { apiClient, QueryRequest, SearchRequest } from './api';

export function useQuery_API(request: QueryRequest, enabled: boolean = false) {
  return useMutation({
    mutationFn: () => apiClient.query(request),
  });
}

export function useSearch(request: SearchRequest, enabled: boolean = false) {
  return useMutation({
    mutationFn: () => apiClient.search(request),
  });
}

export function useHealth() {
  return useQuery({
    queryKey: ['health'],
    queryFn: () => apiClient.health(),
    refetchInterval: 30000, // Check every 30s
  });
}
/**
 * Utility functions
 */

import { type ClassValue, clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatTime(ms: number): string {
  if (ms < 1000) {
    return `${Math.round(ms)}ms`;
  }
  return `${(ms / 1000).toFixed(1)}s`;
}

export function formatScore(score: number): string {
  return `${(score * 100).toFixed(1)}%`;
}

export function truncateText(text: string, maxLength: number = 200): string {
  if (text.length <= maxLength) return text;
  return text.slice(0, maxLength) + '...';
}

export function highlightCitations(text: string): string {
  // Replace [TICKER YEAR] with highlighted version
  return text.replace(/\[([A-Z]+)\s+(\d{4})\]/g, '<mark class="bg-blue-100 text-blue-800 px-1 rounded">[$1 $2]</mark>');
}
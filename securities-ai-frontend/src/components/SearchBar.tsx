/**
 * Main Search Bar Component
 */

'use client';

import { useState } from 'react';
import { Search, Sparkles } from 'lucide-react';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { SAMPLE_QUERIES } from '@/lib/api';

interface SearchBarProps {
  onSearch: (query: string) => void;
  isLoading?: boolean;
}

export function SearchBar({ onSearch, isLoading = false }: SearchBarProps) {
  const [query, setQuery] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim().length >= 3) {
      onSearch(query.trim());
    }
  };

  const handleSampleQuery = (sampleQuery: string) => {
    setQuery(sampleQuery);
    onSearch(sampleQuery);
  };

  return (
    <div className="w-full max-w-4xl mx-auto space-y-6">
      {/* Main Search Form */}
      <form onSubmit={handleSubmit} className="relative">
        <div className="relative">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
          <Input
            type="text"
            placeholder="Ask anything about SEC 10-K filings..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            disabled={isLoading}
            className="pl-12 pr-24 h-14 text-lg rounded-xl border-2 focus:border-primary transition-all"
          />
          <Button
            type="submit"
            disabled={isLoading || query.trim().length < 3}
            className="absolute right-2 top-1/2 -translate-y-1/2 rounded-lg"
            size="lg"
          >
            {isLoading ? (
              <>
                <Sparkles className="mr-2 h-4 w-4 animate-spin" />
                Searching...
              </>
            ) : (
              <>
                <Search className="mr-2 h-4 w-4" />
                Search
              </>
            )}
          </Button>
        </div>
        
        {/* Character count */}
        {query.length > 0 && (
          <div className="absolute -bottom-6 left-0 text-sm text-muted-foreground">
            {query.length < 3 ? (
              <span className="text-amber-600">At least 3 characters required</span>
            ) : (
              <span className="text-green-600">✓ Ready to search</span>
            )}
          </div>
        )}
      </form>

      {/* Sample Queries */}
      <div className="space-y-3">
        <p className="text-sm text-muted-foreground flex items-center gap-2">
          <Sparkles className="h-4 w-4" />
          Try these examples:
        </p>
        <div className="flex flex-wrap gap-2">
          {SAMPLE_QUERIES.map((sampleQuery, index) => (
            <Button
              key={index}
              variant="outline"
              size="sm"
              onClick={() => handleSampleQuery(sampleQuery)}
              disabled={isLoading}
              className="text-sm hover:bg-primary hover:text-primary-foreground transition-colors"
            >
              {sampleQuery}
            </Button>
          ))}
        </div>
      </div>
    </div>
  );
}
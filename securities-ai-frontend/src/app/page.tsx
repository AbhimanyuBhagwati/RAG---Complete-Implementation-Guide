/**
 * FilingNectar - Main Page (Simplified Version)
 */

'use client';

import { useState } from 'react';
import { Search, FileText, TrendingUp, AlertCircle, Building2, Calendar, X, Sparkles, Loader2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Separator } from '@/components/ui/separator';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { apiClient, QueryResponse, COMPANIES, YEARS, SAMPLE_QUERIES } from '@/lib/api';
import ReactMarkdown from 'react-markdown';

export default function Home() {
  const [query, setQuery] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<QueryResponse | null>(null);
  const [currentQuestion, setCurrentQuestion] = useState<string>('');
  const [selectedTicker, setSelectedTicker] = useState<string | undefined>();
  const [selectedYear, setSelectedYear] = useState<string | undefined>();

  const handleSearch = async (searchQuery: string) => {
    setIsLoading(true);
    setError(null);
    setResult(null);
    setCurrentQuestion(searchQuery);

    try {
      const response = await apiClient.query({
        question: searchQuery,
        filter_ticker: selectedTicker,
        filter_year: selectedYear,
        top_k: 5,
      });

      setResult(response);
    } catch (err) {
      setError(
        err instanceof Error 
          ? err.message 
          : 'Failed to process query. Please make sure the backend is running at http://localhost:8000'
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim().length >= 3) {
      handleSearch(query.trim());
    }
  };

  const handleNewQuery = () => {
    setResult(null);
    setError(null);
    setCurrentQuestion('');
    setQuery('');
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-background to-muted/20">
      {/* Header */}
      <header className="border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60 sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between flex-wrap gap-4">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary text-primary-foreground">
                <FileText className="h-6 w-6" />
              </div>
              <div>
                <h1 className="text-2xl font-bold">FilingNectar</h1>
                <p className="text-sm text-muted-foreground">
                  AI-Powered SEC Filing Analysis
                </p>
              </div>
            </div>
            <div className="flex items-center gap-4 text-sm text-muted-foreground">
              <div className="flex items-center gap-2">
                <TrendingUp className="h-4 w-4" />
                <span>9,334 docs</span>
              </div>
              <span className="hidden sm:inline">•</span>
              <span className="hidden sm:inline">18 companies</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-12">
        {!result && !isLoading && (
          <div className="space-y-8">
            {/* Hero Section */}
            <div className="text-center space-y-4 py-8">
              <h2 className="text-3xl sm:text-4xl font-bold tracking-tight">
                Ask anything about SEC 10-K filings
              </h2>
              <p className="text-lg sm:text-xl text-muted-foreground max-w-2xl mx-auto">
                Get instant AI-powered answers with citations from 74 SEC filings
              </p>
            </div>

            {/* Search Section */}
            <div className="w-full max-w-4xl mx-auto space-y-6">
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
                      onClick={() => {
                        setQuery(sampleQuery);
                        handleSearch(sampleQuery);
                      }}
                      disabled={isLoading}
                      className="text-sm"
                    >
                      {sampleQuery}
                    </Button>
                  ))}
                </div>
              </div>

              {/* Filters */}
              <div className="flex justify-center">
                <div className="flex flex-wrap items-center gap-3">
                  <div className="flex items-center gap-2">
                    <Building2 className="h-4 w-4 text-muted-foreground" />
                    <Select value={selectedTicker || 'all'} onValueChange={(value) => setSelectedTicker(value === 'all' ? undefined : value)}>
                      <SelectTrigger className="w-[200px]">
                        <SelectValue placeholder="All Companies" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="all">All Companies</SelectItem>
                        {COMPANIES.map((company) => (
                          <SelectItem key={company.ticker} value={company.ticker}>
                            {company.ticker}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="flex items-center gap-2">
                    <Calendar className="h-4 w-4 text-muted-foreground" />
                    <Select value={selectedYear || 'all'} onValueChange={(value) => setSelectedYear(value === 'all' ? undefined : value)}>
                      <SelectTrigger className="w-[140px]">
                        <SelectValue placeholder="All Years" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="all">All Years</SelectItem>
                        {YEARS.map((year) => (
                          <SelectItem key={year} value={year}>
                            {year}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  {(selectedTicker || selectedYear) && (
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => {
                        setSelectedTicker(undefined);
                        setSelectedYear(undefined);
                      }}
                    >
                      Clear
                    </Button>
                  )}
                </div>
              </div>
            </div>

            {/* Features */}
            <div className="pt-12">
              <Separator className="mb-8" />
              <div className="grid sm:grid-cols-2 md:grid-cols-3 gap-6 max-w-4xl mx-auto">
                <div className="text-center space-y-2">
                  <div className="flex h-12 w-12 items-center justify-center rounded-full bg-blue-100 text-blue-600 mx-auto">
                    <FileText className="h-6 w-6" />
                  </div>
                  <h3 className="font-semibold">Comprehensive Coverage</h3>
                  <p className="text-sm text-muted-foreground">
                    74 SEC 10-K filings from major companies
                  </p>
                </div>
                <div className="text-center space-y-2">
                  <div className="flex h-12 w-12 items-center justify-center rounded-full bg-green-100 text-green-600 mx-auto">
                    <TrendingUp className="h-6 w-6" />
                  </div>
                  <h3 className="font-semibold">Smart Analysis</h3>
                  <p className="text-sm text-muted-foreground">
                    AI-powered insights with citations
                  </p>
                </div>
                <div className="text-center space-y-2 sm:col-span-2 md:col-span-1">
                  <div className="flex h-12 w-12 items-center justify-center rounded-full bg-purple-100 text-purple-600 mx-auto">
                    <AlertCircle className="h-6 w-6" />
                  </div>
                  <h3 className="font-semibold">100% Local</h3>
                  <p className="text-sm text-muted-foreground">
                    No external API costs
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Loading State */}
        {isLoading && (
          <Card className="border-2 border-primary/20 max-w-2xl mx-auto">
            <CardContent className="py-12">
              <div className="flex flex-col items-center justify-center space-y-6">
                <Loader2 className="h-16 w-16 animate-spin text-primary" />
                <div className="text-center space-y-2">
                  <p className="text-lg font-medium">Analyzing SEC filings...</p>
                  <p className="text-sm text-muted-foreground">
                    This usually takes 10-15 seconds
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Error State */}
        {error && (
          <Alert variant="destructive" className="max-w-2xl mx-auto">
            <AlertCircle className="h-4 w-4" />
            <AlertDescription className="ml-2">
              {error}
            </AlertDescription>
          </Alert>
        )}

        {/* Results */}
        {result && !isLoading && (
          <div className="w-full max-w-5xl mx-auto space-y-6">
            <Card className="border-l-4 border-l-primary">
              <CardHeader className="pb-3">
                <CardTitle className="text-lg font-medium text-muted-foreground">
                  Question
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-xl font-semibold">{currentQuestion}</p>
              </CardContent>
            </Card>

            <Card className="border-2 border-primary/20">
              <CardHeader>
                <CardTitle className="text-xl">💬 Answer</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="prose prose-sm max-w-none">
                  <ReactMarkdown
                    components={{
                      h1: ({node, ...props}) => <h1 className="text-2xl font-bold mb-4 mt-6" {...props} />,
                      h2: ({node, ...props}) => <h2 className="text-xl font-bold mb-3 mt-5" {...props} />,
                      h3: ({node, ...props}) => <h3 className="text-lg font-semibold mb-2 mt-4" {...props} />,
                      h4: ({node, ...props}) => <h4 className="text-base font-semibold mb-2 mt-3" {...props} />,
                      p: ({node, ...props}) => <p className="mb-3 leading-relaxed text-foreground" {...props} />,
                      ul: ({node, ...props}) => <ul className="mb-4 ml-6 list-disc space-y-1" {...props} />,
                      ol: ({node, ...props}) => <ol className="mb-4 ml-6 list-decimal space-y-1" {...props} />,
                      li: ({node, ...props}) => <li className="mb-1 text-foreground" {...props} />,
                      strong: ({node, ...props}) => <strong className="font-semibold text-foreground" {...props} />,
                      code: ({node, ...props}) => <code className="bg-muted px-1 py-0.5 rounded text-sm" {...props} />,
                      blockquote: ({node, ...props}) => <blockquote className="border-l-4 border-primary pl-4 italic my-4" {...props} />,
                    }}
                  >
                    {result.answer}
                  </ReactMarkdown>
                </div>
                <Separator />
                <div className="flex flex-wrap items-center gap-4 text-sm text-muted-foreground">
                  <span>⚡ {(result.total_time_ms / 1000).toFixed(1)}s</span>
                  <span>•</span>
                  <span>{result.sources.length} sources</span>
                  <span>•</span>
                  <span>{result.model}</span>
                </div>
              </CardContent>
            </Card>

            <div className="space-y-4">
              <h3 className="text-xl font-semibold">📚 Sources ({result.sources.length})</h3>
              <div className="grid gap-4">
                {result.sources.map((source, index) => (
                  <Card key={source.id}>
                    <CardHeader className="pb-3">
                      <div className="flex items-start gap-3">
                        <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10 text-primary font-semibold text-sm">
                          {index + 1}
                        </div>
                        <div className="flex-1">
                          <CardTitle className="text-base font-semibold">
                            {source.ticker} {source.year} 10-K
                          </CardTitle>
                          <div className="flex gap-2 mt-2">
                            <Badge variant="outline">{source.section}</Badge>
                            <Badge variant="secondary">{(source.score * 100).toFixed(1)}%</Badge>
                          </div>
                        </div>
                      </div>
                    </CardHeader>
                    <CardContent>
                      <p className="text-sm text-muted-foreground">{source.text.slice(0, 300)}...</p>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>

            <div className="flex justify-center pt-4">
              <Button onClick={handleNewQuery} size="lg">
                Ask Another Question
              </Button>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t py-8 mt-12">
        <div className="container mx-auto px-4 text-center text-sm text-muted-foreground">
          <p>Built with Next.js, Qwen 2.5, EmbeddingGemma, and ChromaDB • 100% Local</p>
        </div>
      </footer>
    </div>
  );
}
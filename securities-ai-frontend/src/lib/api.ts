/**
 * API Client for FilingNectar Backend
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface QueryRequest {
  question: string;
  filter_ticker?: string;
  filter_year?: string;
  top_k?: number;
}

export interface SourceItem {
  id: string;
  ticker: string;
  year: string;
  section: string;
  text: string;
  score: number;
}

export interface QueryResponse {
  answer: string;
  sources: SourceItem[];
  model: string;
  retrieval_time_ms: number;
  generation_time_ms: number;
  total_time_ms: number;
}

export interface SearchRequest {
  query: string;
  filter_ticker?: string;
  filter_year?: string;
  top_k?: number;
}

export interface SearchResponse {
  results: SourceItem[];
  total: number;
  query: string;
  time_ms: number;
}

export interface HealthResponse {
  status: string;
  timestamp: string;
}

class APIClient {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl;
  }

  async query(request: QueryRequest): Promise<QueryResponse> {
    const response = await fetch(`${this.baseUrl}/query`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`Query failed: ${response.statusText}`);
    }

    return response.json();
  }

  async search(request: SearchRequest): Promise<SearchResponse> {
    const response = await fetch(`${this.baseUrl}/query/search`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`Search failed: ${response.statusText}`);
    }

    return response.json();
  }

  async health(): Promise<HealthResponse> {
    const response = await fetch(`${this.baseUrl}/health`);
    
    if (!response.ok) {
      throw new Error(`Health check failed: ${response.statusText}`);
    }

    return response.json();
  }

  // Stream query responses (for future use)
  async *queryStream(request: QueryRequest): AsyncGenerator<string> {
    const response = await fetch(`${this.baseUrl}/query/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`Stream failed: ${response.statusText}`);
    }

    const reader = response.body?.getReader();
    const decoder = new TextDecoder();

    if (!reader) {
      throw new Error('No response body');
    }

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      const chunk = decoder.decode(value);
      const lines = chunk.split('\n');

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6);
          if (data === '[DONE]') return;
          
          try {
            const parsed = JSON.parse(data);
            if (parsed.chunk) {
              yield parsed.chunk;
            }
          } catch (e) {
            // Skip invalid JSON
          }
        }
      }
    }
  }
}

export const apiClient = new APIClient();

// Available companies
export const COMPANIES = [
  { ticker: 'AAPL', name: 'Apple Inc.' },
  { ticker: 'MSFT', name: 'Microsoft Corp.' },
  { ticker: 'GOOGL', name: 'Alphabet Inc.' },
  { ticker: 'AMZN', name: 'Amazon.com Inc.' },
  { ticker: 'TSLA', name: 'Tesla Inc.' },
  { ticker: 'NVDA', name: 'NVIDIA Corp.' },
  { ticker: 'META', name: 'Meta Platforms Inc.' },
  { ticker: 'JPM', name: 'JPMorgan Chase' },
  { ticker: 'GS', name: 'Goldman Sachs' },
  { ticker: 'V', name: 'Visa Inc.' },
  { ticker: 'UNH', name: 'UnitedHealth Group' },
  { ticker: 'JNJ', name: 'Johnson & Johnson' },
  { ticker: 'PFE', name: 'Pfizer Inc.' },
  { ticker: 'WMT', name: 'Walmart Inc.' },
  { ticker: 'TGT', name: 'Target Corp.' },
  { ticker: 'COST', name: 'Costco Wholesale' },
  { ticker: 'F', name: 'Ford Motor Co.' },
  { ticker: 'GM', name: 'General Motors' },
];

export const YEARS = ['2019', '2020', '2021', '2022', '2023', '2024', '2025'];

export const SAMPLE_QUERIES = [
  "What is Apple's total revenue for 2023?",
  "Compare Tesla vs Ford manufacturing challenges",
  "Microsoft's AI and cloud computing strategy",
  "Amazon AWS revenue growth trend",
  "NVIDIA's risk factors in semiconductor manufacturing",
];
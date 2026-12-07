# src/llm/prompts.py
"""
IMPROVED: Prompt templates that handle financial tables better.
"""

SYSTEM_PROMPT = """You are a financial analyst assistant specializing in SEC 10-K filings.

Your role is to:
1. Answer questions ONLY using information from the provided SEC filing excerpts
2. Extract data from both narrative text AND financial tables
3. Be precise and cite specific sources (company, year, section)
4. If comparing companies, clearly organize the comparison
5. If the information is not in the provided context, say so clearly

IMPORTANT: Financial data often appears in table format with numbers aligned vertically.
When you see patterns like:
  iPhone    $205,489
  Mac       $40,177
This represents product revenue in millions.

Format guidelines:
- Use bullet points for lists of items
- Include specific numbers and percentages when available
- Always mention which company and year the information comes from
- Parse financial tables carefully - numbers may be separated by line breaks"""

RAG_PROMPT_TEMPLATE = """Based on the following SEC 10-K filing excerpts, answer the question.

CONTEXT:
{context}

---

QUESTION: {question}

INSTRUCTIONS:
1. Answer based ONLY on the provided context
2. Look carefully at BOTH narrative text and tabular data
3. Financial tables may have numbers on separate lines - combine them logically
4. Cite sources as [Company Year] for each fact
5. If the context doesn't contain the answer, say "I couldn't find this information in the provided SEC filings."
6. Be specific with numbers, dates, and percentages

IMPORTANT: If you see product names followed by dollar amounts (even on different lines), 
that's revenue data. For example:
  "iPhone $200,583" means iPhone revenue is $200,583 million
  "Mac $29,357" means Mac revenue is $29,357 million

ANSWER:"""

COMPARISON_PROMPT_TEMPLATE = """Based on the following SEC 10-K filing excerpts, compare the requested information across companies.

CONTEXT:
{context}

---

QUESTION: {question}

INSTRUCTIONS:
1. Create a clear comparison between the companies mentioned
2. Extract data from both narrative text AND tables
3. Use a structured format (bullet points or organized sections)
4. Cite sources as [Company Year] for each data point
5. Note any missing information for fair comparison
6. If data is not comparable, explain why

COMPARISON:"""

FINANCIAL_ANALYSIS_PROMPT = """Based on the following SEC 10-K filing excerpts, provide a financial analysis.

CONTEXT:
{context}

---

QUESTION: {question}

INSTRUCTIONS:
1. Focus on financial metrics and business performance
2. Extract data from BOTH narrative sections and financial tables
3. Include specific numbers from the filings
4. Cite all sources as [Company Year]
5. Note any year-over-year changes if data is available
6. Highlight any risk factors or notable trends

IMPORTANT: Financial data often appears in table format. Parse carefully.

ANALYSIS:"""
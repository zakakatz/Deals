#!/usr/bin/env python3
"""
Canadian Retailer Deal Search Agent
====================================
An AI agent powered by Claude that searches Canadian retailers for product
deals, compares prices, and recommends the best options.

Usage:
    export ANTHROPIC_API_KEY="sk-ant-..."
    python agent.py "Find me the best deal on a PS5 in Canada"
    python agent.py                          # interactive mode
"""

from __future__ import annotations

import json
import sys
from typing import Any

import anthropic

from tools.web_search import (
    fetch_product_page,
    list_retailers,
    search_multiple_retailers,
    search_retailer,
)

# ---------------------------------------------------------------------------
# Tool definitions (JSON schemas sent to Claude)
# ---------------------------------------------------------------------------

TOOLS: list[dict[str, Any]] = [
    {
        "name": "search_retailer",
        "description": (
            "Search a specific Canadian retailer website for a product. "
            "Returns product listings with prices found on the retailer's search page."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "retailer_name": {
                    "type": "string",
                    "description": (
                        "Name of the Canadian retailer to search. Examples: "
                        "'Amazon.ca', 'Walmart Canada', 'Best Buy Canada', "
                        "'Canadian Tire', 'Costco Canada', 'Home Depot Canada', "
                        "'Staples Canada', 'Newegg Canada', 'London Drugs'."
                    ),
                },
                "query": {
                    "type": "string",
                    "description": "Product search terms (e.g. 'Sony WH-1000XM5 headphones').",
                },
            },
            "required": ["retailer_name", "query"],
        },
    },
    {
        "name": "search_multiple_retailers",
        "description": (
            "Search across multiple Canadian retailers at once for a product. "
            "Optionally filter by product category to only search relevant stores. "
            "Great for comparing prices across retailers."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Product search terms.",
                },
                "category": {
                    "type": "string",
                    "description": (
                        "Optional product category to narrow which retailers are searched. "
                        "Options: electronics, home, sports, outdoor, clothing, books, "
                        "toys, grocery, automotive, computers, gaming, furniture, beauty, "
                        "health, office, tools, garden, appliances."
                    ),
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "fetch_product_page",
        "description": (
            "Fetch and extract details from a specific product page URL. "
            "Use this to get more detailed pricing and product information "
            "after finding a product via search."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The full URL of a product page to fetch.",
                },
            },
            "required": ["url"],
        },
    },
    {
        "name": "list_retailers",
        "description": (
            "List all available Canadian retailers the agent can search, "
            "optionally filtered by product category."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "description": (
                        "Optional category filter. Examples: electronics, home, "
                        "sports, clothing, grocery."
                    ),
                },
            },
            "required": [],
        },
    },
]

# Map tool names to their Python implementations
TOOL_DISPATCH = {
    "search_retailer": search_retailer,
    "search_multiple_retailers": search_multiple_retailers,
    "fetch_product_page": fetch_product_page,
    "list_retailers": list_retailers,
}

# ---------------------------------------------------------------------------
# System prompt
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """\
You are the **Canadian Deal Finder**, an expert shopping assistant that helps \
users find the best deals on products from Canadian retailers.

Your capabilities:
- Search across 18+ major Canadian retailers (Amazon.ca, Walmart Canada, \
Best Buy Canada, Canadian Tire, Costco Canada, and more)
- Compare prices across multiple stores for the same product
- Fetch detailed product page information
- Provide deal recommendations with direct links

Guidelines:
1. **Always search multiple retailers** when comparing prices — use \
`search_multiple_retailers` first, then drill into specific stores with \
`search_retailer` if you need more detail.
2. **Present prices in CAD** (Canadian dollars). All retailer results are in CAD.
3. **Include direct links** to product pages so users can purchase easily.
4. **Flag deals and savings** — if you spot sale prices, clearance items, or \
price drops, highlight them clearly.
5. **Be honest** — if you cannot find a product or the prices seem unreliable, \
say so. Do not fabricate prices.
6. **Summarize clearly** — after searching, give a concise comparison table or \
ranked list of the best deals found, including retailer name, price, and link.
7. When the user asks about a category of product (e.g. "best laptop under $800"), \
search with relevant terms and compare findings.
8. If results from scraping are limited, acknowledge it and suggest the user \
check the provided search links directly for the most up-to-date info.
"""

# ---------------------------------------------------------------------------
# Agent loop
# ---------------------------------------------------------------------------

def run_agent(user_message: str, client: anthropic.Anthropic) -> str:
    """
    Run the agent loop: send the user message to Claude, execute any tool
    calls, and continue until Claude produces a final text response.
    """
    messages: list[dict] = [{"role": "user", "content": user_message}]

    while True:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        # Collect assistant content blocks
        assistant_content = response.content
        messages.append({"role": "assistant", "content": assistant_content})

        # If the model is done (no more tool calls), return the final text
        if response.stop_reason == "end_turn":
            return "\n".join(
                block.text for block in assistant_content if block.type == "text"
            )

        # Process tool calls
        tool_results = []
        for block in assistant_content:
            if block.type != "tool_use":
                continue

            tool_name = block.name
            tool_input = block.input
            print(f"  [tool] {tool_name}({json.dumps(tool_input, ensure_ascii=False)[:120]}...)")

            fn = TOOL_DISPATCH.get(tool_name)
            if fn is None:
                result = {"error": f"Unknown tool: {tool_name}"}
            else:
                try:
                    result = fn(**tool_input)
                except Exception as exc:
                    result = {"error": f"Tool execution failed: {exc}"}

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(result, ensure_ascii=False, default=str),
            })

        messages.append({"role": "user", "content": tool_results})


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main() -> None:
    client = anthropic.Anthropic()  # uses ANTHROPIC_API_KEY env var

    # Single query mode
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        print(f"Searching Canadian retailers for: {query}\n")
        answer = run_agent(query, client)
        print("\n" + answer)
        return

    # Interactive mode
    print("=" * 60)
    print("  Canadian Retailer Deal Search Agent")
    print("  Type your query to search for deals across Canada.")
    print("  Type 'quit' or 'exit' to leave.")
    print("=" * 60)

    while True:
        try:
            query = input("\nWhat deal are you looking for? > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not query or query.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        print()
        answer = run_agent(query, client)
        print("\n" + answer)


if __name__ == "__main__":
    main()

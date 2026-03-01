# Canadian Retailer Deal Search Agent

An AI-powered agent that searches across 18+ major Canadian retailers to find the best deals on products. Built with the Anthropic Claude API.

## Features

- **Multi-retailer search** — Compare prices across Amazon.ca, Walmart Canada, Best Buy, Canadian Tire, Costco, and 13+ more Canadian stores
- **Category-aware** — Automatically picks relevant retailers based on product category (electronics, sports, home, etc.)
- **Price extraction** — Scrapes retailer pages and extracts product names, prices, and sale prices
- **Deal comparison** — Claude analyzes results and presents a ranked summary of the best deals
- **Direct links** — Every result includes a link to the retailer's product/search page
- **Interactive & CLI modes** — Use interactively or pass a one-shot query

## Supported Retailers

| Retailer | Categories |
|---|---|
| Amazon.ca | Electronics, Home, Books, Clothing, Toys, Grocery |
| Walmart Canada | Electronics, Home, Grocery, Clothing, Toys |
| Best Buy Canada | Electronics, Computers, Appliances, Gaming |
| Canadian Tire | Automotive, Home, Tools, Sports, Outdoor |
| Costco Canada | Electronics, Home, Grocery, Clothing |
| Home Depot Canada | Home Improvement, Tools, Garden, Appliances |
| Lowe's Canada | Home Improvement, Tools, Garden, Appliances |
| Staples Canada | Office, Computers, Electronics, Furniture |
| The Source | Electronics, Computers, Phones, Gaming |
| Sport Chek | Sports, Fitness, Outdoor, Clothing |
| Hudson's Bay | Clothing, Home, Beauty, Fashion |
| Shoppers Drug Mart | Health, Beauty, Pharmacy, Grocery |
| London Drugs | Electronics, Health, Beauty, Home |
| Newegg Canada | Electronics, Computers, Components, Gaming |
| IKEA Canada | Furniture, Home, Kitchen, Storage |
| Indigo / Chapters | Books, Toys, Home, Gifts |
| MEC | Outdoor, Camping, Cycling, Climbing |
| Toys R Us Canada | Toys, Baby, Games, Outdoor |

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Set your Anthropic API key
export ANTHROPIC_API_KEY="sk-ant-..."
```

## Usage

### Interactive mode
```bash
python agent.py
```

### One-shot query
```bash
python agent.py "Find me the best deal on AirPods Pro in Canada"
python agent.py "Compare prices for a KitchenAid stand mixer"
python agent.py "Cheapest PS5 across Canadian stores"
```

### Example output
```
Searching Canadian retailers for: best deal on Sony WH-1000XM5

  [tool] search_multiple_retailers({"query": "Sony WH-1000XM5", "category": "electronics"})
  [tool] search_retailer({"retailer_name": "Amazon.ca", "query": "Sony WH-1000XM5"})

Here are the best deals I found for the Sony WH-1000XM5 in Canada:

| Retailer         | Price    | Notes          | Link                     |
|------------------|----------|----------------|--------------------------|
| Amazon.ca        | $349.99  | Prime eligible | https://amazon.ca/...    |
| Best Buy Canada  | $379.99  | On sale        | https://bestbuy.ca/...   |
| ...              | ...      | ...            | ...                      |
```

## Project Structure

```
Deals/
├── agent.py                      # Main agent loop & CLI entry point
├── requirements.txt              # Python dependencies
├── retailers/
│   ├── __init__.py
│   └── canadian_retailers.py     # Retailer definitions & helpers
└── tools/
    ├── __init__.py
    └── web_search.py             # Web scraping tools for the agent
```

## How It Works

1. **User query** is sent to Claude with a set of tool definitions
2. Claude decides which tools to call (search one retailer, search many, fetch a product page, etc.)
3. The tools make HTTP requests to retailer websites and extract product/price data using BeautifulSoup
4. Results are sent back to Claude, which analyzes and summarizes the best deals
5. The agent loop continues until Claude produces a final response with recommendations

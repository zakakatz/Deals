"""
Canadian retailer definitions used by the search agent.

Each retailer entry includes:
  - name: Display name
  - domain: Base URL
  - search_url: URL template for product searches ({query} is replaced)
  - categories: What the retailer is known for
"""

RETAILERS = [
    {
        "name": "Amazon.ca",
        "domain": "https://www.amazon.ca",
        "search_url": "https://www.amazon.ca/s?k={query}",
        "categories": ["electronics", "home", "books", "clothing", "toys", "grocery", "general"],
    },
    {
        "name": "Walmart Canada",
        "domain": "https://www.walmart.ca",
        "search_url": "https://www.walmart.ca/search?q={query}",
        "categories": ["electronics", "home", "grocery", "clothing", "toys", "general"],
    },
    {
        "name": "Best Buy Canada",
        "domain": "https://www.bestbuy.ca",
        "search_url": "https://www.bestbuy.ca/en-ca/search?search={query}",
        "categories": ["electronics", "computers", "appliances", "gaming"],
    },
    {
        "name": "Canadian Tire",
        "domain": "https://www.canadiantire.ca",
        "search_url": "https://www.canadiantire.ca/en/search.html?q={query}",
        "categories": ["automotive", "home", "tools", "sports", "outdoor", "garden"],
    },
    {
        "name": "The Source",
        "domain": "https://www.thesource.ca",
        "search_url": "https://www.thesource.ca/en-ca/search?q={query}",
        "categories": ["electronics", "computers", "phones", "gaming"],
    },
    {
        "name": "Costco Canada",
        "domain": "https://www.costco.ca",
        "search_url": "https://www.costco.ca/CatalogSearch?keyword={query}",
        "categories": ["electronics", "home", "grocery", "clothing", "general"],
    },
    {
        "name": "Home Depot Canada",
        "domain": "https://www.homedepot.ca",
        "search_url": "https://www.homedepot.ca/search?q={query}",
        "categories": ["home improvement", "tools", "garden", "appliances"],
    },
    {
        "name": "Lowe's Canada",
        "domain": "https://www.lowes.ca",
        "search_url": "https://www.lowes.ca/search?q={query}",
        "categories": ["home improvement", "tools", "garden", "appliances"],
    },
    {
        "name": "Staples Canada",
        "domain": "https://www.staples.ca",
        "search_url": "https://www.staples.ca/search?query={query}",
        "categories": ["office", "computers", "electronics", "furniture"],
    },
    {
        "name": "Sport Chek",
        "domain": "https://www.sportchek.ca",
        "search_url": "https://www.sportchek.ca/search.html?q={query}",
        "categories": ["sports", "fitness", "outdoor", "clothing"],
    },
    {
        "name": "Hudson's Bay",
        "domain": "https://www.thebay.com",
        "search_url": "https://www.thebay.com/search?q={query}",
        "categories": ["clothing", "home", "beauty", "fashion"],
    },
    {
        "name": "Shoppers Drug Mart",
        "domain": "https://www.shoppersdrugmart.ca",
        "search_url": "https://www.shoppersdrugmart.ca/search?q={query}",
        "categories": ["health", "beauty", "pharmacy", "grocery"],
    },
    {
        "name": "London Drugs",
        "domain": "https://www.londondrugs.com",
        "search_url": "https://www.londondrugs.com/search/?q={query}",
        "categories": ["electronics", "health", "beauty", "home"],
    },
    {
        "name": "Newegg Canada",
        "domain": "https://www.newegg.ca",
        "search_url": "https://www.newegg.ca/p/pl?d={query}",
        "categories": ["electronics", "computers", "components", "gaming"],
    },
    {
        "name": "IKEA Canada",
        "domain": "https://www.ikea.com/ca/en",
        "search_url": "https://www.ikea.com/ca/en/search/?q={query}",
        "categories": ["furniture", "home", "kitchen", "storage"],
    },
    {
        "name": "Indigo / Chapters",
        "domain": "https://www.indigo.ca",
        "search_url": "https://www.indigo.ca/en-ca/search/?keywords={query}",
        "categories": ["books", "toys", "home", "gifts"],
    },
    {
        "name": "MEC (Mountain Equipment Company)",
        "domain": "https://www.mec.ca",
        "search_url": "https://www.mec.ca/en/search?text={query}",
        "categories": ["outdoor", "camping", "cycling", "climbing", "sports"],
    },
    {
        "name": "Toys R Us Canada",
        "domain": "https://www.toysrus.ca",
        "search_url": "https://www.toysrus.ca/en/search?q={query}",
        "categories": ["toys", "baby", "games", "outdoor"],
    },
]


def get_retailers_for_category(category: str) -> list[dict]:
    """Return retailers that sell products in the given category."""
    category = category.lower()
    return [r for r in RETAILERS if category in r["categories"]]


def get_all_retailer_names() -> list[str]:
    """Return a list of all retailer names."""
    return [r["name"] for r in RETAILERS]


def get_retailer_by_name(name: str) -> dict | None:
    """Look up a retailer by name (case-insensitive partial match)."""
    name_lower = name.lower()
    for r in RETAILERS:
        if name_lower in r["name"].lower():
            return r
    return None

from backend.database import DatabaseManager

db = DatabaseManager()
articles = db.get_articles(limit=10)

print(f"\n=== ARTICLES IN DATABASE ===")
print(f"Total fetched: {len(articles)}\n")

for i, article in enumerate(articles, 1):
    title = article.get('title', 'No title')[:70]
    source = article.get('source', 'Unknown')
    bias = article.get('bias_score', 'N/A')
    category = article.get('category', 'N/A')
    
    print(f"{i}. {title}...")
    print(f"   Source: {source} | Bias: {bias} | Category: {category}\n")

db.close()

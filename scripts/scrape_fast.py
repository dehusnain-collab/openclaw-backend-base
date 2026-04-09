#!/usr/bin/env python3
import urllib.request
import urllib.parse
import re
import csv
import time
import sys

def fetch_url(url):
    """Fetch URL with headers."""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    }
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.read().decode('utf-8')
    except Exception as e:
        print(f"Error: {e}")
        return None

def extract_books_from_page(html, page_url):
    """Extract book information from a listing page."""
    books = []
    
    # Find all book articles
    book_pattern = r'<article class="product_pod">(.*?)</article>'
    book_matches = re.findall(book_pattern, html, re.DOTALL)
    
    for book_html in book_matches:
        book = {}
        
        # Extract title from image alt
        title_match = re.search(r'<img alt="([^"]+)"', book_html)
        if title_match:
            book['title'] = title_match.group(1)
        else:
            # Alternative: extract from h3
            h3_match = re.search(r'<h3>(.*?)</h3>', book_html, re.DOTALL)
            if h3_match:
                book['title'] = re.sub(r'<.*?>', '', h3_match.group(1)).strip()
            else:
                book['title'] = 'N/A'
        
        # Extract price
        price_match = re.search(r'<p class="price_color">(.*?)</p>', book_html)
        book['price'] = price_match.group(1).strip() if price_match else 'N/A'
        
        # Extract availability
        avail_match = re.search(r'<p class="instock availability">(.*?)</p>', book_html, re.DOTALL)
        if avail_match:
            book['availability'] = re.sub(r'<.*?>', '', avail_match.group(1)).strip()
        else:
            book['availability'] = 'N/A'
        
        # Extract rating
        rating_match = re.search(r'<p class="star-rating ([^"]+)">', book_html)
        if rating_match:
            rating = rating_match.group(1)
            rating_map = {'One': '1', 'Two': '2', 'Three': '3', 'Four': '4', 'Five': '5'}
            book['rating'] = rating_map.get(rating, rating)
        else:
            book['rating'] = 'N/A'
        
        # Extract link
        link_match = re.search(r'<a href="([^"]+)"', book_html)
        if link_match:
            book_path = link_match.group(1)
            # Construct full URL
            if book_path.startswith('../../../'):
                book['url'] = f"http://books.toscrape.com/{book_path[9:]}"
            elif book_path.startswith('../../'):
                book['url'] = f"http://books.toscrape.com/{book_path[6:]}"
            elif book_path.startswith('../'):
                book['url'] = f"http://books.toscrape.com/catalogue/{book_path[3:]}"
            elif book_path.startswith('catalogue/'):
                book['url'] = f"http://books.toscrape.com/{book_path}"
            else:
                book['url'] = f"http://books.toscrape.com/catalogue/{book_path}"
        else:
            book['url'] = 'N/A'
        
        # Default values for fields we're not extracting from listing pages
        book['category'] = 'N/A'
        book['description'] = 'N/A'
        book['upc'] = 'N/A'
        
        books.append(book)
    
    return books

def scrape_multiple_pages(num_pages=10):
    """Scrape multiple pages efficiently."""
    base_url = "http://books.toscrape.com"
    all_books = []
    
    print(f"Scraping {num_pages} pages from books.toscrape.com...")
    print(f"Expected: {num_pages * 20} books")
    print("=" * 50)
    
    for page_num in range(1, num_pages + 1):
        # Construct page URL
        if page_num == 1:
            page_url = base_url
        else:
            page_url = f"{base_url}/catalogue/page-{page_num}.html"
        
        print(f"Page {page_num}/{num_pages}: {page_url}")
        
        # Fetch page
        html = fetch_url(page_url)
        if not html:
            print(f"  Failed to fetch page {page_num}")
            continue
        
        # Extract books from this page
        books = extract_books_from_page(html, page_url)
        all_books.extend(books)
        
        print(f"  Extracted {len(books)} books")
        print(f"  Total so far: {len(all_books)} books")
        
        # Small delay between pages
        if page_num < num_pages:
            time.sleep(0.3)
    
    print("=" * 50)
    print(f"Scraping completed. Total books: {len(all_books)}")
    return all_books

def save_to_csv(books, filename):
    """Save books to CSV file."""
    if not books:
        print("No books to save.")
        return False
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['title', 'price', 'availability', 'category', 'rating', 
                         'description', 'upc', 'url']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for book in books:
                writer.writerow(book)
        
        print(f"Successfully saved {len(books)} books to {filename}")
        return True
    except Exception as e:
        print(f"Error saving CSV: {e}")
        return False

def main():
    # Scrape 10 pages (200 books) for a good sample
    num_pages = 10
    books = scrape_multiple_pages(num_pages)
    
    if books:
        # Save to CSV
        csv_filename = "/home/node/.openclaw/workspace/books_toscrape_200.csv"
        if save_to_csv(books, csv_filename):
            print(f"\nScraping completed successfully!")
            print(f"Total books scraped: {len(books)}")
            print(f"CSV file saved to: {csv_filename}")
            
            # Show statistics
            print("\n=== STATISTICS ===")
            
            # Price analysis
            prices = []
            for book in books:
                if book['price'] != 'N/A':
                    try:
                        price = float(book['price'].replace('£', '').replace(',', ''))
                        prices.append(price)
                    except:
                        pass
            
            if prices:
                print(f"Average price: £{sum(prices)/len(prices):.2f}")
                print(f"Min price: £{min(prices):.2f}")
                print(f"Max price: £{max(prices):.2f}")
            
            # Rating distribution
            rating_counts = {}
            for book in books:
                rating = book['rating']
                if rating != 'N/A':
                    rating_counts[rating] = rating_counts.get(rating, 0) + 1
            
            print("\nRating distribution:")
            for rating in sorted(rating_counts.keys()):
                print(f"  {rating}/5: {rating_counts[rating]} books")
            
            # Show sample
            print("\n=== SAMPLE (first 5 books) ===")
            for i, book in enumerate(books[:5]):
                print(f"\n{i+1}. {book['title'][:60]}...")
                print(f"   Price: {book['price']}")
                print(f"   Rating: {book['rating']}/5")
                print(f"   Availability: {book['availability']}")
                print(f"   URL: {book['url'][:60]}...")
        else:
            print("Failed to save CSV file.")
            return 1
    else:
        print("No books were scraped.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
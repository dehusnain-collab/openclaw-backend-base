#!/usr/bin/env python3
import urllib.request
import urllib.parse
import re
import csv
import time
import sys
from html.parser import HTMLParser

class SimpleHTMLParser(HTMLParser):
    """Simple HTML parser to extract book links and details."""
    def __init__(self):
        super().__init__()
        self.links = []
        self.in_product = False
        self.current_book = {}
        self.capture_data = False
        self.current_tag = ''
        self.book_data = []
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        
        # Look for book articles
        if tag == 'article' and ('class', 'product_pod') in attrs:
            self.in_product = True
            self.current_book = {}
        
        # Get book link
        if self.in_product and tag == 'a' and 'href' in attrs_dict:
            href = attrs_dict['href']
            if 'catalogue' in href or '../' in href:
                self.current_book['link'] = href
        
        # Get image alt (title)
        if self.in_product and tag == 'img' and 'alt' in attrs_dict:
            self.current_book['title'] = attrs_dict['alt']
        
        # Get price
        if tag == 'p' and ('class', 'price_color') in attrs:
            self.capture_data = True
            self.current_tag = 'price'
        
        # Get availability
        if tag == 'p' and ('class', 'instock availability') in attrs:
            self.capture_data = True
            self.current_tag = 'availability'
    
    def handle_data(self, data):
        if self.capture_data:
            data = data.strip()
            if data:
                if self.current_tag == 'price':
                    self.current_book['price'] = data
                elif self.current_tag == 'availability':
                    self.current_book['availability'] = data
    
    def handle_endtag(self, tag):
        if tag == 'article' and self.in_product:
            self.in_product = False
            if self.current_book:
                self.book_data.append(self.current_book.copy())
        
        if tag in ['p', 'h3', 'a']:
            self.capture_data = False
            self.current_tag = ''

def fetch_url(url):
    """Fetch URL content with error handling."""
    try:
        req = urllib.request.Request(
            url,
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.read().decode('utf-8')
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

def extract_book_details(html, book_url):
    """Extract book details from individual book page."""
    details = {
        'title': 'N/A',
        'price': 'N/A',
        'availability': 'N/A',
        'category': 'N/A',
        'rating': 'N/A',
        'description': 'N/A',
        'upc': 'N/A'
    }
    
    # Extract title (simplified regex approach)
    title_match = re.search(r'<h1>(.*?)</h1>', html, re.DOTALL)
    if title_match:
        details['title'] = re.sub(r'<.*?>', '', title_match.group(1)).strip()
    
    # Extract price
    price_match = re.search(r'<p class="price_color">(.*?)</p>', html)
    if price_match:
        details['price'] = price_match.group(1).strip()
    
    # Extract availability
    avail_match = re.search(r'<p class="instock availability">(.*?)</p>', html, re.DOTALL)
    if avail_match:
        details['availability'] = re.sub(r'<.*?>', '', avail_match.group(1)).strip()
    
    # Extract category from breadcrumb
    category_match = re.search(r'<a href="[^"]*">([^<]+)</a></li>\s*<li class="active">', html)
    if category_match:
        details['category'] = category_match.group(1).strip()
    
    # Extract rating
    rating_match = re.search(r'<p class="star-rating ([^"]+)">', html)
    if rating_match:
        rating = rating_match.group(1)
        rating_map = {'One': '1', 'Two': '2', 'Three': '3', 'Four': '4', 'Five': '5'}
        details['rating'] = rating_map.get(rating, rating)
    
    # Extract description
    desc_match = re.search(r'<div id="product_description"[^>]*>\s*<h2>[^<]*</h2>\s*<p>(.*?)</p>', html, re.DOTALL)
    if desc_match:
        details['description'] = desc_match.group(1).strip()[:200]
    
    # Extract UPC from product table
    upc_match = re.search(r'<th>UPC</th>\s*<td>(.*?)</td>', html)
    if upc_match:
        details['upc'] = upc_match.group(1).strip()
    
    details['url'] = book_url
    return details

def scrape_books():
    """Main scraping function."""
    base_url = "http://books.toscrape.com"
    all_books = []
    page_num = 1
    max_pages = 5  # Limit to 5 pages for demo (100 books)
    
    print("Starting to scrape books.toscrape.com (limited to 5 pages for demo)...")
    
    while page_num <= max_pages:
        if page_num == 1:
            page_url = base_url
        else:
            page_url = f"{base_url}/catalogue/page-{page_num}.html"
        
        print(f"Scraping page {page_num}: {page_url}")
        
        html = fetch_url(page_url)
        if not html:
            break
        
        # Parse page for book links
        parser = SimpleHTMLParser()
        parser.feed(html)
        
        if not parser.book_data:
            print("No books found on page.")
            break
        
        print(f"  Found {len(parser.book_data)} books on page {page_num}")
        
        # Process each book
        for i, book in enumerate(parser.book_data):
            # Construct full book URL
            book_path = book.get('link', '')
            if book_path.startswith('../../../'):
                book_url = f"{base_url}/{book_path[9:]}"
            elif book_path.startswith('../../'):
                book_url = f"{base_url}/{book_path[6:]}"
            elif book_path.startswith('../'):
                book_url = f"http://books.toscrape.com/catalogue/{book_path[3:]}"
            elif book_path.startswith('catalogue/'):
                book_url = f"{base_url}/{book_path}"
            else:
                book_url = f"http://books.toscrape.com/catalogue/{book_path}"
            
            # Fetch and parse book details page
            print(f"  Processing book {i+1}: {book.get('title', 'Unknown')[:40]}...")
            book_html = fetch_url(book_url)
            
            if book_html:
                details = extract_book_details(book_html, book_url)
                # Merge with basic info
                details['title'] = book.get('title', details['title'])
                details['price'] = book.get('price', details['price'])
                details['availability'] = book.get('availability', details['availability'])
                
                all_books.append(details)
            
            # Small delay to be polite
            time.sleep(0.1)
        
        # Check for next page
        if '>next</a>' in html or 'class="next"' in html:
            page_num += 1
        else:
            print("No more pages found.")
            break
    
    return all_books

def save_to_csv(books, filename):
    """Save books to CSV file."""
    if not books:
        print("No books to save.")
        return False
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['title', 'price', 'availability', 'category', 'rating', 'description', 'upc', 'url']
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
    # Scrape books
    books = scrape_books()
    
    if books:
        # Save to CSV
        csv_filename = "/home/node/.openclaw/workspace/books_toscrape.csv"
        if save_to_csv(books, csv_filename):
            print(f"\nScraping completed successfully!")
            print(f"Total books scraped: {len(books)}")
            print(f"CSV file saved to: {csv_filename}")
            
            # Show sample
            print("\nSample of first 5 books:")
            for i, book in enumerate(books[:5]):
                print(f"\n{i+1}. {book['title'][:50]}...")
                print(f"   Price: {book['price']}")
                print(f"   Category: {book['category']}")
                print(f"   Rating: {book['rating']}/5")
                print(f"   Availability: {book['availability']}")
        else:
            print("Failed to save CSV file.")
            return 1
    else:
        print("No books were scraped.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
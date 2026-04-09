#!/usr/bin/env python3
import urllib.request
import urllib.parse
import re
import csv
import time
import sys
from html.parser import HTMLParser

class BookListParser(HTMLParser):
    """Parser to extract book links from listing pages."""
    def __init__(self):
        super().__init__()
        self.book_links = []
        self.current_link = None
        self.in_h3 = False
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        
        # Look for book links inside h3 tags
        if tag == 'h3':
            self.in_h3 = True
        
        if self.in_h3 and tag == 'a' and 'href' in attrs_dict:
            href = attrs_dict['href']
            # Store the link
            self.current_link = href
    
    def handle_endtag(self, tag):
        if tag == 'h3':
            self.in_h3 = False
            if self.current_link:
                self.book_links.append(self.current_link)
                self.current_link = None

def fetch_url(url, retries=3):
    """Fetch URL content with retries and proper headers."""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as response:
                if response.status == 200:
                    return response.read().decode('utf-8')
                else:
                    print(f"  HTTP {response.status} for {url}")
                    if attempt < retries - 1:
                        time.sleep(2 ** attempt)  # Exponential backoff
        except Exception as e:
            print(f"  Attempt {attempt + 1} failed for {url}: {e}")
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
    
    return None

def extract_book_info(html, book_url):
    """Extract book information from HTML."""
    info = {
        'title': 'N/A',
        'price': 'N/A',
        'availability': 'N/A',
        'category': 'N/A',
        'rating': 'N/A',
        'description': 'N/A',
        'upc': 'N/A',
        'url': book_url
    }
    
    # Extract title
    title_match = re.search(r'<h1>(.*?)</h1>', html, re.DOTALL)
    if title_match:
        info['title'] = re.sub(r'<.*?>', '', title_match.group(1)).strip()
    
    # Extract price
    price_match = re.search(r'<p class="price_color">(.*?)</p>', html)
    if price_match:
        info['price'] = price_match.group(1).strip()
    
    # Extract availability
    avail_match = re.search(r'<p class="instock availability">(.*?)</p>', html, re.DOTALL)
    if avail_match:
        info['availability'] = re.sub(r'<.*?>', '', avail_match.group(1)).strip()
    
    # Extract category from breadcrumb (more robust pattern)
    # Look for the second-to-last link in breadcrumb
    breadcrumb_pattern = r'<ul class="breadcrumb">(.*?)</ul>'
    breadcrumb_match = re.search(breadcrumb_pattern, html, re.DOTALL)
    if breadcrumb_match:
        breadcrumb_html = breadcrumb_match.group(1)
        # Find all links in breadcrumb
        links = re.findall(r'<a href="[^"]*">([^<]+)</a>', breadcrumb_html)
        if len(links) >= 2:  # Usually: Home > Category > Book Title
            info['category'] = links[1].strip()
    
    # Extract rating
    rating_match = re.search(r'<p class="star-rating ([^"]+)">', html)
    if rating_match:
        rating = rating_match.group(1)
        rating_map = {'One': '1', 'Two': '2', 'Three': '3', 'Four': '4', 'Five': '5'}
        info['rating'] = rating_map.get(rating, rating)
    
    # Extract description
    # Look for product_description div, then the next p tag
    desc_pattern = r'<div id="product_description"[^>]*>.*?<p>(.*?)</p>'
    desc_match = re.search(desc_pattern, html, re.DOTALL)
    if desc_match:
        description = desc_match.group(1).strip()
        # Clean up HTML tags
        description = re.sub(r'<.*?>', '', description)
        info['description'] = description[:300] + '...' if len(description) > 300 else description
    
    # Extract UPC from product table
    upc_pattern = r'<th>UPC</th>\s*<td>(.*?)</td>'
    upc_match = re.search(upc_pattern, html)
    if upc_match:
        info['upc'] = upc_match.group(1).strip()
    
    return info

def scrape_all_books():
    """Scrape all books from all pages."""
    base_url = "http://books.toscrape.com"
    all_books = []
    page_num = 1
    max_pages = 50  # There are 50 pages total (1000 books / 20 per page)
    
    print(f"Starting to scrape ALL books from books.toscrape.com...")
    print(f"Expected: {max_pages} pages, ~1000 books")
    print("=" * 60)
    
    while page_num <= max_pages:
        # Construct page URL
        if page_num == 1:
            page_url = base_url
        else:
            page_url = f"{base_url}/catalogue/page-{page_num}.html"
        
        print(f"Scraping page {page_num:2d}/{max_pages}: {page_url}")
        
        # Fetch page
        html = fetch_url(page_url)
        if not html:
            print(f"  Failed to fetch page {page_num}, stopping.")
            break
        
        # Parse book links from this page
        parser = BookListParser()
        parser.feed(html)
        
        if not parser.book_links:
            print(f"  No books found on page {page_num}, stopping.")
            break
        
        print(f"  Found {len(parser.book_links)} books on this page")
        
        # Process each book on this page
        books_this_page = 0
        for i, book_path in enumerate(parser.book_links):
            # Construct full book URL
            if book_path.startswith('../../../'):
                book_url = f"{base_url}/{book_path[9:]}"
            elif book_path.startswith('../../'):
                book_url = f"{base_url}/{book_path[6:]}"
            elif book_path.startswith('../'):
                book_url = f"{base_url}/catalogue/{book_path[3:]}"
            elif book_path.startswith('catalogue/'):
                book_url = f"{base_url}/{book_path}"
            else:
                book_url = f"{base_url}/catalogue/{book_path}"
            
            # Fetch book details page
            book_html = fetch_url(book_url)
            
            if book_html:
                book_info = extract_book_info(book_html, book_url)
                all_books.append(book_info)
                books_this_page += 1
                
                # Progress indicator
                if (i + 1) % 5 == 0 or (i + 1) == len(parser.book_links):
                    print(f"    Processed {i + 1}/{len(parser.book_links)} books")
            else:
                print(f"    Failed to fetch book {i + 1}: {book_url}")
            
            # Be polite - small delay between requests
            time.sleep(0.2)
        
        print(f"  Successfully scraped {books_this_page} books from page {page_num}")
        print(f"  Total so far: {len(all_books)} books")
        
        # Check if there's a next page
        if 'class="next"' not in html and '>next</a>' not in html:
            print("  No 'next' link found, reached last page.")
            break
        
        page_num += 1
        
        # Small delay between pages
        time.sleep(0.5)
    
    print("=" * 60)
    print(f"Scraping completed. Total books scraped: {len(all_books)}")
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
                # Clean up data for CSV
                cleaned_book = {}
                for key, value in book.items():
                    if isinstance(value, str):
                        # Remove quotes that might break CSV
                        cleaned_value = value.replace('"', "'")
                        # Escape commas in titles
                        if ',' in cleaned_value and key == 'title':
                            cleaned_value = f'"{cleaned_value}"'
                        cleaned_book[key] = cleaned_value
                    else:
                        cleaned_book[key] = value
                
                writer.writerow(cleaned_book)
        
        print(f"Successfully saved {len(books)} books to {filename}")
        return True
    except Exception as e:
        print(f"Error saving CSV: {e}")
        return False

def main():
    # Scrape all books
    books = scrape_all_books()
    
    if books:
        # Save to CSV
        csv_filename = "/home/node/.openclaw/workspace/all_books_toscrape.csv"
        if save_to_csv(books, csv_filename):
            print(f"\nScraping completed successfully!")
            print(f"Total books scraped: {len(books)}")
            print(f"CSV file saved to: {csv_filename}")
            
            # Show statistics
            print("\n=== STATISTICS ===")
            print(f"Unique categories: {len(set(b['category'] for b in books if b['category'] != 'N/A'))}")
            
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
            print("\n=== SAMPLE (first 3 books) ===")
            for i, book in enumerate(books[:3]):
                print(f"\n{i+1}. {book['title'][:60]}...")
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
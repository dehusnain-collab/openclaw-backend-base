#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
import csv
import time
import sys

def scrape_book_page(url):
    """Scrape a single book page for details."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract book details
        title = soup.find('h1').text.strip() if soup.find('h1') else 'N/A'
        
        price = soup.find('p', class_='price_color')
        price = price.text.strip() if price else 'N/A'
        
        availability = soup.find('p', class_='instock availability')
        availability = availability.text.strip() if availability else 'N/A'
        
        # Extract description
        description = ''
        desc_div = soup.find('div', id='product_description')
        if desc_div:
            next_sibling = desc_div.find_next_sibling('p')
            if next_sibling:
                description = next_sibling.text.strip()
        
        # Extract product information table
        product_info = {}
        table = soup.find('table', class_='table table-striped')
        if table:
            rows = table.find_all('tr')
            for row in rows:
                header = row.find('th')
                value = row.find('td')
                if header and value:
                    product_info[header.text.strip()] = value.text.strip()
        
        # Extract rating
        rating_div = soup.find('p', class_='star-rating')
        rating = 'N/A'
        if rating_div:
            rating_classes = rating_div.get('class', [])
            for cls in rating_classes:
                if cls != 'star-rating':
                    rating = cls.replace('One', '1').replace('Two', '2').replace('Three', '3').replace('Four', '4').replace('Five', '5')
        
        # Extract category
        category = 'N/A'
        breadcrumb = soup.find('ul', class_='breadcrumb')
        if breadcrumb:
            links = breadcrumb.find_all('a')
            if len(links) >= 3:
                category = links[2].text.strip()
        
        return {
            'title': title,
            'price': price,
            'availability': availability,
            'description': description[:200] + '...' if len(description) > 200 else description,
            'category': category,
            'rating': rating,
            'upc': product_info.get('UPC', 'N/A'),
            'product_type': product_info.get('Product Type', 'N/A'),
            'price_excl_tax': product_info.get('Price (excl. tax)', 'N/A'),
            'price_incl_tax': product_info.get('Price (incl. tax)', 'N/A'),
            'tax': product_info.get('Tax', 'N/A'),
            'availability_num': product_info.get('Availability', 'N/A'),
            'num_reviews': product_info.get('Number of reviews', 'N/A'),
            'url': url
        }
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return None

def scrape_books_toscrape():
    """Main function to scrape books.toscrape.com"""
    base_url = "http://books.toscrape.com"
    catalogue_url = "http://books.toscrape.com/catalogue"
    
    all_books = []
    page_num = 1
    
    print("Starting to scrape books.toscrape.com...")
    
    while True:
        if page_num == 1:
            page_url = base_url
        else:
            page_url = f"{base_url}/catalogue/page-{page_num}.html"
        
        print(f"Scraping page {page_num}: {page_url}")
        
        try:
            response = requests.get(page_url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all book links on the page
            books = soup.find_all('article', class_='product_pod')
            
            if not books:
                print("No books found on page, stopping.")
                break
            
            for book in books:
                # Get book detail page link
                link = book.find('h3').find('a')
                if link and link.get('href'):
                    book_path = link['href']
                    # Fix relative URLs
                    if book_path.startswith('../../../'):
                        book_url = f"{base_url}/{book_path[9:]}"
                    elif book_path.startswith('../../'):
                        book_url = f"{base_url}/{book_path[6:]}"
                    elif book_path.startswith('../'):
                        book_url = f"{catalogue_url}/{book_path[3:]}"
                    else:
                        book_url = f"{catalogue_url}/{book_path}"
                    
                    # Scrape individual book page
                    book_data = scrape_book_page(book_url)
                    if book_data:
                        all_books.append(book_data)
                        print(f"  Scraped: {book_data['title'][:50]}...")
                    
                    # Be polite - small delay between requests
                    time.sleep(0.1)
            
            # Check if there's a next page
            next_button = soup.find('li', class_='next')
            if not next_button:
                print("No more pages found.")
                break
                
            page_num += 1
            
        except requests.exceptions.RequestException as e:
            print(f"Error accessing page {page_num}: {e}")
            break
        except Exception as e:
            print(f"Unexpected error on page {page_num}: {e}")
            break
    
    return all_books

def save_to_csv(books, filename):
    """Save scraped books to CSV file."""
    if not books:
        print("No books to save.")
        return False
    
    # Define CSV headers
    fieldnames = [
        'title', 'price', 'availability', 'description', 'category', 'rating',
        'upc', 'product_type', 'price_excl_tax', 'price_incl_tax', 'tax',
        'availability_num', 'num_reviews', 'url'
    ]
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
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
    # Scrape all books
    books = scrape_books_toscrape()
    
    if books:
        # Save to CSV
        csv_filename = "/home/node/.openclaw/workspace/books_toscrape.csv"
        if save_to_csv(books, csv_filename):
            print(f"\nScraping completed successfully!")
            print(f"Total books scraped: {len(books)}")
            print(f"CSV file saved to: {csv_filename}")
            
            # Show sample of first 3 books
            print("\nSample of first 3 books:")
            for i, book in enumerate(books[:3]):
                print(f"\n{i+1}. {book['title'][:50]}...")
                print(f"   Price: {book['price']}")
                print(f"   Category: {book['category']}")
                print(f"   Rating: {book['rating']}/5")
        else:
            print("Failed to save CSV file.")
            return 1
    else:
        print("No books were scraped.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
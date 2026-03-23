from playwright.sync_api import sync_playwright
from Data_to_scrape import configs as cfg
from bs4 import BeautifulSoup
from ParseData import parse_data as parse
import SQL_Insert_Data as s

class ScrapingConfig:
    def __init__(self, search_query, country_check):
        self.SEARCH_QUERY = search_query
        self.COUNTRY_CHECK = country_check
        
        self.base_url = "https://www.ebay.com/sch/i.html"

def main():
    
    match input("Manually insert parameters? (y/n): ").strip().lower():
        
        case "y":
            config = ScrapingConfig(
                search_query=input("Enter search query: ").strip(),
                base_url=input("Enter base URL: ").strip(),
                country_check=input("Enter country (uk, germany, france, brazil): ").strip().lower()
            )
            scraping(config)
            
        case "n":
            for config in cfg:
                scraping(config)

def scraping(config):
    COUNTRY_CHECK = config.COUNTRY_CHECK
    URL_CHECK = set()
    page_num = 1
    new_items_this_page = 0

    match COUNTRY_CHECK:
        case "uk":
            id_cat = 3499
        case "germany":
            id_cat = 3489
        case "france":
            id_cat = 17734
        case "brazil":
            id_cat = 145826
        case _:
            print("Invalid country. Defaulting to USA.")
            id_cat = 261

    records = []

    with sync_playwright() as play:
        browser = play.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            locale="en-US",
            extra_http_headers={
                "Accept-Language": "en-US,en;q=0.9",
                "X-EBAY-C-MARKETPLACE-ID": "EBAY-US"
            }
        )

        page = context.new_page()

        while True:
            url = (
                f"{config.base_url}"
                f'?_nkw="{config.SEARCH_QUERY}"'
                f"&_sacat={id_cat}"
                f"&LH_Sold=1"
                f"&LH_Complete=1"
                f"&LH_Auction=1"
                f"&_pgn={page_num}"
                f"&_ipg=240"
                )

            print(f"Scraping page {page_num}...")
            
            try:
                page = context.new_page()
                
                page.goto(url, wait_until="commit", timeout=60000)
                page.wait_for_timeout(8000) # Short breather for the cards to load
                
                html = page.content()
                
                soup = BeautifulSoup(html, "html.parser")
                
                items = soup.select(".srp-results.srp-list li.s-card, li.s-item") 

                for item in items:
                    
                    title = item.select_one(".s-card__title .su-styled-text, .s-item__title")
                    price = item.select_one(".s-card__price, .s-item__price")
                    date_text = item.select_one(".s-card__caption .su-styled-text, .s-item__ended-date")
                    link = item.select_one("a") 

                    if title and price:
                        web_title = title.get_text(strip=True)
                        web_price = price.get_text(strip=True)
                        web_date = date_text.get_text(strip=True) if date_text else "N/A"
                        web_raw_link = link['href'] if link and link.has_attr('href') else "N/A"
                        
                        cleaned_link = web_raw_link.split("?")[0]
                        
                        if cleaned_link in URL_CHECK:
                            parse(records)
                            break
                        
                        else:
                            URL_CHECK.add(cleaned_link)
                            records.append({"title": web_title, "price": web_price, "date": web_date, "url": cleaned_link})
                            new_items_this_page += 1

                if new_items_this_page == 240:
                    new_items_this_page = 0
                    page_num += 1
                    
                elif page_num > 15:
                    print("Reached page limit. Ending scrape.")
                    browser.close()
                    parse(records)
                    return
                
                else:
                    print("No more new items found. Ending scrape.")
                    browser.close()
                    parse(records)
                    return

                # No more items inside of the items list.         
                print("No more new items found. Ending scrape.")
                parse(records)

            except Exception as e:
                print(f"Error scraping page: {e}")
                parse(records)
                
            page.close()
            
if __name__ == "__main__":
    s.create_db()
    main()


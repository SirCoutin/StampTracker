from playwright.async_api import async_playwright
import asyncio
from Data_to_scrape import configs as cfg
from bs4 import BeautifulSoup
import SQL_Insert_Data as s
import sys

class ScrapingConfig:
    def __init__(self, search_query, country_check):
        self.SEARCH_QUERY = search_query
        self.COUNTRY_CHECK = country_check
        
        self.base_url = "https://www.ebay.com/sch/i.html"
        self.URL_CHECK = set()
        self.page_num = 1
        self.semaphore = asyncio.Semaphore(3)  # Limit to 3 concurrent page scrape
        self.URL_CHECK = set()  # Track seen URLs to avoid duplicates
        self.stop_event = asyncio.Event()
        
def main():
    
    match sys.argv[1].strip().lower():
        
        case "y":
            config = ScrapingConfig(
                search_query= sys.argv[2].strip().lower(),
                country_check= sys.argv[3].strip().lower()
            )
            scraping(config)
            
        case "n":
            for config in cfg:
                asyncio.run(scraping(config))

async def scraping(config):    

    match config.COUNTRY_CHECK:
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
    
    async with async_playwright() as p:

        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            locale="en-US", 
            extra_http_headers={
                "Accept-Language": "en-US,en;q=0.9",
                "X-EBAY-C-MARKETPLACE-ID": "EBAY-US"
            }
        )
        
        url = (
            f"{config.base_url}"
            f'?_nkw="{config.SEARCH_QUERY}"'
            f"&_sacat={id_cat}"
            f"&LH_Sold=1"
            f"&LH_Complete=1"
            f"&LH_Auction=1"
            f"&_ipg=240"
            )
        
        tasks = []
        semaphore = asyncio.Semaphore(2)
        stop_event = asyncio.Event()
        lock = asyncio.Lock() 
        
        for n in range(1, config.page_num + 1):
            
            if stop_event.is_set():
                print("Stopping further page scrapes.")
                await browser.close()
                for task in tasks:
                    task.cancel()
                break
        
            url_page = url + f"&_pgn={n}"
            tasks.append(asyncio.create_task(scrape_page(context, url_page, semaphore, config, stop_event, lock)))
            print(f"Scraping page {n}...")
        
        await asyncio.gather(*tasks, return_exceptions=True)
        
        await browser.close()
            
async def scrape_page(context, url, semaphore, config, stop_event, lock):
    
    records = []
    print(f"Scraping URL: {url}")
     
    async with semaphore:
        await asyncio.sleep(5)
        try:
            page = await context.new_page()

            await page.goto(url, wait_until="commit", timeout=60000)
            await page.wait_for_timeout(8000) # Short breather for the cards to load
            
            html = await page.content()
            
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
                    
                    if cleaned_link in config.URL_CHECK:
                        async with lock: 
                            s.insert_data(records)
                            stop_event.set()
                            return
                    
                    else:
                        config.URL_CHECK.add(cleaned_link)  
                        records.append({"title": web_title, "price": web_price, "date": web_date, "url": cleaned_link})
                                
            print("No more new items found. Ending scrape.")
            async with lock:  
                s.insert_data(records)
                stop_event.set()
                config.page_num += 1
                return

        except Exception as e:
            print(f"Error scraping page: {e}")
            async with lock:  
                s.insert_data(records)
                stop_event.set()
                return
    
if __name__ == "__main__":
    s.create_db()
    main()
    

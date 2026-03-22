from playwright.sync_api import sync_playwright
import pandas as pd
import time
import random
from bs4 import BeautifulSoup

def save_to_csv(data, filename="ebay_sold_stamps.csv"):
    if not data:
        print("No data collected to save.")
        return
    # Use keys from the dict for column names
    df = pd.DataFrame(data)
    df.to_csv(filename, index=False)
    print(f"Done. Saved {len(data)} items to {filename}")

def main():    
    SEARCH_QUERY = input("Enter search query: ").strip()
    COUNTRY_CHECK = input("Filter by country (UK, Germany, France, USA): ").lower()
    
    # Mapping
    countries = {"uk": 3499, "germany": 3489, "france": 17734}
    id_cat = countries.get(COUNTRY_CHECK, 261)

    URL_CHECK = set()
    records = []
    page_num = 1

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        while page_num <= 10: # Safety limit for testing
            url = (
                f"https://www.ebay.com/sch/i.html"
                f"?_nkw={SEARCH_QUERY}&_sacat={id_cat}"
                f"&LH_Sold=1&LH_Complete=1&LH_Auction=1"
                f"&_pgn={page_num}&_ipg=240"
            )

            print(f"Scraping page {page_num}...")
            
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(3000) # Wait for content to settle
                
                soup = BeautifulSoup(page.content(), "html.parser")
                items = soup.select(".s-item__wrapper") # More reliable selector
                
                found_new_on_this_page = False

                for item in items:
                    title_el = item.select_one(".s-item__title")
                    price_el = item.select_one(".s-item__price")
                    link_el = item.select_one(".s-item__link")
                    
                    if title_el and price_el and link_el:
                        title = title_el.get_text(strip=True)
                        price = price_el.get_text(strip=True)
                        link = link_el['href'].split("?")[0]

                        if "Shop on eBay" in title: continue
                        
                        if link not in URL_CHECK:
                            URL_CHECK.add(link)
                            records.append({"Title": title, "Price": price, "URL": link})
                            found_new_on_this_page = True

                if not found_new_on_this_page:
                    print("No more new items found.")
                    break
                
                page_num += 1
                time.sleep(random.uniform(1, 3))

            except Exception as e:
                print(f"Error: {e}")
                break

        browser.close()
    
    save_to_csv(records)

if __name__ == "__main__":
    main()

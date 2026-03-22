import asyncio

class ScrapingConfig:
    def __init__(self, search_query, country_check):
        self.SEARCH_QUERY = search_query
        self.COUNTRY_CHECK = country_check
        
        self.base_url = "https://www.ebay.com/sch/i.html"
        self.URL_CHECK = set()
        self.page_num = 1

configs = [

ScrapingConfig(
    search_query="Bullseye",
    country_check="brazil"
),

ScrapingConfig(
    search_query="Oldenburg",
    country_check="germany"
)

]
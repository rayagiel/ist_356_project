"""
This file will scrape this website https://fastfoodnutrition.org/panera-bread#google_vignette


It will compile all of the nutritional data for all of the panera bread menus by each section of the menu. 

It will cache the file so it does not need to be called constantly and protects against the 
website changing

This will follow the extract, transform, and load framework

This will also compile a list of all panera bread locations across the united states
 
"""

from playwright.sync_api import Playwright, sync_playwright, expect
import pandas as pd
import os
url = "https://fastfoodnutrition.org/panera-bread/"

calorie_selector = "#nutrition_facts > table > tbody > tr:nth-child(3) > td:nth-child(2)"
fat_selector = "#nutrition_facts > table > tbody > tr:nth-child(6) > td:nth-child(2)"
fiber_selector = "#nutrition_facts > table > tbody > tr:nth-child(12) > td:nth-child(2)"
sugars_selector = "#nutrition_facts > table > tbody > tr:nth-child(13) > td:nth-child(2)"
protein_selector ="#nutrition_facts > table > tbody > tr:nth-child(14) > td:nth-child(2)"

def extract(playwright: Playwright) -> None:
    """
    This function with go through the website and extract all of the nutritional data for each menu item and save it to a csv file. 

    It will extract the category (header), the item names, and the number of calories, fat, fiber, sugars, and protein for each item.

    It will be returned to a csv file. 
    """
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context()
    page = context.new_page()
    page.goto(url)
    #
    #for heading in headings:
    items = []
    headings = page.query_selector_all("h2")
    for heading in headings:
        category = heading.inner_text().replace(" ", "_").replace("&", "").replace(",", "").lower()
        box = heading.query_selector("xpath=following-sibling::div[1]")
        if box is None:
            continue
        for a in box.query_selector_all("li.filter_target a"):
            items.append((category, a.get_attribute("href")))
    print(f"Found {len(items)} items")  

    for category, href in items:
        name = href.rstrip("/").split("/")[-1]
        path = f"data/{name}.html"
        if os.path.exists(path):
            continue

        page.goto(f"https://fastfoodnutrition.org{href}")
        page.wait_for_selector("h1")
        
        with open(path, "w", encoding="utf-8") as f:
            f.write(page.content())
#    
    print("Menu data extracted and saved to data folder.")
    return None

    
  




# def transform(playwright: Playwright, menu_file: str) -> None:
#     """
#     This function will transform the extracted data into a more usable format.
#     """
#     headings = page.query_selector_all("h2")
#         for heading in headings:
#             titles = heading.query_selector("li.filter_target").get_attribute("title")        
#             for title in titles:
#                 page.goto(f"{url}/{title}")
#                 title = title
#                 category = heading.inner_text()
#                 calories = page.query_selector(calorie_selector).inner_text()
#                 fat = page.query_selector(fat_selector).inner_text()
#                 fiber = page.query_selector(fiber_selector).inner_text()
#                 sugars = page.query_selector(sugars_selector).inner_text()
#                 protein = page.query_selector(protein_selector).inner_text()
                


# browser.close()



if __name__ == "__main__":
    with sync_playwright() as playwright:
        extract(playwright) 
        
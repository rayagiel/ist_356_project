"""
This file will scrape this website https://fastfoodnutrition.org/panera-bread#google_vignette


It will compile all of the nutritional data for all of the panera bread menus by each section of the menu. 

It will cache the file so it does not need to be called constantly and protects against the 
website changing

This will follow the extract, transform, and load framework

This will also compile a list of all panera bread locations across the united states
 
"""

from fileinput import filename
from importlib.resources import files

from playwright.sync_api import Playwright, sync_playwright, expect
import pandas as pd
import os
url = "https://fastfoodnutrition.org/panera-bread/"

calorie_selector = "#nutrition_facts > table > tbody > tr:nth-child(3) > td:nth-child(2)"
fat_selector = "#nutrition_facts > table > tbody > tr:nth-child(6) > td:nth-child(2)"
fiber_selector = "#nutrition_facts > table > tbody > tr:nth-child(12) > td:nth-child(2)"
sugars_selector = "#nutrition_facts > table > tbody > tr:nth-child(13) > td:nth-child(2)"
protein_selector ="#nutrition_facts > table > tbody > tr:nth-child(14) > td:nth-child(2)"

def extract(playwright: Playwright) -> list[str]:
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
    result = []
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
        result.append(path)
        if os.path.exists(path):
            continue

        page.goto(f"https://fastfoodnutrition.org{href}")
        page.wait_for_selector("h1")
        
        with open(path, "w", encoding="utf-8") as f:
            f.write(page.content())
#    
    print("Menu data extracted and saved to data folder.")
    return result


def transform(playwright: Playwright, menu_file: list[str]) -> list[dict]:
    """
    This function will transform the extracted data from 207 html files into list of dictionaries with a dictionary for each item on the menu.
    """
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(java_script_enabled=False)
    page = context.new_page()
    result = []
    for path in menu_file:
        with open(path, "r") as f:
            html = f.read()
        page.set_content(html, wait_until="domcontentloaded")
        
        # parse the HTML and extract the menu information       
        item = path.split("/")[-1].replace(".html", "")
        calories = page.get_by_title("Calories in a").first.all_inner_texts()
        fat = page.get_by_title("Amount of fat ").first.all_inner_texts()
        fiber = page.get_by_title("Amount of fiber").first.all_inner_texts()
        sugars = page.get_by_title("Amount of sugar ").first.all_inner_texts()
        protein = page.get_by_title("Amount of protein ").first.all_inner_texts()

        # store in a dictionary
        row = {
            "item": item,
            "calories": calories,
            "fat": fat,
            "fiber": fiber,
            "sugars": sugars,
            "protein": protein
        }
        # add the dictionary to the result list
        result.append(row)
    browser.close()
    return result

def load(data:list[dict], filename:str="panera_menu.csv"):
    """
    This function will load the transformed data into a csv file. This will save the data to a csv file in the data folder. 
    If the file already exists, it will be overwritten.
    """
    os.makedirs("data", exist_ok=True)  # creates data/ if missing
    path = os.path.join("data", filename)
    df = pd.DataFrame(data)
    df.to_csv(path, index=False)
    print(f"Data loaded to {path}")



if __name__ == "__main__":
    with sync_playwright() as playwright:
        items = extract(playwright) 
        rows = transform(playwright, items)
        load(rows, "panera_menu.csv")
        print(rows[1])
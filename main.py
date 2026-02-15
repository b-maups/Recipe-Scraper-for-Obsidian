from recipe_scrapers import scrape_me
import time
import sys

def safe_get(scraper, method_name):
    try:
        method = getattr(scraper, method_name)  # Get the method by its name
        return method()  # Call the method
    except Exception: #SchemaOrgException:
        return None

def get_listed_data(item, file):
    if isinstance(item, list):
        for nested_item in item:
            file.write(("- " + str(nested_item) + "\n").encode("utf-8"))
    elif isinstance(item, dict):
        for nested_key, nested_value in item.items():
            file.write(f"- {nested_key}: {nested_value}\n".encode("utf-8"))
    else:
        file.write(f"- {str(item)}\n".encode("utf-8"))

def get_listed_tag_data(item, file):
    if isinstance(item, list):
        for nested_item in item:
            file.write(("- #" + str(nested_item) + "\n").encode("utf-8"))
    elif isinstance(item, dict):
        for nested_key, nested_value in item.items():
            file.write(f"- #{nested_key}: {nested_value}\n".encode("utf-8"))
    else:
        file.write(f"- #{str(item)}\n".encode("utf-8"))

def get_listed_numbered_data(item, file):
    if isinstance(item, list):
        for i, nested_item in enumerate(item, start=1):  # enumerate with start=1
            file.write(f"{i}. {str(nested_item)}\n".encode("utf-8"))
    elif isinstance(item, dict):
        for i, (nested_key, nested_value) in enumerate(item.items(), start=1):
            file.write(f"{i}. {nested_key}: {nested_value}\n".encode("utf-8"))
    else:
        file.write(f"1. {str(item)}\n".encode("utf-8"))

if __name__ == "__main__":
    
    #get url and filepath
    url = str(input("Enter Recipe URL: "))
    #Edit dest_base before using
    dest_base = "!Put your standard base URL here!"
    yes_no = None
    while yes_no == None:
        yes_no = str(input(f"Your current base URL is: {dest_base}.\nKeep this filepath? (Y/N): "))
        yes_no = yes_no.strip().lower()  # Clean input and convert to lowercase
        
        if yes_no not in ["y", "yes", "n", "no"]:
            print("Please enter 'y' or 'n'.")
            yes_no = None
    if yes_no in ["n", "no"]:  # Fixed condition
        dest_base = str(input("Please enter new filepath (ending in a '/'): "))

    #try to scrape url
    try:
        scraper = scrape_me(url)
    except Exception as e:
        print(f"Error scraping URL: {e}")
        sys.exit(-1)


    #collect what is possible from scraped data
    title = safe_get(scraper, 'title')
    image = safe_get(scraper, 'image')
    author = safe_get(scraper, 'author')
    author = author.replace(" ", "_") #for Obsidian keyword capabilities
    total_time = safe_get(scraper, 'total_time')
    description = safe_get(scraper, 'description')
    #    instructions = scraper.instructions()
    ingredients = safe_get(scraper, 'ingredients')
    instructions_list = safe_get(scraper, 'instructions_list')
    nutrition = safe_get(scraper, 'nutrients')
    category = safe_get(scraper, 'category')
    keywords = safe_get(scraper, 'keywords')

    #create new file in directory and save in Obsidian markdown format.
    current_time = str(int(time.time()))
    filename = dest_base + title + "_" + current_time + ".md"
    with open(filename, "wb") as file:
        #main data
#        file.write(f"# {title}\n".encode("utf-8"))
        if image != None:
            file.write(f"![]({image})".encode("utf-8"))
        if author != None:
            file.write(f"By: #{author}\n".encode("utf-8"))
        file.write(f"From: {url}\n".encode("utf-8"))
        #file.write(f"Total Time: {total_time}\n".encode("utf-8"))
        if description != None:
            file.write(f"## Description\n{description}\n".encode("utf-8"))
        if ingredients != None:
            file.write(f"## Ingredients\n".encode("utf-8"))
            get_listed_data(ingredients, file)
        if instructions_list != None:
            file.write(f"## Instructions\n".encode("utf-8"))
            get_listed_numbered_data(instructions_list, file)
        if nutrition != None:
            file.write(f"## Nutrition\n".encode("utf-8"))
            get_listed_data(nutrition, file)
        file.write(f"## Tags\n".encode("utf-8"))
        if category != None:
            get_listed_tag_data(category, file)
        if keywords != None:
            get_listed_tag_data(keywords, file)
        file.write(f"## Notes: ".encode("utf-8"))

    file.close()

#!/usr/bin/env python3
import csv
import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

# ---------- Browser Setup ----------
options = Options()
options.binary_location = "/usr/bin/chromium"
options.add_argument("--headless")
options.add_argument("--no-sandbox")

driver = webdriver.Chrome(service=Service("/usr/local/bin/chromedriver"), options=options)

# ---------- Step 1: Get target URL ----------
url = input("Enter the full event participants page URL: ").strip()
print(f"Loading {url} ...")
driver.get(url)
time.sleep(2)

# ---------- Step 2: Parse HTML ----------
soup = BeautifulSoup(driver.page_source, "html.parser")
cards = soup.select(".card")
if not cards:
    print("❌ No cards found (.card selector). Check the target page.")
    driver.quit()
    exit(1)

print(f"\n✅ Found {len(cards)} participant cards.\n")

# ---------- Step 3: List all participants ----------
names = []
for i, card in enumerate(cards, 1):
    name = card.find("h3")
    names.append(name.get_text(strip=True) if name else f"Participant {i}")
    print(f"{i}. {names[-1]}")

# ---------- Step 4: Prompt which participants to include ----------
selection = input("\nEnter participant numbers to include (comma separated, or 'all'): ").strip()
if selection.lower() == "all":
    selected_indexes = range(1, len(cards) + 1)
else:
    selected_indexes = [int(x.strip()) for x in selection.split(",") if x.strip().isdigit()]

selected_cards = [cards[i - 1] for i in selected_indexes if 1 <= i <= len(cards)]
print(f"Selected {len(selected_cards)} participants.\n")

# ---------- Step 5: Discover available fields ----------
sample = selected_cards[0]
detected_fields = []

if sample.find("h3"):
    detected_fields.append("Name")

for p in sample.find_all("p"):
    if ":" in p.text:
        key = p.text.split(":")[0].strip()
        if key not in detected_fields:
            detected_fields.append(key)

print("Detected available fields:")
for i, field in enumerate(detected_fields, 1):
    print(f"{i}. {field}")

# ---------- Step 6: Prompt user for which fields to include ----------
selected_fields = []
while True:
    choice = input("\nEnter field number to include (press Enter to finish): ").strip()
    if not choice:
        break
    if choice.isdigit() and 1 <= int(choice) <= len(detected_fields):
        field = detected_fields[int(choice) - 1]
        if field not in selected_fields:
            selected_fields.append(field)
            print(f"Added: {field}")
    else:
        print("Invalid choice.")

if not selected_fields:
    print("No fields selected. Exiting.")
    driver.quit()
    exit(0)

# ---------- Step 7: Extract Data ----------
rows = []
for card in selected_cards:
    data = {}
    if "Name" in selected_fields and card.find("h3"):
        data["Name"] = card.find("h3").get_text(strip=True)
    for p in card.find_all("p"):
        if ":" in p.text:
            key, val = [x.strip() for x in p.text.split(":", 1)]
            if key in selected_fields:
                data[key] = val
    rows.append(data)

# ---------- Step 8: Write to CSV ----------
output_file = "participants_selected.csv"
with open(output_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=selected_fields)
    writer.writeheader()
    writer.writerows(rows)

driver.quit()
print(f"\n✅ Extraction complete: {output_file}")

import os
import requests
import re
from collections import Counter
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from deep_translator import GoogleTranslator

def run_browserstack_assignment():
    driver = webdriver.Chrome()
    wait = WebDriverWait(driver, 15)

    try:
        print("Opening El País Opinion Section...")
        driver.get("https://elpais.com/opinion/")

        try:
            accept_btn = wait.until(
                EC.element_to_be_clickable(
                    (By.ID, "didomi-notice-agree-button"))
            )
            accept_btn.click()
        except Exception:
            print("No cookie consent popup found, continuing...")

        page_lang = driver.find_element(
            By.TAG_NAME, "html").get_attribute("lang")
        if page_lang and page_lang.startswith("es"):
            print(f"Confirmed: Page language is Spanish (lang='{page_lang}')")
        else:
            print(f"Warning: Page language attribute is '{page_lang}', expected 'es'")

        driver.execute_script("window.scrollTo(0, 1000);")

        articles = wait.until(
            EC.presence_of_all_elements_located((By.TAG_NAME, "article"))
        )[:5]

        if not os.path.exists("images"):
            os.makedirs("images")

        scraped_data = []

        for i, article in enumerate(articles):
            title_tag = article.find_element(By.TAG_NAME, "h2")
            spanish_title = title_tag.text

            try:
                content_text = article.find_element(By.TAG_NAME, "p").text
            except Exception:
                content_text = "No content description found."

            try:
                img_tag = article.find_element(By.TAG_NAME, "img")
                img_url = img_tag.get_attribute("src")

                if img_url and img_url.startswith("http"):
                    img_data = requests.get(img_url).content
                    filename = f"images/article_{i + 1}.jpg"
                    with open(filename, "wb") as f:
                        f.write(img_data)
                    print(f"Image saved: {filename}")
            except Exception:
                print(f"No image found for article {i + 1}")

            scraped_data.append(
                {"title": spanish_title, "content": content_text})

        print("\n--- ARTICLE DATA & TRANSLATIONS ---\n")
        translator = GoogleTranslator(source="es", target="en")
        translated_headers = []

        for idx, data in enumerate(scraped_data, 1):
            eng_title = translator.translate(data["title"])
            translated_headers.append(eng_title)
            print(f"Article {idx}:")
            print(f"  SPANISH TITLE : {data['title']}")
            print(f"  ENGLISH TITLE : {eng_title}")
            print(f"  CONTENT (ES)  : {data['content']}\n")

        combined_text = " ".join(translated_headers).lower()
        words = re.findall(r"\b[a-z]+\b", combined_text)

        stop_words = {
            "the", "a", "an", "of", "in", "and", "is", "to",
            "for", "on", "with", "at", "by", "it", "its", "that",
            "this", "are", "was", "be", "has", "not", "or", "but",
        }
        filtered_words = [w for w in words if w not in stop_words]

        counts = Counter(filtered_words)

        print("--- REPEATED WORDS ANALYSIS (Count > 2) ---")
        found = False
        for word, count in counts.most_common():
            if count > 2:
                print(f"  '{word}': {count} times")
                found = True
        if not found:
            print("  No words were repeated more than twice in these headers.")

        try:
            driver.execute_script(
                'browserstack_executor: {"action": "setSessionStatus", '
                '"arguments": {"status":"passed","reason":"Scraping and analysis completed successfully"}}'
            )
        except Exception:
            pass

    except Exception as e:
        print(f"An error occurred: {e}")
        try:
            driver.execute_script(
                'browserstack_executor: {"action": "setSessionStatus", '
                f'"arguments": {{"status":"failed","reason":"{str(e)[:200]}"}}}}'
            )
        except Exception:
            pass

    finally:
        driver.quit()

if __name__ == "__main__":
    run_browserstack_assignment()
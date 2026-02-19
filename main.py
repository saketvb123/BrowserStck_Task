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
            accept_btn = wait.until(EC.element_to_be_clickable((By.ID, "didomi-notice-agree-button")))
            accept_btn.click()
        except Exception:
            pass

        driver.execute_script("window.scrollTo(0, 1000);")
        
        articles = wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "article")))[:5]
        
        if not os.path.exists('images'):
            os.makedirs('images')

        scraped_data = []

        for i, article in enumerate(articles):
            title_tag = article.find_element(By.TAG_NAME, "h2")
            spanish_title = title_tag.text
            
            try:
                content_text = article.find_element(By.TAG_NAME, "p").text
            except:
                content_text = "No content description found."

            try:
                img_tag = article.find_element(By.TAG_NAME, "img")
                img_url = img_tag.get_attribute("src")
                
                if img_url and "http" in img_url:
                    img_data = requests.get(img_url).content
                    filename = f"images/article_{i+1}.jpg"
                    with open(filename, 'wb') as f:
                        f.write(img_data)
            except:
                pass

            scraped_data.append({"title": spanish_title, "content": content_text})

        print("\n--- ARTICLE DATA & TRANSLATIONS ---")
        translator = GoogleTranslator(source='es', target='en')
        translated_headers = []

        for data in scraped_data:
            eng_title = translator.translate(data['title'])
            translated_headers.append(eng_title)
            print(f"SPANISH TITLE: {data['title']}")
            print(f"ENGLISH TITLE: {eng_title}")
            print(f"CONTENT (ES): {data['content']}\n")

        combined_text = " ".join(translated_headers).lower()
        words = re.findall(r'\b\w+\b', combined_text) 
        
        stop_words = {'the', 'a', 'an', 'of', 'in', 'and', 'is', 'to', 'for', 'on', 'with', 'at', 'by'}
        filtered_words = [w for w in words if w not in stop_words]
        
        counts = Counter(filtered_words)
        
        print("--- REPEATED WORDS ANALYSIS (Count > 2) ---")
        found = False
        for word, count in counts.items():
            if count > 2:
                print(f"'{word}': repeated {count} times")
                found = True
        
        if not found:
            print("No words were repeated more than twice in these specific headers.")

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        driver.quit()

if __name__ == "__main__":
    run_browserstack_assignment()
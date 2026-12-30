from playwright.sync_api import sync_playwright 
# Playwright ko import kiya. sync ka matlab hai ki code ek-ek line karke, order mein chalega.
with sync_playwright() as p:
    # Playwright start kiya aur use p naam diya. with block khatam hote hi ye apne aap band ho jata hai.
    browser = p.chromium.launch(headless=False) #if here we write true then browser dooesnot open it and work in background
    page = browser.new_page()
    page.goto("https://books.toscrape.com")

    print("Title:", page.title())
    print("Links:", page.locator("a").count())
    print("Buttons:", page.locator("button").count())
    print("Images:", page.locator("img").count())

    page.screenshot(path="home.png")
    browser.close()
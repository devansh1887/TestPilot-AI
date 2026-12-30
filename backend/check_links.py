import json
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright

URL = "https://books.toscrape.com"


def check(page, urls, kind):
    results = []
    for url in urls:
        try:
            status = page.request.get(url, timeout=10000).status
        except Exception:
            status = "ERROR"

        passed = status != "ERROR" and status < 400
        result = "PASS" if passed else "FAIL"
        results.append({"type": kind, "url": url, "status": status, "result": result})
        print(result, status, url)
    return results


def collect(page, tag, attr):
    urls = set()
    for element in page.locator(tag).all():
        value = element.get_attribute(attr)
        if value:
            urls.add(urljoin(page.url, value))
    return urls


with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(URL)

    results = check(page, collect(page, "a", "href"), "link")
    results += check(page, collect(page, "img", "src"), "image")

    failed = sum(1 for r in results if r["result"] == "FAIL")
    report = {
        "website": URL,
        "total": len(results),
        "passed": len(results) - failed,
        "failed": failed,
        "results": results,
    }

    with open("report.json", "w") as f:
        json.dump(report, f, indent=2)

    print("Total:", report["total"], "Failed:", failed)
    browser.close()
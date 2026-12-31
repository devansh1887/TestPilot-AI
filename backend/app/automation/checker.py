import ipaddress
import socket
from urllib.parse import urljoin, urlparse
from playwright.sync_api import sync_playwright


def is_safe(url):
    parts = urlparse(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return False
    try:
        infos = socket.getaddrinfo(parts.hostname, None)
    except OSError:
        return False
    return all(ipaddress.ip_address(i[4][0]).is_global for i in infos)


def scan(url):
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(url)

        title = page.title().strip()
        results.append({"type": "title", "url": url, "status": title or "MISSING","result": "PASS" if title else "FAIL"})
        page.screenshot(path="home.png")
        
        for tag, attr, kind in [("a", "href", "link"), ("img", "src", "image")]:
            found = set()
            for element in page.locator(tag).all():
                value = element.get_attribute(attr)
                if value:
                    found.add(urljoin(page.url, value))

            for link in found:
                if not is_safe(link):
                    continue
                try:
                    status = page.request.get(link, timeout=10000).status
                except Exception:
                    status = "ERROR"
                passed = status != "ERROR" and status < 400
                results.append({"type": kind, "url": link, "status": status,
                                "result": "PASS" if passed else "FAIL"})
        browser.close()

    failed = sum(r["result"] == "FAIL" for r in results)
    return {"website": url, "total": len(results),
            "passed": len(results) - failed, "failed": failed, "results": results}
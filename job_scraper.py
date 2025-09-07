import asyncio
from playwright.async_api import (
    async_playwright,
    TimeoutError as PlaywrightTimeoutError,
)
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urljoin, urlparse
import logging
from rich.console import Console

# -----------------------------
# CONFIGURATION
# -----------------------------
websites = [
    "https://remoteintech.company",
    "https://clutch.co/directory/android-application-developers",
]

role_keywords = {
    "Android Engineer": ["android engineer", "software engineer"],
    "Android Developer": ["android developer"],
}

vacancy_keywords = ["jobs", "careers"]

CONCURRENCY = 3
sem = asyncio.Semaphore(CONCURRENCY)

visited_urls = set()
request_stats = {"total": 0, "success": 0, "failed": 0}
all_results = []

console = Console()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)


# -----------------------------
# HELPERS
# -----------------------------
async def fetch_page(context, url, retries=1, wait_for_selector=None):
    async with sem:
        if url in visited_urls:
            return None
        visited_urls.add(url)
        request_stats["total"] += 1

        for attempt in range(retries):
            try:
                page = await context.new_page()
                await page.goto(url, timeout=20000, wait_until="domcontentloaded")

                if wait_for_selector:
                    try:
                        await page.wait_for_selector(wait_for_selector, timeout=30000)
                    except PlaywrightTimeoutError:
                        logging.warning(
                            f"Selector '{wait_for_selector}' not found in {url}"
                        )

                content = await page.content()
                await page.close()

                # Log snippet for debugging
                logging.info(f"Fetched HTML snippet from {url}:\n{content[:1000]}...\n")

                request_stats["success"] += 1
                return content
            except Exception as e:
                logging.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                request_stats["failed"] += 1
                await asyncio.sleep(2)

        logging.error(f"All attempts failed for {url}")
        return None


# -----------------------------
# PARSING FUNCTIONS
# -----------------------------
async def parse_companies_remoteintech(context, url):
    html = await fetch_page(context, url)
    if not html:
        return []
    soup = BeautifulSoup(html, "html.parser")
    links = [
        a["href"] for a in soup.find_all("a", href=True) if a["href"].startswith("http")
    ]
    return list(set(links))


async def parse_clutch_company_page(context, company_url):
    try:
        page = await context.new_page()
        await page.goto(company_url, timeout=60000, wait_until="domcontentloaded")
        button = await page.query_selector(
            "a[data-node='website_link'], a[href^='http']"
        )
        site_url = await button.get_attribute("href") if button else None
        await page.close()
        return site_url
    except Exception as e:
        logging.warning(f"Failed to extract website from {company_url}: {e}")
        return None


async def parse_companies_clutch(context, url, max_pages=3):
    companies = []
    for page_num in range(1, max_pages + 1):
        paged_url = f"{url}?page={page_num}"
        html = await fetch_page(context, paged_url)
        if not html:
            break

        soup = BeautifulSoup(html, "html.parser")
        company_cards = soup.select(".provider-info a[href^='/profile/']")
        if not company_cards:
            break

        raw_company_links = [
            urljoin("https://clutch.co", a["href"]) for a in company_cards
        ]
        tasks = [parse_clutch_company_page(context, c) for c in raw_company_links]
        websites_list = await asyncio.gather(*tasks)
        websites_list = [w for w in websites_list if w]
        companies.extend(websites_list)

        logging.info(f"Clutch page {page_num}: {len(websites_list)} websites found")

    return companies


# -----------------------------
# JOB PAGE CHECKING
# -----------------------------
async def find_job_pages(context, base_url):
    parsed = urlparse(base_url)
    base_root = f"{parsed.scheme}://{parsed.netloc}"

    candidates = [
        urljoin(base_root, f"/{kw.replace(' ', '-').lower()}")
        for kw in vacancy_keywords
    ]
    candidates.append(base_url)

    valid_pages = []
    for u in candidates:
        content = await fetch_page(context, u)
        if content:
            valid_pages.append(u)
    return valid_pages


async def detect_roles(context, urls, company):
    results = []
    for url in urls:
        html = await fetch_page(context, url)
        if not html:
            continue
        text = html.lower()
        for role_group, keywords in role_keywords.items():
            if any(k in text for k in keywords):
                logging.info(f"Found role '{role_group}' at {url}")
                results.append({"Role": role_group, "Company": company, "URL": url})
    return results


# -----------------------------
# SCRAPE SINGLE WEBSITE
# -----------------------------
async def scrape_website(context, website):
    console.log(f"[bold green]Processing {website}...")
    if "remoteintech" in website:
        companies = await parse_companies_remoteintech(context, website)
    elif "clutch.co" in website:
        companies = await parse_companies_clutch(context, website)
    else:
        companies = [website]

    console.log(f"[blue]{len(companies)} company websites extracted from {website}")

    website_results = []
    for company in companies:
        console.log(f"[yellow]Checking company: {company}")
        job_pages = await find_job_pages(context, company)
        roles = await detect_roles(context, job_pages, company)
        website_results.extend(roles)
        all_results.extend(roles)
        console.log(f"[green]Found {len(roles)} roles at {company}")

    return website_results


# -----------------------------
# MAIN
# -----------------------------
async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()

        try:
            tasks = [scrape_website(context, site) for site in websites]
            results_nested = await asyncio.gather(*tasks, return_exceptions=True)
        finally:
            await context.close()
            await browser.close()

        final_results = []
        for r in results_nested:
            if isinstance(r, list):
                final_results.extend(r)

        logging.info(f"Total requests: {request_stats['total']}")
        logging.info(
            f"Successful: {request_stats['success']}, Failed: {request_stats['failed']}"
        )
        logging.info(f"Total roles found: {len(final_results)}")

        if final_results:
            df = pd.DataFrame(final_results)[["Role", "Company", "URL"]]
            df.to_excel("android_roles.xlsx", index=False)
            console.log("[bold green]Results written to android_roles.xlsx")


if __name__ == "__main__":
    asyncio.run(main())

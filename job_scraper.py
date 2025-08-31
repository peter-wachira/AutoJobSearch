import asyncio
import aiohttp
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urljoin, urlparse
import logging
from tqdm.asyncio import tqdm_asyncio

# -----------------------------
# CONFIGURATION
# -----------------------------
websites = [
    "https://remoteintech.company",
    "https://clutch.co/directory/android-application-developers",
]

role_keywords = {
    "Android Engineer": [
        "android engineer",
        "android software engineer",
        "android specialist",
        "android programmer",
        "android architect",
        "android mobile engineer",
    ],
    "Android Developer": [
        "android developer",
        "android application developer",
        "native android developer",
        "app developer (android)",
    ],
    "Mobile Engineer": [
        "mobile engineer",
        "mobile developer",
        "mobile software developer",
        "mobile applications engineer",
        "mobile platform engineer",
        "mobile app engineer",
        "mobile app developer",
        "mobile systems engineer",
        "kotlin developer",
    ],
}

vacancy_keywords = [
    "jobs",
    "careers",
    "open roles",
    "opportunities",
    "join us",
    "we're hiring",
    "work with us",
    "be part of the team",
    "current openings",
    "join our team",
    "now hiring",
    "vacancies",
    "career opportunities",
    "open positions",
    "hiring",
    "team & careers",
    "work at",
    "life at",
    "talent hub",
    "find your role",
    "start your journey",
    "grow with us",
]

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()],
)

visited_urls = set()


# -----------------------------
# HELPER FUNCTIONS
# -----------------------------
async def fetch(session, url):
    if url in visited_urls:
        return None
    visited_urls.add(url)
    try:
        async with session.get(url, timeout=15) as response:
            if response.status == 200:
                return await response.text()
            else:
                logging.warning(f"Failed to fetch {url}: HTTP {response.status}")
    except Exception as e:
        logging.warning(f"Failed to fetch {url}: {e}")
    return None


async def parse_companies_remoteintech(session, url):
    html = await fetch(session, url)
    if not html:
        return []
    soup = BeautifulSoup(html, "html.parser")
    links = [
        a["href"] for a in soup.find_all("a", href=True) if a["href"].startswith("http")
    ]
    return list(set(links))


async def parse_companies_clutch(session, url):
    companies = []
    page = 1
    while True:
        paged_url = f"{url}?page={page}"
        html = await fetch(session, paged_url)
        if not html:
            break
        soup = BeautifulSoup(html, "html.parser")
        company_cards = soup.select(".directory-list .provider-info a")
        if not company_cards:
            break
        for a in company_cards:
            href = a["href"]
            if href.startswith("/"):
                href = urljoin("https://clutch.co", href)
            companies.append(href)
        logging.info(f"Clutch page {page}: {len(company_cards)} companies found")
        page += 1
    return companies


async def find_job_pages(session, base_url):
    candidates = []
    parsed = urlparse(base_url)
    base_root = f"{parsed.scheme}://{parsed.netloc}"
    for keyword in vacancy_keywords:
        candidates.append(urljoin(base_root, f"/{keyword.replace(' ', '-').lower()}"))
    candidates.append(base_url)  # fallback
    valid_pages = []
    for url in candidates:
        html = await fetch(session, url)
        if html:
            valid_pages.append(url)
    return valid_pages


async def detect_roles(session, urls):
    results = []
    for url in tqdm_asyncio(urls, desc="Detecting roles", unit="page"):
        html = await fetch(session, url)
        if not html:
            continue
        text = html.lower()
        for role_group, keywords in role_keywords.items():
            if any(k in text for k in keywords):
                logging.info(f"Found role '{role_group}' at {url}")
                results.append({"Role": role_group, "URL": url})
    return results


async def scrape_website(session, website):
    logging.info(f"Scraping {website}...")

    if "remoteintech" in website:
        companies = await parse_companies_remoteintech(session, website)
    elif "clutch.co" in website:
        companies = await parse_companies_clutch(session, website)
    else:
        companies = [website]

    logging.info(f"{len(companies)} companies found at {website}")
    all_results = []

    for company in tqdm_asyncio(companies, desc="Processing companies", unit="company"):
        job_pages = await find_job_pages(session, company)
        roles = await detect_roles(session, job_pages)
        for r in roles:
            r["Company"] = company
        all_results.extend(roles)

    return all_results


# -----------------------------
# MAIN LOGIC
# -----------------------------
async def main():
    async with aiohttp.ClientSession() as session:
        tasks = [scrape_website(session, site) for site in websites]
        results_nested = await asyncio.gather(*tasks)

    all_results = [item for sublist in results_nested for item in sublist]

    if not all_results:
        logging.info("No Android roles found!")
        return

    df = pd.DataFrame(all_results)
    df = df[["Role", "Company", "URL"]]
    df.to_excel("android_roles.xlsx", index=False)
    logging.info(
        f"Scraping complete! {len(all_results)} roles found. Check 'android_roles.xlsx'"
    )


# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    asyncio.run(main())

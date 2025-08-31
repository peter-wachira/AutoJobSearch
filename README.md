# AutoJobSearch - Automated Android Job Scraper

**AutoJobSearch** is a Python-based web scraping tool designed to automatically search for remote Android engineering job opportunities across multiple websites. The project leverages **Playwright** to handle dynamic content, lazy-loaded pages, infinite scrolls, and "Load More" buttons, ensuring that no job listing is missed. The results are exported into a structured Excel sheet, grouped by role type.

---

## 🔹 Features

- **Multi-site scraping:** Currently supports [Remote in Tech](https://remoteintech.company) and [Clutch.co Android developers directory](https://clutch.co/directory/android-application-developers).  
- **JavaScript rendering:** Handles dynamic content using Playwright.  
- **Infinite scroll & "Load More":** Automatically scrolls and clicks buttons to fetch all listings.  
- **Targeted keyword search:** Detects a wide range of Android and mobile engineering roles.  
- **Automated vacancy detection:** Searches for pages like Jobs, Careers, Open Roles, and more.  
- **Structured Excel output:** Groups results by role type (e.g., Android Engineer, Android Developer, Mobile Engineer).  
- **Real-time logging:** Shows progress, including pages visited, roles detected, and companies found.  

---

## 🔹 Role Groups

- **Android Engineer**
  - Android Engineer, Android Software Engineer, Android Specialist, Android Programmer, Android Architect, Android Mobile Engineer
- **Android Developer**
  - Android Developer, Android Application Developer, Native Android Developer, App Developer (Android)
- **Mobile Engineer**
  - Mobile Engineer, Mobile Developer, Mobile Software Developer, Mobile Applications Engineer, Mobile Platform Engineer, Mobile App Engineer, Mobile App Developer, Mobile Systems Engineer, Kotlin Developer

---

## 🔹 Vacancy Keywords Used

Includes (but not limited to):

- Jobs, Careers, Open Roles, Opportunities, Join Us, We’re Hiring, Work With Us, Be Part of the Team, Current Openings, Join Our Team, Now Hiring, Vacancies, Career Opportunities, Open Positions, Hiring, Team & Careers, Work at [Company Name], Life at [Company Name], Talent Hub, Find Your Role, Start Your Journey, Grow With Us

---

## 🔹 Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/AutoJobSearch.git
cd AutoJobSearch
```

### 2. Create a Virtual Environment (Recommended)

```bash
python3 -m venv venv

# macOS/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt

# Or install manually:
pip install playwright pandas openpyxl
playwright install
```

> **Note:** `playwright install` will download Chromium/Firefox/WebKit browsers necessary for scraping dynamic content.

---

## 🔹 Running the Scraper

```bash
python android_job_scraper_ultra.py
```

- Terminal will display real-time logging of pages visited, companies found, and roles detected.  
- Output Excel file: **android_roles_ultra.xlsx** will be generated in the project root, grouped by role and company.  

---

## 🔹 Extending to Other Websites

- To add new websites, extend the `websites` list in the script.  
- If a website requires custom handling (pagination, lazy-loading, AJAX), add a corresponding helper function similar to `get_companies_clutch()` or `get_companies_remoteintech()`.  

---

## 🔹 Future Improvements

- **Accept dynamic input:** Allow users to specify:  
  - Role keywords  
  - Vacancy page keywords  
  - Target websites  
- **User Interface (UI):** Integrate a simple GUI for easier operation without editing scripts.  
- **Additional roles:** Extend to all types of developer positions beyond Android.  
- **Automated filtering:** Detect relevant listings directly from job titles to avoid irrelevant pages.  
- **Cloud execution:** Run scraping jobs on a schedule and automatically export updated Excel files.  

---

## 🔹 Logging & Debugging

- Logging is enabled via Python’s `logging` module.  
- Check the console output for progress and errors.  
- Failed pages will be skipped but logged for later review.  

---

## 🔹 Requirements

- Python 3.9+  
- Playwright (`pip install playwright`)  
- Pandas (`pip install pandas`)  
- OpenPyXL (`pip install openpyxl`)  

---

## 🔹 Disclaimer

This project is for educational and personal job-search automation purposes.  
Please ensure that scraping activities comply with the terms of service of the target websites.  

---

## 🔹 License

MIT License  

Developed by **Peter Wachira**  

> Future enhancements will make this a full-featured automated job scraping platform with dynamic role targeting and an interactive UI.

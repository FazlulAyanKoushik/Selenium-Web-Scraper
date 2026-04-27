# MenuMapper AI

A full-stack, dockerized application that automatically scrapes restaurant menus from Google Maps. It features a modern React frontend dashboard and a robust FastAPI backend powered by Selenium and `selenium-stealth` to bypass bot protections.

## 🚀 Quick Start

The entire application is containerized. You only need Docker installed on your machine.

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running.

### 1. Run the Application

Open your terminal in the root directory of the project and run:

```bash
docker compose up --build
```

This command will:
1. Start a PostgreSQL database container.
2. Build and start the Python FastAPI backend (installing Chrome, `uv`, and all dependencies).
3. Build and start the Vite/React frontend.

### 2. Access the Dashboard

Once all containers are running successfully, open your browser and navigate to:
- **Frontend Dashboard**: [http://localhost:5173](http://localhost:5173)
- **Backend API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 🛠 The Development Journey & Captcha Bypass

Building a reliable scraper for Google Maps in a containerized environment presented several unique challenges, particularly around Google's aggressive anti-bot measures and environment stability.

### 1. The Bot Detection Challenge
Google Maps uses sophisticated fingerprinting to detect automated browsers. Initially, we faced "SessionNotCreated" errors and native C++ crashes when running Chrome in Docker. This was caused by `undetected-chromedriver`'s patching logic being incompatible with restricted container environments.

### 2. Surpassing Captchas & Detection
To bypass captchas and avoid being flagged as a bot, our system implements several **Stealth** layers:

*   **Selenium-Stealth Integration**: We utilize the `selenium-stealth` library to patch the browser's internal properties. This hides the `navigator.webdriver` flag, mimics realistic WebGL vendors (like Intel Iris), and spoofs a standard `Win32` platform. This makes the headless browser indistinguishable from a real user's browser.
*   **Direct URL Navigation**: Instead of clicking the search box and typing (which is a high-risk activity for bot detection), we dynamically construct search URLs (e.g., `/maps/search/restaurant+name`). This minimizes suspicious interactions.
*   **Headless=New Engine**: We use the modern Chrome `headless=new` engine, which is a full browser implementation that is much harder for Google to detect compared to the old legacy headless mode.
*   **Resource Management**: We increased the Docker shared memory (`shm_size: 2gb`) to prevent the browser from crashing while rendering complex map interfaces.

### 3. Data Extraction Strategy
Google Maps uses obfuscated CSS classes. We bypass this by injecting a **Custom JavaScript Extraction Engine** that identifies section headers, item names, and prices based on structural hierarchies and visual patterns rather than brittle class names. It also implements auto-scrolling to ensure all lazy-loaded menu items are captured.

---

## 🛠 Tech Stack

### Frontend
- **React 18** (with Vite)
- **Tailwind CSS** (for styling)
- **Lucide React** (for beautiful iconography)

### Backend
- **FastAPI** (High-performance API framework)
- **uv** (Lightning-fast Python package manager)
- **Selenium** & **selenium-stealth** (Headless browser automation with bot bypass)
- **SQLAlchemy** (ORM for database interactions)

### Infrastructure
- **Docker & Docker Compose**
- **PostgreSQL 15**

---

## ⚙️ How it Works

1. **Submit a Request**: You enter a restaurant name or a direct Google Maps URL into the frontend dashboard.
2. **Job Creation**: The frontend sends a POST request to the backend `/api/scrape` endpoint. The backend creates a "pending" job and returns the job ID.
3. **Background Processing**: FastAPI kicks off a background task that launches a headless Chrome instance.
4. **Scraping**: The browser navigates to Google Maps search (forcing English language with `hl=en`), auto-scrolls the menu pane to lazy-load all items, and extracts the structured data.
5. **Real-time Updates**: The frontend polls for updates and displays the menu in a premium, structured layout with sections and price cards.

import requests
from bs4 import BeautifulSoup
import time
import json

BASE = "https://calnewport.com/blog"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"
}

# ---------------------------
# 1. GET BLOG PAGES (1–3)
# ---------------------------
def get_blog_pages():
    pages = [BASE]

    for i in range(1, 6):  # page 2 and 3 only
        pages.append(f"{BASE}/page/{i}/")

    return pages


# ---------------------------
# 2. EXTRACT POST LINKS
# ---------------------------
def extract_links(page_url):
    r = requests.get(page_url, headers=HEADERS)

    if r.status_code != 200:
        print("Failed page:", page_url)
        return []

    soup = BeautifulSoup(r.text, "html.parser")

    posts = []

    for a in soup.select("h2.entry-title a"):
        posts.append({
            "title": a.text.strip(),
            "url": a["href"]
        })

    return posts


# ---------------------------
# 3. SCRAPE FULL ARTICLE
# ---------------------------
def scrape_article(url):
    r = requests.get(url, headers=HEADERS)

    if r.status_code != 200:
        return ""

    soup = BeautifulSoup(r.text, "html.parser")

    content = soup.select_one("div.entry-content")

    if not content:
        return ""

    for tag in content(["script", "style"]):
        tag.decompose()

    text = content.get_text(separator="\n", strip=True)

    return text.replace("\u200b", "")


# ---------------------------
# 4. BUILD DATASET
# ---------------------------
def build_dataset():
    pages = get_blog_pages()

    all_posts = []

    # collect links
    for page in pages:
        print("Scanning:", page)
        posts = extract_links(page)
        all_posts.extend(posts)

    print("\nTotal posts found:", len(all_posts))

    dataset = []

    for i, post in enumerate(all_posts):
        print(f"[{i+1}/{len(all_posts)}] {post['title']}")

        text = scrape_article(post["url"])

        if len(text) < 50:
            print("Skipped:", post["url"])
            continue

        dataset.append({
            "title": post["title"],
            "url": post["url"],
            "text": text
        })

        time.sleep(0.4)

    return dataset


# ---------------------------
# 5. RUN + SAVE
# ---------------------------
dataset = build_dataset()

print("\nFINAL DATA SIZE:", len(dataset))

with open("cal_newport_blog_rag.json", "w", encoding="utf-8") as f:
    json.dump(dataset, f, indent=2, ensure_ascii=False)

print("Saved → cal_newport_blog_rag.json")
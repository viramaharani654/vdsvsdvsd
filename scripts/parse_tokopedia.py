from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Referer": "https://www.tokopedia.com/",
}


def slugify(text: str) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", text.lower().strip())
    return text.strip("-")[:80] or "produk"


def clean_text(val: Any) -> str:
    if not val:
        return ""
    return re.sub(r"\s+", " ", str(val)).strip()


def extract_json_ld(soup: BeautifulSoup) -> dict[str, Any]:
    for script in soup.find_all("script", type="application/ld+json"):
        raw = script.string or ""
        if not raw.strip():
            continue
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        items = data if isinstance(data, list) else [data]
        for item in items:
            if isinstance(item, dict) and item.get("@type") == "Product":
                return item
    return {}


def parse_product_html(html: str) -> dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")
    ld = extract_json_ld(soup)

    og_title = soup.find("meta", property="og:title")
    h1 = soup.find("h1")
    title = clean_text(
        ld.get("name")
        or (h1.get_text(" ", strip=True) if h1 else "")
        or (og_title["content"] if og_title and og_title.get("content") else "")
    )

    desc_el = soup.select_one("[data-testid='lblPDPDescriptionProduk']")
    og_desc = soup.find("meta", property="og:description")
    if desc_el:
        description = desc_el.get_text("\n", strip=True)
    elif ld.get("description"):
        description = str(ld["description"]).strip()
    elif og_desc and og_desc.get("content"):
        description = og_desc["content"].strip()
    else:
        description = ""

    price_num: int | None = None
    offers = ld.get("offers")
    raw_price = ""
    if isinstance(offers, dict) and offers.get("price"):
        raw_price = str(offers["price"])
    elif isinstance(offers, list) and offers and isinstance(offers[0], dict):
        raw_price = str(offers[0].get("price", ""))
    if not raw_price:
        price_el = soup.select_one("[data-testid='lblPDPDetailProductPrice']")
        if price_el:
            raw_price = price_el.get_text()
    digits = re.sub(r"[^\d]", "", raw_price)
    if digits:
        price_num = int(digits)

    image_urls: list[str] = []
    ld_images = ld.get("image")
    if isinstance(ld_images, str):
        image_urls.append(ld_images)
    elif isinstance(ld_images, list):
        image_urls.extend([u for u in ld_images if isinstance(u, str)])

    og_img = soup.find("meta", property="og:image")
    if og_img and og_img.get("content"):
        image_urls.append(og_img["content"])

    for img in soup.select("img[src*='tokopedia.net'], img[data-testid*='PDPImage']"):
        src = img.get("src") or img.get("data-src") or ""
        if src.startswith("http"):
            image_urls.append(src)

    return {
        "title": title,
        "price": price_num,
        "description": description,
        "image_urls": list(dict.fromkeys(image_urls)),
    }


def download_images(urls: list[str], slug: str, img_dir: Path, rel_prefix: str) -> list[str]:
    img_dir.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []
    for idx, url in enumerate(urls[:5], start=1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            ext = Path(urlparse(url).path).suffix.lower()
            if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
                ext = ".jpg"
            filename = f"{slug}-{idx}{ext}"
            (img_dir / filename).write_bytes(resp.content)
            saved.append(f"{rel_prefix}/{filename}")
        except Exception as e:
            print(f"[Lewati] {url} -> {e}")
    return saved


def build_github_catalog(html_folder: str | Path, repo_root: str | Path) -> None:
    src_dir = Path(html_folder)
    root = Path(repo_root)
    img_dir = root / "assets" / "products"
    data_dir = root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    catalog = []
    for html_file in sorted(src_dir.glob("*.html")):
        item = parse_product_html(html_file.read_text(encoding="utf-8", errors="replace"))
        if not item["title"]:
            continue
        slug = slugify(item["title"])
        images = download_images(item["image_urls"], slug, img_dir, "assets/products")
        catalog.append(
            {
                "slug": slug,
                "title": item["title"],
                "price": item["price"],
                "description": item["description"],
                "images": images,
            }
        )

    out_json = data_dir / "products.json"
    out_json.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Tersimpan {len(catalog)} produk ke {out_json}")


if __name__ == "__main__":
    build_github_catalog("html_produk", ".")

"""
文献 PDF 多源下载器
用法: python3 paper_downloader.py <DOI> [output_dir]
源: Unpaywall (合法OA) → LibGen → Sci-Hub
"""
import requests
import os
import sys
import time

PROXIES = None  # 自动检测或手动设置

def detect_proxy():
    """检测可用代理（不用 Google 测试，用目标 API）"""
    global PROXIES
    for proxy_url in [
        "http://172.24.0.1:7890",   # WSL -> Windows Clash
        "http://127.0.0.1:7890",    # 本地 Clash
        "http://127.0.0.1:10809",   # V2Ray
    ]:
        try:
            # 用 Unpaywall 测试（不需要翻墙，国内可达）
            test = requests.get(
                "https://api.unpaywall.org/v2/10.1016/j.gr.2024.05.002?email=t@t.com",
                proxies={"http": proxy_url, "https": proxy_url},
                timeout=10
            )
            if test.status_code == 200:
                PROXIES = {"http": proxy_url, "https": proxy_url}
                print(f"✅ 代理可用: {proxy_url}")
                return
        except:
            continue
    print("⚠️ 无可用代理，直连模式")


def download_pdf(doi, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    safe_name = doi.replace("/", "_").replace(":", "_") + ".pdf"
    output_path = os.path.join(output_dir, safe_name)

    if os.path.exists(output_path):
        print(f"已存在: {output_path}")
        return output_path

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

    # === Source 1: Unpaywall (合法 OA) ===
    try:
        print(f"[1/3] Unpaywall...")
        url = f"https://api.unpaywall.org/v2/{doi}?email=test@example.com"
        resp = requests.get(url, headers=headers, proxies=PROXIES, timeout=20)
        if resp.status_code == 200:
            data = resp.json()
            oa = data.get("best_oa_location")
            if oa and oa.get("url_for_pdf"):
                pdf_url = oa["url_for_pdf"]
                print(f"  OA PDF: {pdf_url}")
                return _download_file(pdf_url, output_path, headers)
            else:
                print(f"  无 OA 版本")
        else:
            print(f"  状态码: {resp.status_code}")
    except Exception as e:
        print(f"  错误: {e}")

    time.sleep(1)

    # === Source 2: LibGen ===
    try:
        print(f"[2/3] LibGen...")
        from bs4 import BeautifulSoup
        search_url = f"https://libgen.is/scimag/?q={doi}"
        resp = requests.get(search_url, headers=headers, proxies=PROXIES, timeout=20)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            for link in soup.find_all("a", href=True):
                href = link["href"]
                if ".pdf" in href.lower() or "download" in href.lower():
                    if href.startswith("/"):
                        href = "https://libgen.is" + href
                    print(f"  链接: {href}")
                    return _download_file(href, output_path, headers)
        print(f"  未找到")
    except Exception as e:
        print(f"  错误: {e}")

    time.sleep(1)

    # === Source 3: Sci-Hub ===
    for mirror in ["https://sci-hub.se", "https://sci-hub.st", "https://sci-hub.ru"]:
        try:
            print(f"[3/3] Sci-Hub ({mirror})...")
            from bs4 import BeautifulSoup
            resp = requests.get(f"{mirror}/{doi}", headers=headers, proxies=PROXIES, timeout=30, allow_redirects=True)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                iframe = soup.find("iframe", id="pdf")
                if iframe and iframe.get("src"):
                    pdf_url = iframe["src"]
                    if pdf_url.startswith("//"):
                        pdf_url = "https:" + pdf_url
                    elif pdf_url.startswith("/"):
                        pdf_url = mirror + pdf_url
                    print(f"  PDF: {pdf_url}")
                    return _download_file(pdf_url, output_path, headers)
        except Exception as e:
            print(f"  错误: {e}")

    print("❌ 所有源均失败，可能需要手动下载")
    print(f"   Sci-Hub: https://sci-hub.se/{doi}")
    print(f"   Unpaywall: https://api.unpaywall.org/v2/{doi}?email=test@example.com")
    return None


def _download_file(url, path, headers):
    try:
        resp = requests.get(url, headers=headers, proxies=PROXIES, timeout=60, stream=True)
        ct = resp.headers.get("Content-Type", "")
        if resp.status_code == 200 and ("pdf" in ct or "octet" in ct):
            with open(path, "wb") as f:
                for chunk in resp.iter_content(8192):
                    f.write(chunk)
            size_kb = os.path.getsize(path) / 1024
            print(f"✅ 下载成功: {path} ({size_kb:.1f} KB)")
            return path
        else:
            print(f"  响应异常: status={resp.status_code}, type={ct}")
    except Exception as e:
        print(f"  下载失败: {e}")
    return None


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 paper_downloader.py <DOI> [output_dir]")
        sys.exit(1)
    doi = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "/mnt/e/Hermes Folder/output/papers/"
    detect_proxy()
    download_pdf(doi, out)

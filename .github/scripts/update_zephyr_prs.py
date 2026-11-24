"""README 의 Zephyr PR 목록(ZEPHYR-PRS 표시 사이)을 GitHub 검색 결과로 다시 쓴다.

병합된 PR 은 "Merged", 열린 PR 은 "In review" 에 둔다. 병합 없이 닫힌 PR 은 뺀다.
"""
import json, os, sys, urllib.parse, urllib.request

AUTHOR = "paraco"
REPO = "zephyrproject-rtos/zephyr"
README = "README.md"
START, END = "<!-- ZEPHYR-PRS:START -->", "<!-- ZEPHYR-PRS:END -->"


def search():
    items, page = [], 1
    q = f"repo:{REPO} is:pr author:{AUTHOR}"
    while True:
        url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
            {"q": q, "per_page": 100, "page": page})
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
        tok = os.environ.get("GITHUB_TOKEN")
        if tok:
            req.add_header("Authorization", f"Bearer {tok}")
        data = json.load(urllib.request.urlopen(req, timeout=30))
        if data.get("incomplete_results"):
            sys.exit("검색 결과가 불완전함 — README 를 바꾸지 않는다")
        items += data["items"]
        if len(items) >= data["total_count"] or not data["items"]:
            return items
        page += 1


def line(it):
    return f"- [{it['title'].strip()}]({it['html_url']})"


def render(items):
    merged = sorted((i for i in items if i["pull_request"].get("merged_at")),
                    key=lambda i: i["pull_request"]["merged_at"], reverse=True)
    open_ = sorted((i for i in items if i["state"] == "open"),
                   key=lambda i: i["created_at"], reverse=True)
    out = [START]
    if merged:
        out += ["", f"Merged ({len(merged)}):", ""] + [line(i) for i in merged]
    if open_:
        out += ["", f"In review ({len(open_)}):", ""] + [line(i) for i in open_]
    q = urllib.parse.quote(f"is:pr author:{AUTHOR}")
    out += ["", f"- [All my Zephyr pull requests](https://github.com/{REPO}/pulls?q={q})", END]
    return "\n".join(out)


def main():
    s = open(README, encoding="utf-8").read()
    a, b = s.index(START), s.index(END) + len(END)
    new = s[:a] + render(search()) + s[b:]
    if new != s:
        open(README, "w", encoding="utf-8").write(new)
        print("README 갱신")
    else:
        print("변경 없음")


if __name__ == "__main__":
    main()

import datetime
import json
import os
import urllib.request

OWNER = "Mapletreecat"
PLUGINS = ["ImprovedFriendList", "PluginShelf"]


def get(url, api=True):
    headers = {"User-Agent": "install-list"}
    if api:
        headers["Accept"] = "application/vnd.github+json"
        if os.environ.get("GH_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        return json.loads(response.read().decode("utf-8-sig"))


def count_downloads(api, name):
    count = 0
    page = 1
    while True:
        releases = get(f"{api}/releases?per_page=100&page={page}")
        for release in releases:
            count += sum(a["download_count"] for a in release["assets"] if a["name"] == f"{name}.zip")
        if len(releases) < 100:
            return count
        page += 1


entries = []
for name in PLUGINS:
    api = f"https://api.github.com/repos/{OWNER}/{name}"
    release = get(f"{api}/releases/latest")
    links = {a["name"]: a["browser_download_url"] for a in release["assets"]}
    manifest = get(links[f"{name}.json"], api=False)
    if manifest["InternalName"] != name or manifest["AssemblyVersion"] != release["tag_name"]:
        raise SystemExit(f"{name}: the release doesn't match its manifest")
    published = datetime.datetime.fromisoformat(release["published_at"].replace("Z", "+00:00"))
    manifest.update(
        RepoUrl=f"https://github.com/{OWNER}/{name}",
        IconUrl=f"https://raw.githubusercontent.com/{OWNER}/{name}/main/{name}/images/icon.png",
        IsHide=False,
        IsTestingExclusive=False,
        DownloadCount=count_downloads(api, name),
        LastUpdate=int(published.timestamp()),
        DownloadLinkInstall=links[f"{name}.zip"],
        DownloadLinkUpdate=links[f"{name}.zip"],
        DownloadLinkTesting=links[f"{name}.zip"],
    )
    entries.append(manifest)
    print(manifest["Name"], manifest["AssemblyVersion"], manifest["DownloadCount"])

with open("repo.json", "w", encoding="utf-8", newline="\n") as file:
    json.dump(entries, file, indent=2, ensure_ascii=False)
    file.write("\n")

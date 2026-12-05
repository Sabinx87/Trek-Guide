"""Replace the placeholder domain in every site file with your real one.

Usage (from the repo root):
    python tools/set_domain.py https://yeti-ridge-treks.onrender.com

This updates canonical URLs, Open Graph URLs, schema, sitemap.xml, robots.txt and llms.txt.
Run it once after Render gives you your URL (or after you connect a custom domain),
then commit and push.
"""
import pathlib
import sys

PLACEHOLDER = "https://www.yetiridgetreks.example"


def main() -> None:
    if len(sys.argv) != 2 or not sys.argv[1].startswith("http"):
        print("Usage: python tools/set_domain.py https://your-site.onrender.com")
        sys.exit(1)
    new = sys.argv[1].rstrip("/")
    root = pathlib.Path(__file__).resolve().parent.parent / "public"
    changed = 0
    for path in root.rglob("*"):
        if path.suffix in {".html", ".xml", ".txt"}:
            text = path.read_text(encoding="utf-8")
            if PLACEHOLDER in text:
                path.write_text(text.replace(PLACEHOLDER, new), encoding="utf-8")
                changed += 1
                print(f"updated {path.relative_to(root)}")
    print(f"Done: {changed} files now use {new}")


if __name__ == "__main__":
    main()

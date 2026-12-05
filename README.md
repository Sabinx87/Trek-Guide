# Yeti Ridge Treks — SEO + GEO practice website

A demo website for a **fictional** Kathmandu trekking agency, built to practise SEO and GEO.
It's plain HTML and CSS, so there's nothing to install, and it can be deployed anywhere for free.

## Repo structure

```
render.yaml          Render config: deploys /public, redeploys on every push
public/              The website (everything Render serves)
  index.html, about.html, contact.html, 404.html
  treks/  blog/  images/
  styles.css, robots.txt, sitemap.xml, llms.txt
tools/set_domain.py  Swaps the placeholder domain for your real URL
```

## Deploy to Render from GitHub (one-time setup)

1. **Create a GitHub repo** (e.g. `yeti-ridge-treks`), empty, no README.
2. **Push this folder to it** (run inside the unzipped folder):
   ```bash
   git init
   git add .
   git commit -m "Initial site"
   git branch -M main
   git remote add origin https://github.com/YOUR-USERNAME/yeti-ridge-treks.git
   git push -u origin main
   ```
3. **On Render:** dashboard → **New → Blueprint** → connect GitHub → pick the repo → **Apply**.
   Render reads `render.yaml` and creates the static site automatically.
   *(Alternative: New → Static Site → pick the repo → Build command `echo "no build"`, Publish directory `public`.)*
4. Render gives you a URL like `https://yeti-ridge-treks.onrender.com`. Then set the real domain in the SEO files:
   ```bash
   python tools/set_domain.py https://yeti-ridge-treks.onrender.com
   git add .
   git commit -m "Set site domain"
   git push
   ```

## Updating the site (every time)

Edit any file in `public/`, then:
```bash
git add .
git commit -m "Describe your change"
git push
```
Render detects the push and redeploys automatically, usually live in under a minute or two.
`Cache-Control: no-cache` in `render.yaml` makes browsers fetch the new version instead of an old cached copy.
If you add or update a page, also update `sitemap.xml` (`<lastmod>` date) so Google notices.

Clean URLs also work: `/treks/poon-hill`, `/about`, `/contact` and so on.

## Pages

| Page | File | Target search / AI question |
|---|---|---|
| Home | `public/index.html` | "trekking agency Kathmandu", "guided treks Nepal" |
| Poon Hill trek | `public/treks/poon-hill.html` | "Poon Hill trek itinerary", "easy trek Nepal" |
| Annapurna Base Camp | `public/treks/annapurna-base-camp.html` | "Annapurna Base Camp trek difficulty", "ABC trek days" |
| Beginner guide (blog) | `public/blog/best-beginner-treks-nepal.html` | "best beginner treks in Nepal" (main GEO test page) |
| About | `public/about.html` | brand / trust page |
| Contact | `public/contact.html` | local SEO (name, address, phone) |

## SEO already applied

**Technical**
- [x] Unique `<title>` and meta description on every page
- [x] Canonical URLs
- [x] Mobile-friendly, responsive layout, fast (no frameworks, one small CSS file)
- [x] `robots.txt` with sitemap link
- [x] `sitemap.xml`
- [x] Clean URLs and folder structure (`/treks/`, `/blog/`)
- [x] Breadcrumbs (visible + schema)
- [x] Open Graph tags for social sharing

**On-page**
- [x] One H1 per page, logical H2s
- [x] Each page targets one clear search intent
- [x] Internal links between all trek pages and the guide
- [x] Descriptive link text (no "click here")

**Local SEO**
- [x] Name, address and phone (NAP) identical in footer, contact page and schema
- [x] `TravelAgency` schema with address and opening hours

**Structured data (schema.org JSON-LD)**
- [x] `TravelAgency` + `WebSite` (home)
- [x] `TouristTrip` (trek pages)
- [x] `Article` with author (blog)
- [x] `FAQPage` (trek pages and blog)
- [x] `BreadcrumbList`

## GEO already applied (from the GEO paper)

- [x] **Answer first:** every page opens with a "Quick answer" box an AI can lift directly
- [x] **Statistics:** altitudes, days and durations as concrete numbers
- [x] **Quotation addition:** quotes from the CDC Yellow Book (the paper's best method)
- [x] **Cite sources:** links to CDC, TravelHealthPro and The Kathmandu Post, plus a Sources list
- [x] **Fluency / easy to understand:** short sentences, plain English
- [x] **Structured content:** key facts boxes, comparison tables, numbered steps
- [x] **Freshness:** "Updated" date on articles + `dateModified` in schema
- [x] **E-E-A-T:** author byline and bio, About page
- [x] **AI crawlers allowed** in `robots.txt` (GPTBot, OAI-SearchBot, PerplexityBot, ClaudeBot, Google-Extended)
- [x] `llms.txt`: an emerging, optional summary file for AI tools (not an official standard yet)
- [x] **No keyword stuffing** (the paper found it hurts)

## Before going live: replace the placeholders

- [ ] Domain: run `python tools/set_domain.py <your URL>` (see the deploy steps)
- [ ] Remove the yellow "Demo website" banner if it becomes a real business
- [ ] Real address, phone, email, social links (`sameAs`)
- [ ] Real guide name and bio (currently "Pemba Sherpa (demo author)")
- [ ] Add real photos to `public/images/` (compressed, descriptive file names, alt text). The pages reference `og-home.jpg`, `poon-hill.jpg`, `annapurna-base-camp.jpg` and `beginner-treks.jpg`
- [ ] Connect the contact form (Formspree, Netlify Forms, etc.)
- [ ] Re-check facts: permit rules and fees change

## After deploying

1. Add the site to **Google Search Console** and submit `/sitemap.xml`
2. Add **Google Analytics 4** (paste its tag into the `<head>` of each page)
3. Test schema with Google's **Rich Results Test**
4. Test speed with **PageSpeed Insights**
5. Optional: connect a custom domain in Render (Settings → Custom Domains), then rerun `tools/set_domain.py` with it

## Next steps for practice

1. Write 3–5 more articles (e.g. "Poon Hill vs Mardi Himal", "What to pack for Annapurna Base Camp")
2. Run a GEO test: make a "before" (plain) and "after" (GEO-optimized) version of a page and compare how often an LLM cites each, just like the paper
3. After deploying: track Search Console data and ask ChatGPT, Gemini and Perplexity trekking questions every few weeks to see whether the site gets mentioned

# RMH Corporation Agencies website

The site for www.rmhsince1942.com. It has no enquiry form: visitors call, use WhatsApp or visit.

- The files at the top level (`index.html`, `pages/`, `products/`, `img/` and the rest) are the finished website: 90 pages, plus small forwarding pages for old addresses. GitHub Pages serves them.
- `source/` is what it is built from. Edit the files in `source/data/`, then run `python3 source/build.py` (needs only Python 3).
  - `site.json`: phone, **email (empty for now, so none is shown)**, address, Google Maps link, WhatsApp number (empty hides the button)
  - `products.json`: every product's name, description, details, photo and range
  - `categories.json`: the six ranges, their explanations and "have this ready" lists
  - `needs.json`: the jobs in the filter on the All products page
  - `starts.json`: the six common jobs on the home page and the product each one points to

---
name: sell-item
description: Turn photos of the user's own used items into ready-to-paste Lithuanian listings for Vinted (clothes, shoes, accessories, kids' things, small home items) or Skelbiu.lt (electronics, furniture, tools, sports gear, anything else), with a price range and a tracker row. Use when the user says "sell this", "make a listing", "parduoti", or drops photos into ~/projects/side-income/sell-items/inbox/. Never posts, messages buyers or opens the sites.
---

# Sell an item

Only for the user's **own** items that they have in hand. If they ask to list something they don't own, or to reuse
someone else's photos, say no: Vinted's catalogue rules forbid unavailable items and others' photos, and it risks
fraud complaints. Consignment for friends is fine only with the item in the user's hands and their own photos.

## 1. Look
Photos: `~/projects/side-income/sell-items/inbox/<item-name>/` (any images). Open each with Read. Note: what it is,
brand, model, size, colour, material, visible wear or damage, what's included. If the brand, size or model can't be
read from the photos, ask the user (a label photo usually answers it).

## 2. Platform
- **Vinted:** clothes, shoes, bags, accessories, kids' items, books, small home and beauty items. Buyer pays the
  fees and shipping; the seller gets the item price (check the current terms if it matters).
- **Skelbiu.lt:** electronics, phones, furniture, tools, bikes, sports gear, car parts, big or heavy items, anything
  local pickup suits. Basic listings are free.
Pick one and say why in one line. If both fit, post on both and remove the second listing when it sells.

## 3. Price
Never scrape or browse Vinted or Skelbiu (both ban bots). Ask the user to search the site for 3-5 similar items
and paste their prices (or a screenshot). From those:
- **Listing price:** middle of the comparables, adjusted for condition.
- **Lowest you accept:** about 75% of it. Vinted buyers make offers, so leave room.
Without comparables, give a cautious range and say it's a guess.

## 4. Listing (Lithuanian)
- **Title** (Vinted up to ~60 characters): brand, item, key detail, size. E.g. "Nike Air Max 90 sportbačiai, 42 dydis".
- **Description:** 3-6 short lines: what it is, size and measurements if clothing (ilgis, plotis po pažastimis),
  condition stated honestly with any flaws ("ant rankovės nedidelė dėmelė, matyti 4 nuotraukoje"), why selling
  (optional, short), pickup/shipping. No ALL CAPS, no emoji walls, no claims you can't see ("originalas" only if
  the user confirms).
- **Condition** in the site's terms: Vinted "Nauja su etiketėmis / Nauja be etikečių / Labai gera / Gera / Patenkinama".
- **Category path** and **5-8 search words** people would type.
- **Photo order:** front first, then back, label/size, flaws, details. Suggest a retake if the first photo is dark or cluttered.

Write it to `~/projects/side-income/sell-items/listings/<item-name>.md` and show it in chat, ready to paste.

## 5. Track
Add a row to `~/projects/side-income/sell-items/tracker.csv`:
`item,platform,listed_on,price,lowest,status,sold_for,sold_on,notes` (status: listed / reserved / sold / withdrawn).
When the user reports a sale, update the row and the running total.

## Tax line (not advice)
Selling your own used things: VMI says no income tax up to €2,500 a year from such sales. Platforms report sellers
with 30+ sales or €2,000+ a year to the tax office. Buying items to resell is a business and needs individual
activity registration. If the tracker total nears €2,000, remind the user once.

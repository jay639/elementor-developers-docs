# The Jungle Tours: website for thejungletours.com

Static pages plus one PHP form handler. Works on ordinary PHP hosting.

## Go live
1. Edit `config.json` (business name, address, phone, WhatsApp, email, Google tag IDs).
2. `python3 build.py --release` (stops if placeholders remain).
3. Upload the contents of `dist/` to the site's web root (`public_html`). Turn on HTTPS.
4. Create the mailbox in `config.json`, add SPF/DKIM, and send a test enquiry.
   Each enquiry is also saved to `jungle-leads.csv` on the server, outside `public_html`. Change the
   receiving address with `lead_email` in `config.json`, or `$to` in `enquire.php` on the server.

## Google Ads
- Conversions: enquiry (primary), WhatsApp click, call click. Put the ID and labels in `config.json`.
  If you use GTM instead, set only `gtm_id` and trigger on `generate_lead`, `whatsapp_click`, `call_click`.
  Do not set both, or conversions count twice.
- Turn on auto-tagging. The form stores `gclid` and UTM tags with each lead.
- Point each park's ad group at its own page, e.g. `/kanha-safari.html`.
- Complete advertiser verification.
- Do not use "official", "government", "forest department booking", or forest/government logos in ads or on the site.
- Do not promise sightings or confirmed permits, and do not add invented reviews or counters.

## Check before launch
- Gates, weekly closures and seasons (in `build.py`) came from third-party guides. Verify on the official portals.
- The refund terms are a draft. Change them to match what you really do.
- Photos are from Wikimedia Commons (see the Photo credits page, linked from the Privacy Policy; keep it). The Karhandla one is a labelled
  representative photo from Tadoba. Replace with your own when you can.

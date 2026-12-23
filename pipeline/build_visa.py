"""Build the Visa Bulletin tab (/visa-bulletin.html) with the site's chrome.

Content mirrors the immigration-news project's visa page: explainer, the
current month's key movements (snapshot — update when each new bulletin
drops), and a rolling archive linking to the official State Department page.
The official bulletin is always the source of truth; this tab summarizes it.

Usage: build_visa.py SITE"""
import hashlib
import os
import re
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from chrome import page, esc

SITE = sys.argv[1]

ASSETS = ['style.css', 'search.js', 'filings.js', 'jt.js', 'table.js', 'title-view.js', 'levels.js']
VER = {a: hashlib.sha1(open(f'{SITE}/{a}', 'rb').read()).hexdigest()[:10] for a in ASSETS if os.path.exists(f'{SITE}/{a}')}
ASSET_RE = re.compile(r'(["\'])/(' + '|'.join(re.escape(a) for a in VER) + r')(?:\?v=[0-9a-f]+)?\1')


def ver(html):
    return ASSET_RE.sub(lambda m: f'{m.group(1)}/{m.group(2)}?v={VER[m.group(2)]}{m.group(1)}', html)


def mini(h):
    return re.sub(r'>\s+<', '><', h).strip() + '\n'


DOS = 'https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin.html'


def last_six_bulletins():
    now = datetime.now(timezone.utc)
    months, y, m = [], now.year, now.month
    for _ in range(6):
        months.append(datetime(y, m, 1))
        m -= 1
        if m == 0:
            m, y = 12, y - 1
    return months


def main():
    items = ''.join(
        f'<li>{d.strftime("%B %Y")} &mdash; <a href="{DOS}" rel="noopener">view on travel.state.gov</a></li>'
        for d in last_six_bulletins()
    )
    body = f"""<h1>Visa Bulletin</h1>
<p class="sub">Published monthly by the U.S. Department of State, usually around the middle of the month for the following month.</p>
<div class="card highlight">
  <h2>Current bulletin</h2>
  <p>Read the current Visa Bulletin on the official State Department page:</p>
  <p><a class="btn" href="{DOS}" rel="noopener">Open the official Visa Bulletin</a></p>
</div>
<div class="card highlight">
  <h2>January 2027 &mdash; key movements</h2>
  <p><strong>Employment-based (Final Action Dates):</strong> broad advancement, no retrogressions.</p>
  <ul>
    <li><strong>EB-1:</strong> India advances 4 months to Jun 1, 2023; China advances 2 months to Oct 1, 2023; all others current.</li>
    <li><strong>EB-2:</strong> India advances 4 months to Mar 1, 2014; China advances 6 months to Apr 1, 2022; rest of world advances 9 months to Jan 1, 2026.</li>
    <li><strong>EB-3:</strong> India advances 4 months to May 22, 2014; China advances 17 months to Jun 22, 2023; rest of world advances 2 months to Aug 15, 2024.</li>
    <li><strong>EB-5 Unreserved:</strong> China advances 5 months to Jun 1, 2017; India advances 5 months to May 1, 2024; all others current.</li>
  </ul>
  <p><strong>Family-based (Final Action Dates):</strong> F2A advances 1 month to Dec 22, 2026 (Mexico to Jun 22, 2026); F1, F2B, F3, and F4 hold. No retrogressions anywhere.</p>
  <p><strong>Filing chart:</strong> USCIS confirms applicants use the <em>Dates for Filing</em> chart for January 2027 (both family- and employment-based). January Dates for Filing: for India, EB-1 Jul 1, 2024 (unchanged); EB-2 Jan 15, 2015 (unchanged); EB-3 Jan 15, 2015 (unchanged); EB-5 India advances 12 months to May 1, 2025, China holds at Mar 1, 2021. Rest-of-world EB-2 filing advances 5 months to Aug 15, 2026 and EB-3 to Nov 1, 2024.</p>
  <p class="note">Source: U.S. Department of State, January 2027 Visa Bulletin No. 22, Vol. XI (CA/VO: Dec 17, 2026); USCIS Adjustment of Status Filing Charts. The bulletin notes the Certain Religious Workers (SR) category is extended through Sep 30, 2029, and warns dates could retrogress or become unavailable in coming months if demand or issuance changes significantly.</p>
</div>
<h2>How to read it</h2>
<div class="grid2">
  <div class="card"><h3>Final Action Dates</h3><p>The date your green-card number becomes available. If your priority date (when your petition was filed) is <em>earlier</em> than the date in this chart for your category and country, USCIS or the consulate can approve your case.</p></div>
  <div class="card"><h3>Dates for Filing</h3><p>The earliest date you can <em>submit</em> your adjustment-of-status application or start document collection with the National Visa Center &mdash; a head start before your Final Action Date is current.</p></div>
</div>
<h2>Recent bulletins</h2>
<ul class="archive">
{items}</ul>
<p class="note">Full cutoff-date tables are coming in a later version of this tab. For now, always use the official bulletin linked above as the source of truth.</p>"""
    h = page('/visa-bulletin.html', 'Visa Bulletin — Final Action Dates & Dates for Filing',
             'Monthly Visa Bulletin explainer, January 2027 key movements, archive, and how to read Final Action Dates vs Dates for Filing.',
             [('Home', '/'), ('Visa Bulletin', '/visa-bulletin.html')], body)
    out = SITE + '/visa-bulletin.html'
    text = mini(ver(h))
    if os.path.exists(out) and open(out).read() == text:
        print('visa-bulletin.html unchanged')
        return
    open(out, 'w').write(text)
    print('visa-bulletin.html written')


if __name__ == '__main__':
    main()

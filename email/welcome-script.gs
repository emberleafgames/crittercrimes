// Critter Crimes email list: saves website signups to this sheet and sends each NEW address a welcome email.
// Edited 2026-12-13 (Ember): Brian's rewrite, Kickstarter + 3D portal buttons, social logo tiles.
// Emails go out from this account (emberleafgames@gmail.com). Logo images are hosted on GitHub (emberleafgames/crittercrimes, email/) via jsDelivr.

const WELCOME_SUBJECT = "Welcome to the Gang!";
const LOGO_URL = 'https://images.squarespace-cdn.com/content/65ca8727aa2feb651dfe2779/52a49494-27fe-4a71-a91f-a1727375e736/cc-logo-gold.png';
const IMG = 'https://cdn.jsdelivr.net/gh/emberleafgames/crittercrimes@7f6748b50c3a6fe05b8dcfa140124b2c97df655d/email/';
const IMG2 = 'https://cdn.jsdelivr.net/gh/emberleafgames/crittercrimes@26a7428f48d78638dc34a0077fb2451806506a11/email/';
const KICKSTARTER_URL = 'https://www.kickstarter.com/projects/emberleafgames/critter-crimes-a-central-park-syndicate?ref=dbgrdh';
const PORTAL_URL = 'https://www.emberleafgames.com/explore-the-table';
const INSTAGRAM_URL = 'https://www.instagram.com/emberleafgames/';
const DISCORD_URL = 'https://discord.gg/n6n8CWHQsZ';
const FACEBOOK_URL = 'https://www.facebook.com/groups/1687671856704399';
const WEBSITE_URL = 'https://www.emberleafgames.com';

function doPost(e) {
  const data = JSON.parse(e.postData.contents);
  saveSignup_(data.email || '', data.source || '');
  return ContentService.createTextOutput(JSON.stringify({ ok: true }))
    .setMimeType(ContentService.MimeType.JSON);
}

function doGet(e) {
  const email = e.parameter.email;
  const source = e.parameter.source || "banner";
  saveSignup_(email, source);
  return HtmlService.createHtmlOutput(
    `<script>window.location='https://YOURSITE.com/thank-you'</script>`
  );
}

// Adds the row, then sends the welcome email only if this address wasn't already on the list.
function saveSignup_(email, source) {
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  const clean = String(email || '').trim();
  const isNew = clean && !alreadyOnList_(sheet, clean);
  sheet.appendRow([new Date(), clean, source]);
  if (isNew && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(clean)) {
    try { sendWelcome_(clean); } catch (err) { console.error('Welcome email failed for ' + clean + ': ' + err); }
  }
}

function alreadyOnList_(sheet, email) {
  const last = sheet.getLastRow();
  if (last < 1) return false;
  const want = email.toLowerCase();
  return sheet.getRange(1, 2, last, 1).getValues().some(r => String(r[0]).trim().toLowerCase() === want);
}

function tile_(url, img, alt) {
  const base = img === 'ig_app.png' ? IMG2 : IMG;
  return `<a href="${url}" style="display:inline-block;margin:0 5px;text-decoration:none"><img src="${base}${img}" alt="${alt}" width="44" height="44" style="display:block;border:0;width:44px;height:44px"></a>`;
}

function sendWelcome_(email) {
  const html = `
<div style="background:#f5e5cc;padding:24px 0;font-family:Georgia,'Times New Roman',serif;color:#2b2118">
  <div style="max-width:560px;margin:0 auto;background:#fffaf0;border:2px solid #ac7c2e;border-radius:10px;overflow:hidden">
    <div style="background:#1b1418;padding:12px;text-align:center">
      <img src="${LOGO_URL}" alt="Critter Crimes: A Central Park Syndicate" width="96" style="width:96px;height:auto;display:inline-block">
    </div>
    <div style="padding:18px 28px 8px;font-size:16px;line-height:1.55">
      <p style="font-size:20px;margin:0 0 12px"><b>Welcome to the Syndicate, pal.</b></p>
      <p>Thanks for signing up! You're now on the inside track to steal your Early Bird copy of <b>Critter Crimes: A Central Park Syndicate</b>.</p>
      <p>You've evaded the Bark Ranger, spent a little time in the clink, and you're ready for the big score. Follow us on Kickstarter Today:</p>
      <p style="text-align:center;margin:22px 0">
        <a href="${KICKSTARTER_URL}" style="display:inline-block;background:#05ce78;color:#ffffff;text-decoration:none;padding:10px 22px;border-radius:6px;font-family:Arial,sans-serif;font-weight:bold;font-size:16px;letter-spacing:.3px"><img src="${IMG}ks_k.png" alt="" width="20" height="20" style="vertical-align:middle;border:0;width:20px;height:20px;margin-right:8px">Follow us on Kickstarter</a>
      </p>
      <p><b>What happens next?</b> We'll email you when the Kickstarter is about to launch, so you can grab the early-bird pledge before it's gone. No spam; just big news, sneak peeks, and the occasional pun.</p>
      <p>Want to experience Critter Crimes even before you get your little mitts on it? Interact with it live with our new 3D game portal.</p>
      <p style="margin:18px 0 6px"><a href="${PORTAL_URL}" style="text-decoration:none"><img src="${IMG2}explore.jpg" alt="Explore the Park: the Critter Crimes table in 3D" width="504" style="display:block;width:100%;max-width:504px;height:auto;border:2px solid #ac7c2e;border-radius:8px"></a></p>
      <p style="text-align:center;margin:22px 0">
        <a href="${PORTAL_URL}" style="display:inline-block;background:#ac7c2e;color:#ffffff;text-decoration:none;padding:12px 26px;border-radius:6px;font-family:Arial,sans-serif;font-weight:bold;font-size:16px;letter-spacing:.3px">Explore the Table in 3D</a>
      </p>
      <p>Got a question, or want to playtest? Just hit reply. It comes straight to me.</p>
      <p style="margin-bottom:4px">Capisce?</p>
      <p style="margin-top:0">Brian Picarillo<br><span style="color:#7a5a34">Ember Leaf Games, Maine</span></p>
      <p style="text-align:center;margin:24px 0 18px">
        ${tile_(KICKSTARTER_URL, 'ks.png', 'Kickstarter')}${tile_(INSTAGRAM_URL, 'ig_app.png', 'Instagram')}${tile_(DISCORD_URL, 'discord.png', 'Discord')}${tile_(FACEBOOK_URL, 'fb.png', 'Facebook')}${tile_(WEBSITE_URL, 'web.png', 'Ember Leaf Games website')}
      </p>
    </div>
    <div style="background:#2e2b5e;color:#e8dcc3;padding:12px 20px;font-family:Arial,sans-serif;font-size:12px;text-align:center">
      You're getting this because you signed up at emberleafgames.com. Don't want these? Reply "unsubscribe" and we'll take you off the list.
    </div>
  </div>
</div>`;
  const text = "Welcome to the Syndicate, pal.\n\n" +
    "Thanks for signing up! You're now on the inside track to steal your Early Bird copy of Critter Crimes: A Central Park Syndicate.\n\n" +
    "You've evaded the Bark Ranger, spent a little time in the clink, and you're ready for the big score. Follow us on Kickstarter Today: " + KICKSTARTER_URL + "\n\n" +
    "What happens next? We'll email you when the Kickstarter is about to launch, so you can grab the early-bird pledge before it's gone. No spam; just big news, sneak peeks, and the occasional pun.\n\n" +
    "Want to experience Critter Crimes even before you get your little mitts on it? Interact with it live with our new 3D game portal: " + PORTAL_URL + "\n\n" +
    "Got a question, or want to playtest? Just hit reply. It comes straight to me.\n\n" +
    "Capisce?\nBrian Picarillo\nEmber Leaf Games, Maine\n\n" +
    "Instagram: " + INSTAGRAM_URL + "\nDiscord: " + DISCORD_URL + "\nFacebook: " + FACEBOOK_URL + "\nWebsite: " + WEBSITE_URL + "\n\n" +
    "You're getting this because you signed up at emberleafgames.com. Don't want these? Reply \"unsubscribe\" and we'll take you off the list.";
  MailApp.sendEmail({ to: email, subject: WELCOME_SUBJECT, body: text, htmlBody: html, name: 'Ember Leaf Games', replyTo: 'emberleafgames@gmail.com' });
}

// Run this from the editor to send yourself a test copy.
function testWelcomeEmail() {
  sendWelcome_('emberleafgames@gmail.com');
}

// ---------- Unsubscribe handling (added 2026-12-13) ----------
// Runs every Sunday around 8 PM Eastern. Finds replies that say "unsubscribe",
// writes the date into column D ("Unsubscribed") for that address, and labels the
// Gmail thread "CC Unsubscribed" so it isn't handled twice.
// Only the reply's own text is checked, not the quoted welcome email underneath
// (which itself contains the word "unsubscribe").

const UNSUB_LABEL = 'CC Unsubscribed';
const UNSUB_COL = 4; // column D

function processUnsubscribes() {
  const label = GmailApp.getUserLabelByName(UNSUB_LABEL) || GmailApp.createLabel(UNSUB_LABEL);
  const me = Session.getEffectiveUser().getEmail().toLowerCase();
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  // Only replies to the welcome email, or emails whose subject says unsubscribe. Newsletters are ignored.
  const query = 'unsubscribe -from:me -label:"' + UNSUB_LABEL + '" newer_than:60d (subject:"Welcome to the Gang" OR subject:unsubscribe)';
  const threads = GmailApp.search(query, 0, 100);
  const onList = listAddresses_(sheet);
  const done = [];
  threads.forEach(t => {
    let hit = false;
    t.getMessages().forEach(m => {
      const from = fromAddress_(m.getFrom());
      if (!from || from === me || !onList.has(from)) return;
      const own = ownText_(m.getPlainBody());
      if (/\bunsubscribe\b/i.test(own) || /\bunsubscribe\b/i.test(m.getSubject().replace(/welcome to the gang/i, ''))) {
        markUnsubscribed_(sheet, from);
        done.push(from);
        hit = true;
      }
    });
    if (hit) t.addLabel(label);
  });
  console.log('Unsubscribed this run: ' + (done.length ? done.join(', ') : 'none'));
  return done;
}

// The part of a reply the person actually typed: stops at the quoted original.
function ownText_(body) {
  const lines = String(body || '').split(/\r?\n/);
  const out = [];
  for (const line of lines) {
    if (/^\s*>/.test(line)) break;
    if (/^\s*On .+wrote:\s*$/i.test(line)) break;
    if (/^\s*-{2,}\s*Original Message/i.test(line)) break;
    if (/^\s*From:\s/i.test(line) && out.length) break;
    if (/Welcome to the Syndicate, pal/i.test(line)) break;
    out.push(line);
  }
  return out.join('\n');
}

function fromAddress_(from) {
  const m = String(from || '').match(/<([^>]+)>/);
  return (m ? m[1] : String(from || '')).trim().toLowerCase();
}

function markUnsubscribed_(sheet, email) {
  const last = sheet.getLastRow();
  if (last < 1) return;
  const vals = sheet.getRange(1, 2, last, 1).getValues();
  const hdr = vals.findIndex(r => String(r[0]).trim().toLowerCase() === 'email');
  if (hdr >= 0 && !sheet.getRange(hdr + 1, UNSUB_COL).getValue()) sheet.getRange(hdr + 1, UNSUB_COL).setValue('Unsubscribed');
  let found = false;
  vals.forEach((r, i) => {
    if (String(r[0]).trim().toLowerCase() === email) {
      const cell = sheet.getRange(i + 1, UNSUB_COL);
      if (!cell.getValue()) cell.setValue(new Date());
      found = true;
    }
  });
}

function listAddresses_(sheet) {
  const last = sheet.getLastRow();
  if (last < 1) return new Set();
  return new Set(sheet.getRange(1, 2, last, 1).getValues().map(r => String(r[0]).trim().toLowerCase()).filter(e => e.includes('@')));
}

// One-time cleanup of the 2026-12-13 test run that scanned the whole inbox.
function cleanupFirstUnsubscribeRun() {
  const label = GmailApp.getUserLabelByName(UNSUB_LABEL);
  let unlabeled = 0;
  if (label) {
    let threads;
    while ((threads = label.getThreads(0, 100)).length) { label.removeFromThreads(threads); unlabeled += threads.length; }
  }
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  const last = sheet.getLastRow();
  let removedRows = 0, cleared = 0;
  for (let r = last; r >= 1; r--) {
    const src = String(sheet.getRange(r, 3).getValue());
    if (src === 'unsubscribe reply (not on list)') { sheet.deleteRow(r); removedRows++; continue; }
    const d = sheet.getRange(r, UNSUB_COL).getValue();
    if (d instanceof Date && d.getTime() >= new Date('2026-12-13T13:40:00Z').getTime()) { sheet.getRange(r, UNSUB_COL).clearContent(); cleared++; }
  }
  console.log('Unlabeled threads: ' + unlabeled + ', removed rows: ' + removedRows + ', cleared unsubscribe dates: ' + cleared);
}

// Use this when sending to the list later: everyone signed up, minus unsubscribes and duplicates.
function activeSubscribers() {
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  const last = sheet.getLastRow();
  if (last < 1) return [];
  const rows = sheet.getRange(1, 2, last, UNSUB_COL - 1).getValues();
  const out = new Set(), gone = new Set();
  rows.forEach(r => {
    const e = String(r[0]).trim().toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e)) return;
    if (r[UNSUB_COL - 2]) gone.add(e); else out.add(e);
  });
  return [...out].filter(e => !gone.has(e));
}

// Run once from the editor: sets the Sunday 8 PM Eastern check (replaces any older one).
function installUnsubscribeTrigger() {
  ScriptApp.getProjectTriggers()
    .filter(t => t.getHandlerFunction() === 'processUnsubscribes')
    .forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('processUnsubscribes')
    .timeBased().onWeekDay(ScriptApp.WeekDay.SUNDAY).atHour(20).nearMinute(0)
    .inTimezone('America/New_York').create();
  console.log('Weekly unsubscribe check set: Sundays ~8 PM Eastern');
}

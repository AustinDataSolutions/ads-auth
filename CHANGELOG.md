# Changelog

Releases are tagged `vX.Y.Z`. A release whose entry carries the line **Disclosure: affected** changes
what consuming apps store, log, transmit, or retain; each app must update its own data-handling
document (`DATA_HANDLING.md` or equivalent) in the same commit that bumps to that release.
Entries without the marker need no disclosure change.

## v1.12.0 (2026-12-23)

Disclosure: unaffected.

- `ui.ads_apps.ADS_TOOLS` lists **Topic Builder** (`https://topic-builder.onrender.com/`), last, so
  the "Other tools from ADS" sidebar section links to it. The other names, addresses and their order
  are unchanged.
- **Icons instead of emojis** in the sidebar: the first item of each `ADS_TOOLS` entry is a Material
  icon (`:material/name:`), and so are the icons of the "Usage statistics" and "About this app"
  links, the one on the sign-in screen included. All are drawn in the same quiet gray
  (`ui.with_icon`), and so is the icon "Manage users" already had, which now stands after the
  section's arrow instead of in its place.
- An app's test that compares the labels of those links or of that section needs the new text
  (`ui.gate.REPORTS_LINK`, `ui.gate.ABOUT_LINK`, `ui.admin.MANAGE_USERS`): the icon is now part of the
  label. One that expects a line of the list to start with the entry's icon needs `ui.with_icon` too.
- **Streamlit 1.67: a full store of disconnected sessions frees memory again.** When more sessions
  are held than Streamlit keeps (128), it drops the oldest; on 1.67 that session's uploaded files and
  prepared downloads stayed in memory until the server restarted. `ui.reconnect` now shuts it down
  there too, as it does on earlier versions. Sessions whose hold ends were always released.
- The package's own tests also run in an app's venv and on Streamlit 1.52.2: three of them failed
  there because of how the tests were written, not because of the package.

## v1.11.0 (2026-11-24)

Disclosure: unaffected. Nothing new is stored, logged, or sent; the Usage statistics page reads the
same rows and shows them differently.

- **The date range says what it covers.** A line under the filters reads "Showing Nov 10, 2026 to
  Nov 24, 2026 (15 days, Eastern time). Every chart, table and download below covers these dates",
  with the accounts left out. The From and To boxes read month/day/year (`MM/DD/YYYY`; they were
  `YYYY/MM/DD`, and a date typed the American way was refused without a word), carry a hint, and
  their calendars ring today's date (`reports.today_css`).
- **Every download follows the date range**, the event log included; it used to hold every stored
  event whatever the range. `combined_events_rows` takes optional `start` and `end`.
- **Downloads renamed**: "Aggregates" is **Activity by period** (`usage-by-period-<date>.xlsx`),
  "Per user" is **Activity by user** (`usage-by-user-<date>.xlsx`), "All events" is **Event log**
  (file name unchanged). Each button has a hint and a caption under them says what each file holds.
  Activity by period has one sheet each for **Daily**, **Weekly** and **Monthly**, newest first,
  without the `period_type` column, so each sorts and filters alone (`reports.xlsx_sheets`,
  `period_header`, `period_rows`).
- **Activity by user** has **Last activity** (the table and the download) and **Last login** (the
  download only): the most recent on record for the account, whatever the range (`last_login`,
  `last_activity` in the file; `UserRow.last_login`, `.last_activity`, `.total`; `reports.last_seen`). Rows are the
  busiest account first. An account whose only rows in the range are never counted (a failed
  sign-in, a sign-out, a password reset) is no longer listed with a row of zeros.
- **Weekly activity chart**: the legend is drawn under the plot as a centred, wrapping row, every
  name in full, busiest account first (colours follow that order; more than eight accounts use a
  twenty-colour set). Drawn with Altair (`reports.weekly_chart`, `legend_html`, `series_colors`;
  `st.altair_chart`) instead of `st.line_chart`, and still zooms the dates on scroll, pans on drag
  and resets on double-click. A range of 13 weeks or fewer gets one tick and one dot per week, so a
  single week shows something.
- **Exclude accounts** lists deleted accounts that still have history (`reports.event_usernames`),
  so their activity can be left out.
- **Daily, weekly and monthly active users** are three tabs under one "Active users" heading.

## v1.10.0 (2026-11-20)

Disclosure: affected. Self-service password reset. When an app sets `mail` and `public_url`:

- Each account has an optional **email address**, used only for reset links. Schema v3 fills it in
  from the username where the username is an address; administrators set it in Manage users or
  with `set-email`. It is shown to administrators.
- A **reset request** stores the account, a SHA-256 fingerprint of the link (never the link
  itself), the account's session version, and when it was made, expires (30 minutes) and was
  used. Rows are deleted a day after they expire, and are in the daily backups until then.
- The **email** goes through the app's SMTP relay (Brevo for the ADS apps): Brevo receives the
  person's email address, their name and username, and the link.
- Two new usage events, owned by the package: `reset_link_sent` (attributed to the account) and
  `password_reset`. A request that matches no account, or an account without an email, records
  nothing. Each event also gives one server-log line, like the others.
- Two new admin-log actions: `name_changed` and `email_changed` (whether an email was set or
  removed, never the address).
- The link carries the token in the address (`?reset=...`). The app removes it from the address bar
  at once, but the hosting service's request log records the first request; that is why the link
  works once and only for 30 minutes.

An app that adopts this release should say so, for example:

> **Password reset by email.** If you forget your password, the sign-in screen can email you a link
> to choose a new one. Your account's email address (your username, if it is an address) is stored
> for this and shown to the administrator. When you ask for a link, the app records that it sent
> one and keeps a fingerprint of the link, never the link itself, for a day after it expires; the
> email is sent through Brevo, our email provider, which receives your address, your name and the
> link. Asking for a link changes nothing until you use it.

- Sign-in screen: **Forgot your password?** (only when `settings.password_reset_enabled`), the
  request screen (username or email), the same "Check your email" message whatever was typed, the
  page the link opens (new password twice), "Password changed", and "expired or already used"
  with "Send a new link". At most three links per account per hour; a newer link, any password
  change, admin reset, role change, rename, deactivation, or email change ends an older one. Lookup
  is by username, then by email when exactly one active account has it.
- Manage users: **Change role** is now **Edit account** (name, email, role in one save; only a role
  change signs the person out). **Add user** has an Email field, filled from an address username
  when left blank. The user list reads "Name (username)", and its status line says when an account
  has no email.
- CLI: `set-email <username> [email]` (no address removes it), `create-user --email`, and an email
  column in `list-users`. `rename-user` moves an email that was the old username to the new one.
- `AppSettings.mail` and `AppSettings.public_url`; `mail_from_environ` and `public_url_from_environ`
  (`APP_URL`, else `RENDER_EXTERNAL_URL`). `mail_from_environ` refuses a half-set configuration.
  Preflight prints `password_reset=on|off`.
- New modules `ads_auth.resets`, `ads_auth.mail`, `ads_auth.ui.reset`; `User.email`;
  `UserStore.set_email`, `find_for_reset`, `set_password`; `admin.edit_account`.
  `maintenance.run_once` reports `resets_pruned`. The package owns session keys starting
  `auth_reset_`.

## v1.9.0 (2026-11-20)

Disclosure: unaffected. Nothing new is stored, logged, or sent. Renaming an account changes the
name its usage events are filed under, which is the same account name the disclosures already
describe.

- `manage.py rename-user <username> <new_username>`: changes the sign-in name. The password, role,
  and display name stay; the account is signed out everywhere (its sessions and sign-in cookies
  end), so the person signs in again with the new name. Its usage events and any lockout state move
  to the new name, so the Usage statistics tables and chart show one person, not two. The admin log
  is left as written. If the old name is in `usage_exclude_users`, the command says to update it.
- `UserStore.check_rename` and `UserStore.rename_user`.
- **Apps with their own per-user data.** `cli.main(..., on_rename=hook)` and `Cli(on_rename=...)`:
  `hook(settings, user, new_username)` runs after the rename is checked and before it is made, and
  may return a line to print; if it raises, the account keeps its old name. An app that files data
  under a username (Themes Explorer's saved sessions: the folder name and the encryption are both
  tied to it) must pass one before telling operators to use `rename-user`; otherwise that data is
  left under the old name, and a clean-up that removes data of unknown accounts would delete it.

## v1.8.0 (2026-11-20)

Disclosure: unaffected in what is stored, logged, or sent. The chart now shows each account's
recorded actions per week, which the per-user table and the downloads already showed as totals. An
app whose disclosure describes the chart as weekly sign-ins should say weekly activity instead, for
example "a chart of each account's activity each week".

- The Usage statistics chart is **Weekly activity by user**: per account per week, every sign-in
  plus every event that counts toward an active user (`settings.activity_events`, all of the app's
  events by default). Sign-outs and failed sign-ins are not counted. The y-axis reads "Actions".
  The apps expect about one sign-in a week, so a sign-ins chart was mostly flat.
- The chart comes first, straight after the date range and excluded accounts, above the tables.
- The per-user table is renamed **Activity by user (whole period)**. Its download keeps its name.
- New `usage.reports.activity_by_user_by_week(conn, start, end, exclude, *, events, activity, weeks)`
  and `ui.reports.render_activity_chart`. `logins_by_user_by_week` and `render_logins_chart` stay
  for apps that call them.

## v1.7.0 (2026-11-20)

Disclosure: affected. The database has a new table, the admin log, with one row for each account
change an administrator makes from the sidebar: when, which administrator, what was done (account
created, password reset, role changed, deactivated, reactivated, deleted), to which account, and
for a role change the old and new role. It never holds a password. Rows are deleted after 13
months, like usage events, and are in the daily backups. Only administrators see it, on the Usage
statistics page; managers do not, and it is not in the downloads. The server log gets one line per
change with the administrator's account name and the action, not the account acted on, at INFO
through the `ads_auth.admin` logger. Like v1.5.1's usage-event lines, it reaches the server log only
if the app configures a logging handler at INFO; check before saying so in the disclosure. An app
that adopts this release should add a row for the admin log, for example:

> **Account changes by the administrator.** When the administrator adds, resets, changes the role
> of, deactivates, reactivates or deletes an account in the app, the app records the time, the
> administrator, what was done, and to which account (for a role change, the old and new role).
> Passwords are never recorded. Kept 13 months, then deleted automatically. Only the administrator
> sees it.

- **Manage users** in the sidebar, for administrators only, collapsed until opened, below Change
  password. Four tasks: Reset password, Add user (name, username, role), Change role, Delete user.
  Each picks the account from a list that shows its role, last sign-in, and whether it is locked
  out, deactivated, or waiting on a temporary password. The administrator's own account is not
  listed.
  - A reset, a new account, and a reactivation each give a random temporary password, shown once in
    the sidebar with a copy button until Done is clicked, and changed by the person at their next
    sign-in (the existing 90-day temporary-password rule). A reset also signs the account out
    everywhere and clears a lockout.
  - Delete opens a dialog. **Delete permanently** stays disabled until the username is typed;
    **Deactivate instead** turns the account off and can be undone.
  - A deactivated account is marked "(deactivated)" in the list; choosing it shows **Reactivate**,
    which turns it back on with a new temporary password so its old one stays dead.
- **Admin actions** table at the end of the Usage statistics page, for administrators only.
- New `ads_auth.admin`: `create_account`, `reset_password`, `change_role`, `deactivate`,
  `reactivate`, `delete_account` (each takes the acting administrator and refuses their own
  account, non-administrators, and the local-development user), `record`, `recent`, `prune`. New
  `ads_auth.ui.admin.render_manage_users`, called by `render_sidebar`; apps need no change.
  `UserStore.is_locked(username)`.
- Schema version 2 adds `admin_actions(ts_utc, admin, action, account, detail)`. Migrations run at
  startup as before. `maintenance.run_once` prunes it and reports `admin_pruned`.
- The sidebar's and sign-in screen's About link now reads **About this app** (it no longer fits the
  sidebar). Apps that give their About `st.Page` the long title should shorten it to match.
- The package owns the session keys starting `auth_admin_`; apps leave them alone. The temporary
  password waiting for Done is held in the session's memory only, and is dropped with the rest of
  the session at sign-out.
- Not changed: operator commands on the command line (`set-password`, `set-role`, `delete-user`, and so
  on) do not write to the admin log.

## v1.6.1 (2026-11-12)

Disclosure: unaffected. Nothing new is stored, logged, or sent. While a sign-out is in progress the
page's session holds one more flag, which is removed when the sign-out is done.

Signing out, and the two other places that empty a session (a session found expired or revoked, and
a successful sign-in), now hold up when a second run of the page overlaps them. Streamlit starts
the next run the moment the browser asks for one and stops the run in progress at its next
`st.session_state` access, inside a widget callback too; until then both runs work on the same
session.

- A sign-out that is cut off partway is finished by the next run. Before, a request arriving while
  the Log out callback ran stopped it wherever it was: before anything was removed (the account
  stayed signed in, with a `logout` event recorded), partway (the page then ran on half a session
  and could fail with a missing key), or after the session was empty but before the cookie was
  refused (the next run signed the account back in from the connection's cookie). `logout` now
  writes `auth_sign_out_pending` first, and `current_user` (so `require_login` too) finishes a
  pending sign-out before anything else. A request that overtakes the click before that flag is
  written leaves the account signed in and records no event.
- The cookie the connection arrived with is refused before the session is emptied, not after, so a
  run that reaches the gate in between is not restored from it.
- `clear_protected_state` no longer calls `st.session_state.clear()`, which stops silently at the
  first entry that another run removed first and fails outright when another run adds one while the
  entries are being listed. It now tolerates both, lists the session again until nothing is left,
  gives up after ten rounds on a run that keeps writing entries back, and drops the keys that make
  a session signed in last and regardless. It keeps `auth_cookie_blocked`.
- Fixed: after one account signed out and another signed in on the same page without a reload, the
  sign-in removed the block on the connection's cookie, which still named the first account and was
  still valid. If the second account's session was then revoked (a password reset, a deactivation),
  the page signed the first account back in. The block now lasts for the life of the session. One
  visible difference: when a session on such a connection ends, the browser's own cookie is cleared
  on the next reload, not at once.
- The instruction that tells the browser to set or drop the cookie is drawn before it is taken off
  the session, not after. Drawing is a point where a superseded run stops, and the instruction was
  then lost: after a sign-out the browser kept the cookie, and a reload signed the account back in.
- The package now owns a third session key, `auth_sign_out_pending` (`gate.SIGN_OUT_PENDING`),
  with `auth_cookie_action` and `auth_cookie_blocked`. Apps leave it alone.
- Not changed, because the package cannot: a run of the app's own that is still working when the
  session is emptied can find an entry gone, and can write into the signed-out session afterwards.
  What it writes is dropped at the next sign-in or when the session ends. A page that does not call
  the gate (the About page) does not finish a sign-out that was cut short; the next page that calls
  it does.

## v1.6.0 (2026-11-11)

Disclosure: unaffected. The chart shows sign-in counts the page's tables already show; nothing new
is stored, logged, or sent.

- The Usage statistics page has a line chart of weekly sign-ins per account, one line per account,
  for the weeks in the selected date range (the most recent 52 at most), with the excluded accounts
  left out. `usage.reports.logins_by_user_by_week(conn, start, end, exclude, weeks=52)` returns the
  week starts and the per-account counts; `ui.reports.render_logins_chart` draws it.
- The page's order is now: who has the app open, Per user, Daily active users, Weekly active users,
  the weekly sign-ins chart, Monthly active users, Downloads. The downloads are unchanged.

## v1.5.2 (2026-11-11)

Disclosure: affected, narrower. Managers no longer see who has the app open: the Usage statistics
page shows them only how many other people have it open (and how many pages are on the sign-in
screen), with no names, no page states, no hold window, and no deploy warning. Administrators keep
the detailed notice. An app that adopts this release should say that managers see a count and the
administrator sees who, for example:

> Managers see how many other people have the app open at the moment; the administrator also
> sees who, so a restart doesn't catch anyone by surprise.

- `ui.reports.render_open_sessions(..., detailed=False)`: the quiet count. `render` passes
  `detailed=user.has_role("admin")`. With no one else on, managers get a caption instead of the
  green banner.

## v1.5.1 (2026-11-11)

Disclosure: affected. Every recorded usage event now also goes to the server log as one line
with the account name and the event type, the same two values the usage events table holds, so an
operator reading the log can see who signed in, signed out, or did one of the app's recorded
actions. A failed sign-in for a name that matches no account is logged with no name, as before.
Nothing new is stored, and the line never holds content. An app that adopts this release should
add the account name and event type to what it says the server log holds, for example:

> The server log also has one line per recorded action, with your account name and the kind of
> action, the same as the usage events table.

- `usage.events.log_event` logs `usage event: <event> by <account>` at INFO through the
  `ads_auth.usage.events` logger after writing the row. Apps that do not want the lines can set
  that logger's level to WARNING.

## v1.5.0 (2026-11-06)

Disclosure: affected. The Usage statistics page's downloads are now Excel workbooks whose second
sheet records who downloaded the file and when, alongside the app and the filters used. Nothing new
is stored in the app's database or logged; the name and time go only into the downloaded file. An
app that adopts this release should say so, for example:

> Downloads from the Usage statistics page are Excel files that also record which manager or
> administrator downloaded them and when, so a shared copy can be traced back to its source.

- The page's three downloads (Aggregates, Per user, All events) are `.xlsx` workbooks instead of
  `.csv` files. The `Data` sheet keeps the CSV's columns and machine headers; period dates are real
  dates. The `About this report` sheet lists the report, the source app (title and `app_name`), who
  generated it, when (Eastern and UTC), the date range, the excluded accounts, the events counted,
  and the ads_auth version. The All events file covers every stored event, as before; its About
  sheet and the button's help now say the page's date range does not apply to it.
- File names keep their pattern with `.xlsx` and date-stamp in Eastern time.
- Text from accounts and settings is always written as text, never as a spreadsheet formula.
- New in `usage.reports`: `xlsx_workbook(header, rows, about)`, `XLSX_MIME`, and the row builders
  `aggregate_rows`, `per_user_rows` and `combined_events_rows`, which the CSV functions now use too.
  New in `ui.reports`: `report_about(...)`. The CSV functions and `manage.py export-events` are
  unchanged.
- New dependency: `openpyxl>=3.1`.

## v1.4.0 (2026-11-05)

Disclosure: affected. The Usage statistics page now shows managers and administrators who has the
app open right now. It is read from the server's memory when the page is shown and is not stored or
logged. An app that adopts this release should say so, for example:

> Managers and administrators can also see who has the app open at the moment, so a restart doesn't
> catch anyone by surprise. That list is read from the server's memory when they look, and is not
> recorded.

- The Usage statistics page opens with who else has the app open on this server: each signed-in
  person's name, whether their page is open, working, or closed and held
  (`server.disconnectedSessionTTL`), and pages still on the sign-in screen. Loud (a warning) when
  anyone else is there, so a restart or deploy doesn't end someone's work unannounced.
  `ui.live_sessions.open_sessions(settings)` reads Streamlit's session manager and returns
  `OpenSession` rows; it returns nothing outside a running server or if Streamlit moves its
  internals.
- A Daily active users table, after the weekly one; the aggregates CSV includes its rows with
  `period_type` `day`. `usage.reports.active_users_by_period` accepts `kind="day"`.
- `AppSettings.usage_since`: the earliest day the page's date range starts on by default (the range
  is still the last twelve months, but never starts before this day). None keeps the old default.

## v1.3.3 (2026-11-02)

Disclosure: unaffected. Restores on newer Streamlit what v1.3.1 already disclosed: a session someone
left is released when its hold ends. Nothing new is stored, sent, or kept.

- `ui.reconnect.keep_sessions_on_reconnect()` also releases disconnected sessions on Streamlit
  releases that keep held sessions in Streamlit's own `TTLCache` instead of cachetools' (1.66 does).
  Before, it logged "Streamlit's session storage changed" there and held each session's files until a
  restart. `SESSION_CACHE_TYPES` lists the cache classes it handles; any other storage is left to
  Streamlit, as before.

## v1.3.2 (2026-10-30)

Disclosure: unaffected. Display only.

- The Usage statistics tables size themselves with `width="stretch"` instead of
  `use_container_width=True`, which Streamlit deprecated (removal after 2025-12-31) and warned about
  on every render.

## v1.3.1 (2026-10-29)

Disclosure: affected. A session whose connection closed is now released when Streamlit's hold on it
(`server.disconnectedSessionTTL`) ends, plus up to a minute: its uploaded files and prepared
downloads leave the server's memory then. Before, Streamlit forgot the session but kept those in
memory until the server restarted. An app that adopts this release should say how long a session
someone left is kept, for example:

> If you close the page or lose your connection, your upload and results stay in the server's
> memory for up to N minutes, so a page that reconnects can carry on, and are then discarded.

- `ui.reconnect.keep_sessions_on_reconnect()` also replaces the cache in Streamlit's
  `MemorySessionStorage` with one that shuts each session down (`AppSession.shutdown()`) when it
  expires or is evicted. It checks once a minute on the server's event loop. Requires
  `cachetools>=5.4`, whose `TTLCache.expire()` returns what it removed.

## v1.3.0 (2026-10-29)

Disclosure: unaffected. Nothing new is stored, sent, or kept: the session a reconnecting tab gets
back was already held in memory; before, the tab just could not reach it.

- `ui.reconnect.keep_sessions_on_reconnect()` lets a browser tab whose connection dropped rejoin
  its own session. Without it, a page that reconnects before the server has noticed the old
  connection is gone (a sleeping laptop behind Render's proxy, for example) gets a new, empty
  session, and the old one, upload and results included, stays in memory where nothing can reach
  it. With it, the old connection is closed and the page keeps its session; the server logs
  "A browser tab reconnected and rejoined its session." Call it once at the top of the app's
  router. It patches Streamlit's `WebsocketSessionManager.connect_session` and leaves Streamlit's
  behavior in place for any connection it does not recognise.

## v1.2.1 (2026-10-28)

Disclosure: unaffected.

- `ui.gate.restored_from_cookie(st)` says whether the sign-in cookie, rather than the sign-in form,
  signed the current session in. That covers a reload, a new tab, and a browser that reconnected
  after the server restarted or dropped its connection. Such a session starts empty, so an app can
  tell the person that earlier uploads and results are gone. Without this, a file name left in the
  page's upload box looks loaded when it is not. It is stored in session state under the new key
  `auth_restored_from_cookie`, set only by a cookie restore and cleared by a form sign-in or sign-out.

## v1.2.0 (2026-10-26)

Disclosure: affected. Each app that adopts this release and sets the cookie secret must add the
following to its data-handling document (and refresh its "Last updated" date), in its own words
if it prefers, keeping the facts:

> When you sign in, the app places one cookie in your browser so that reloading the page or
> opening the app in a new tab within the next eight hours does not sign you out. The cookie
> holds your account's internal number, a version number that changes whenever your password is
> reset or changed, the time you signed in, and a signature that lets the app check those values.
> It holds no password and no name. It expires eight hours after you signed in, is removed when you
> sign out, and is sent only to this app.

- Staying signed in across a browser reload. After an actual sign-in the gate asks the browser to
  keep an HttpOnly, SameSite=Lax cookie named `ads_auth_session` holding a signed token
  (`ads_auth.tokens`: account id, `session_version`, sign-in time, HMAC-SHA256 signature). A new
  Streamlit session that arrives with that cookie (`st.context.cookies`) is restored silently:
  same account, same sign-in time, so the eight-hour lifetime still counts from the sign-in and a
  password reset, a password change by the person, or a deactivation still ends it on the next
  run. A restore logs no event; `login` is logged only for a sign-in through the form. Sign-out
  clears the cookie and refuses to restore from it again on that connection; a cookie that is
  expired, revoked, or not signed with the app's secret is cleared and the sign-in screen shows
  (with "Your session ended" when it was once valid). A password change re-issues the cookie with
  the new version.
- `AppSettings.cookie_secret` (new, default empty, at least 32 characters, never in `repr`) signs
  the token; empty keeps the old behaviour, so an app that sets nothing sees no change.
  `cookie_secret_from_environ(environ)` reads `ADS_AUTH_COOKIE_SECRET`, else
  `STREAMLIT_SERVER_COOKIE_SECRET` (already present on the hosted services). The derived signing
  key is purpose-specific, so sharing Streamlit's secret is safe. `AppSettings.cookie_enabled`
  says whether the feature is on; preflight prints `stay_signed_in=on|off`.
- How the cookie is set. Streamlit offers no way to set a cookie from a script, and an HttpOnly
  cookie can only come from an HTTP response, so `ads_auth.ui.cookie` registers one route on the
  running server the first time it is needed, `POST <baseUrlPath>/_ads_auth/cookie`, and draws a
  zero-height iframe whose script calls it once (with a custom request header, so a cross-site
  form cannot). The route verifies the token's signature before setting the cookie; `Secure` is
  added when the request came over HTTPS directly or via `X-Forwarded-Proto`. The server object
  is reached through Streamlit's session client, which is not public API: Streamlit 1.37 to 1.57
  serve through Tornado (`Application.add_handlers`), 1.58 and newer through Starlette
  (`app.router.routes`). Both are implemented and tested (Tornado on 1.45.1, 1.50.0, 1.52.2;
  Starlette on 1.66.0). On a Streamlit whose server the package does not recognise, sign-in works
  as before, a reload shows the sign-in screen, and one warning is logged.
- `ui.gate.remember_session(st, settings, now=False)` re-issues the cookie for the session in
  session state; `ui.account` calls it after a password change. New session keys
  `auth_cookie_action` and `auth_cookie_blocked`. `current_user` is unchanged and never reads the
  request; only `require_login` restores.

## v1.1.3 (2026-10-26)

Disclosure: unaffected.

- `ui.gate.render_sidebar` takes an optional `confirm_leave` callable. While it returns True (the
  screen holds uploads or edited text that a page change would discard), the Usage statistics and
  About links are drawn as buttons that only record the chosen page in
  `session_state[PENDING_PAGE]` instead of navigating. The new `ui.gate.confirm_navigation(st,
  settings, message)` then opens a dialog with the app's message, "Do you still wish to proceed?",
  and the buttons "Go back" and "Proceed" (`st.switch_page` to the chosen page). Closing the dialog
  any other way counts as "Go back". Apps that pass nothing see no change.
- Requires Streamlit 1.52 or newer (the dialog's `on_dismiss` hook).

## v1.1.2 (2026-10-23)

Disclosure: unaffected.

- `ui.ads_apps.render_other_ads_tools` adds a portable sidebar section linking to Automatic Audit,
  Rules Finder, Report Summarizer, and Themes Explorer. Each link has a plain emoji, a bold app
  name, and no underline. Streamlit apps can call the helper after their own sidebar content.

## v1.1.1 (2026-10-19)

Disclosure: unaffected.

- `UserStore.import_from_sqlite` and the `import-users` command accept a source database in this
  package's own schema (a `users` table) as well as the Flask-style `user` table they read before.
  The `users` table is tried first, then `user`; a source with neither fails with a message naming
  both. Dry run, allow list, no overwrite and no role inheritance are unchanged, so accounts can
  now be copied between two apps that both use this package.

## v1.1.0 (2026-10-19)

The usage event vocabulary is app-supplied. The package owns three core names, `login`,
`login_failed`, and `logout`; every other name is declared by the app.

- `AppSettings` gains `events` (the app's event names, lowercase slugs, in display order),
  `activity_events` (the subset that counts toward active users; default all of `events`), and
  `definitions` (optional Markdown replacing the generic caption on the statistics page).
  Validation rejects names that are not lowercase slugs, duplicates, core names, and activity names
  not in `events`. `all_events` and `all_activity_events` give the full sets including the core names.
- `usage.events.log_event` takes `allowed`, the names it accepts beside the core ones;
  `ui.gate.log` passes `settings.events`. The constants `EVENTS` and `ACTIVITY_EVENTS` are gone,
  replaced by `CORE_EVENTS` and `CORE_ACTIVITY_EVENTS`.
- `usage.reports`: `PeriodRow` and `UserRow` carry `logins` plus `counts`, one entry per declared
  event, instead of fixed `searches` and `uploads` fields. `active_users_by_period` takes `events` and
  `activity`; `per_user_totals`, `aggregate_csv`, and `per_user_csv` take `events`. CSV headers follow:
  `period_type,period_start,period_end,active_users,logins,<one column per event>,complete` and
  `username,logins,<one column per event>`. `AGGREGATE_HEADER` and `PER_USER_HEADER` became the
  functions `aggregate_header(events)` and `per_user_header(events)`. `combined_events_csv` is
  unchanged: any name fits the four-column export.
- `ui.reports`: one count column per declared event, labelled from the name (`library_refresh` ->
  "Library refreshes"), after Logins. The caption is generic unless `definitions` is set.

Migration: declare the names the app logs on its settings object, for example
`events=("upload", "process", "generate_labels", "summarize_dataset", "summarize_cluster", "download", "tag")`
or `events=("upload_audit_file", "upload_model_tree", "run_audit", "email_results", "download")`.
`log_event` rejects an undeclared name, so a missing declaration fails on first use. Naming
principle: a new name is for a different action, a different artifact, or a different cost (one
model call is one event, logged whenever the call happens, whatever triggered it); repeating an
action or triggering it differently is not a new name; use the same name across apps where the
concept is shared (`upload`, `download`); configuration choices (which provider or model) are not
events. Set `definitions` where the generic caption is not enough, for example to say how repeats
of an action are counted.

Disclosure: unaffected. The package stores nothing new: event rows still hold timestamp, account,
and event type, with the same retention. The vocabulary itself is now each app's responsibility,
so each app's disclosure must list the actions it records, and adding a name to `events` is an
app-side disclosure change in the same commit.

## v1.0.0 (2026-10-19)

First release. Code moved from the first consuming app with these changes:

- The app name is a field on `AppSettings` (`app_name`) instead of a module constant;
  `usage.reports.combined_events_csv` takes it as a required argument.
- The sign-in title, disclosure path, and page registry come from `AppSettings` (`title`,
  `disclosure_path`, `pages`); `ui.about.render` takes the settings object.
- `maintenance.run_once` and `start_background` accept an optional `extra` task for app-specific
  housekeeping, which stays in the app.
- `preflight.run` takes a settings loader instead of reading the app's config module.
- `cli.main` takes `load_settings` and an optional list of app `Command`s for the app's own
  subcommands.

Disclosure: unaffected. Storage, logging, retention, and transmission are identical to the code
that moved: `app.db` with `users`, `login_attempts`, `usage_events`; events hold timestamp, account,
and event type; events are pruned after 13 months; seven daily backups are kept under
`backups/`; nothing is sent to a third party.

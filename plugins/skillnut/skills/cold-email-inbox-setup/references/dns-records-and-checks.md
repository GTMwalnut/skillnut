# DNS records and checks

For the AI only. Exact values per provider, registrar notes, the domain check (Mode A) and the verification pass (Mode D).

## Records per provider

### Google Workspace

| Type | Name | Value | Notes |
|---|---|---|---|
| MX | `@` | `smtp.google.com` | Priority 1. Delete every other MX record. Older setups use the five `aspmx.l.google.com` records; both work. |
| TXT | `@` | `v=spf1 include:_spf.google.com ~all` | Exactly one SPF record per domain. |
| TXT | `google._domainkey` | `v=DKIM1; k=rsa; p=...` from Admin > Apps > Google Workspace > Gmail > Authenticate email | 2048-bit. Different for each domain. Click Start authentication after it is live. |
| TXT | `_dmarc` | `v=DMARC1; p=none; rua=mailto:dmarc@[domain]` | One record only. Edit any existing one. |

### Microsoft 365

| Type | Name | Value | Notes |
|---|---|---|---|
| MX | `@` | `[domain-with-dashes].mail.protection.outlook.com` | Microsoft shows the exact value in the admin center. |
| TXT | `@` | `v=spf1 include:spf.protection.outlook.com ~all` | Exactly one SPF record. |
| CNAME | `selector1._domainkey` | Value from Microsoft Defender > Email authentication > DKIM | Turn on signing after both CNAMEs are live. |
| CNAME | `selector2._domainkey` | Value from the same page | |
| CNAME | `autodiscover` | `autodiscover.outlook.com` | |
| TXT | `_dmarc` | `v=DMARC1; p=none; rua=mailto:dmarc@[domain]` | One record only. |

### Adding a sending tool to SPF

If a sequencer or relay needs its own include, merge it into the one record: `v=spf1 include:_spf.google.com include:[other] ~all`. Two SPF records make SPF fail. Stay under 10 DNS lookups in total.

## Registrar notes

| Registrar | Where DNS lives | Forwarding | Watch out for |
|---|---|---|---|
| GoDaddy | My Products > Domains > [domain] > DNS | Domain settings > Forwarding, Permanent (301), Forward only | Adds `_dmarc` at `p=quarantine` with reports to GoDaddy on purchase; parking A records; Google verification works through "Sign in to GoDaddy" |
| Namecheap | Domain List > Manage > Advanced DNS | Redirect Domain in the same page | Mail settings dropdown must be set to Custom MX or Gmail, or MX records are ignored |
| Cloudflare | DNS > Records | Rules > Redirect Rules (needs a proxied A record) | Keep MX and TXT records unproxied (grey cloud) |
| Squarespace / Google Domains | DNS > Custom records | Website forwarding | Default records may include an old Google MX set; remove duplicates |

For other registrars: find the custom DNS records page and the forwarding page; the records are the same everywhere.

## Domain check (Mode A)

Run for every domain, against two public resolvers (for example 8.8.8.8 and 1.1.1.1). If they disagree, the change is still spreading; say so.

| What | Look up | Reading it |
|---|---|---|
| DNS host | NS | `domaincontrol.com` = GoDaddy, `registrar-servers.com` = Namecheap, `ns.cloudflare.com` = Cloudflare |
| Mail provider | MX | `google.com` or `googlemail.com` = Google; `mail.protection.outlook.com` = Microsoft; anything else = another host or a reseller's SMTP; none = no mail at all |
| SPF | TXT at the root, the record starting `v=spf1` | Missing, more than one, or an include that does not match the MX provider are all faults |
| DKIM | TXT or CNAME at `[selector]._domainkey` | DKIM keys cannot be listed. Try `google`, `selector1`, `selector2`, then `default`, `s1`, `s2`, `k1`, `dkim`, `mail`. None found plus no MX means not set up |
| DMARC | TXT at `_dmarc` | Note the policy and where reports go. A report address at the registrar means a registrar default |
| Website | A at the root | Registrar parking addresses mean forwarding is not set |
| Age | RDAP (`rdap.org/domain/[domain]`, or the registry's RDAP for .com) | Registration date and registrar. Under 30 days old needs the full warm-up |

Commands that work without extra installs:
- Windows PowerShell: `Resolve-DnsName [domain] -Type MX -Server 8.8.8.8`
- macOS or Linux: `dig +short MX [domain] @8.8.8.8`
- Any system: Google's DNS-over-HTTPS JSON endpoint at dns.google, `resolve?name=[domain]&type=MX`

An empty answer with an SOA record means "no such record" (the domain exists, the record does not).

## Verification (Mode D)

Every line must pass before warm-up starts.

| Check | Pass |
|---|---|
| MX | Points to the chosen provider only, on both resolvers |
| SPF | Exactly one record, with the provider's include |
| DKIM | Key found at the provider's selector, and signing turned on in the provider's admin |
| DMARC | One record, `p=none`, reports to an address on the same domain |
| Forwarding | The domain opens the main website with a 301 |
| Authentication | A test email from each inbox to a Gmail address shows SPF PASS, DKIM PASS and DMARC PASS under "Show original" |
| Spam score | A test email scores 9 out of 10 or better on a spam-testing tool such as mail-tester |
| Blacklists | No domain on Spamhaus DBL, SURBL or URIBL |
| Profiles | Every inbox has the right display name, avatar image and signature |
| Sequencer | Every inbox connected, sending and receiving test mail, warm-up on |

If DKIM fails right after setup, wait an hour and check that Start authentication (Google) or signing (Microsoft) was clicked. If SPF fails, look for a second SPF record.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./cards/banner-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./cards/banner-light.svg" />
  <img src="./cards/banner-light.svg" alt="Rythamo Studio: Software and App Engineering" width="100%" />
</picture>

<a href="mailto:vishnuvardhanthe8055@gmail.com?subject=Project%20or%20Audit%20Inquiry">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./cards/cta-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./cards/cta-light.svg" />
    <img src="./cards/cta-light.svg" alt="Contact Vishnu Vardhan M at Rythamo Studio" width="100%" />
  </picture>
</a>

<br />

I run **[Rythamo Studio](https://rythamo.com)**. We cut runaway LLM and SaaS bills and lock down agent tool permissions on accounts our clients own. Outside client audits and migrations, I contribute security/performance fixes to open-source AI and systems repos, build Flutter apps for Google Play, and ship small C/Rust tools.

---

### Open Source Contributions

| Repo | Backing / Scale | PR(s) | What Changed | Status |
| :--- | :--- | :--- | :--- | :--- |
| **[AgentWorkforce/relay](https://github.com/AgentWorkforce/relay)** | YC F26 · Rust · 1.2k★ | [#2621](https://github.com/AgentWorkforce/relay/pull/2621) | Bound session-socket registration & credential lookup to one target instance (TOCTOU fix) | **Merged** (`<3h`) |
| **[boracomet/gocker](https://github.com/boracomet/gocker)** | Go · container CLI | [#13](https://github.com/boracomet/gocker/pull/13), [#14](https://github.com/boracomet/gocker/pull/14), [#16](https://github.com/boracomet/gocker/pull/16), [#17](https://github.com/boracomet/gocker/pull/17) | Wildcard routing, `--json` CLI contracts, exit-code drift tests | **4 Merged** |
| **[zzet/gortex](https://github.com/zzet/gortex)** | Go · code index | [#3487](https://github.com/zzet/gortex/pull/3487), [#3485](https://github.com/zzet/gortex/pull/3485) | Commit-layer reuse under wait; trigram demand on broad globs | **1 Merged · 1 Approved** |
| **[HKUDS/LightRAG](https://github.com/HKUDS/LightRAG)** | Python · RAG | [#3538](https://github.com/HKUDS/LightRAG/pull/3538) | Documentation & warning-message fixes | **Merged** |
| **[aaif-goose/goose](https://github.com/aaif-goose/goose)** | Block / LF AAIF · Rust · 58k★ | [#14659](https://github.com/aaif-goose/goose/pull/14659) | Gated raw `tool.call_json` telemetry behind `capture_message_content()` | Open · `31/31` CI green |
| **[mcp-use/mcp-use](https://github.com/mcp-use/mcp-use)** | YC S25 · TS · 11k★ | [#3377](https://github.com/mcp-use/mcp-use/pull/3377) | Pruned unused OpenAPI `$defs` per tool (98%+ smaller `tools/list`) | Open · `4/4` CI green |
| **[stigmer/stigmer](https://github.com/stigmer/stigmer)** | Cloud / Ent · TS | [#4399](https://github.com/stigmer/stigmer/pull/4399) | `onBeforeSend` pre-send secret-redaction hook for `AgentChat` | Open |
| **[Pomerado/pomerado](https://github.com/Pomerado/pomerado)** | YC F26 · TS · 2k★ | [#1551](https://github.com/Pomerado/pomerado/pull/1551) | Optional total call deadline & shared retry budget across Guardian turns | Open |

---

### Shipped Software & Case Studies

| Product | What it does | Stack | Live |
| :--- | :--- | :--- | :--- |
| **[Rythamo Studio](https://rythamo.com)** | Agent security audits, LLM cost cuts, self-hosted ops stacks | <img src="./cards/icons/typescript.svg" width="18" height="18" alt="TypeScript" title="TypeScript" />&nbsp;<picture><source media="(prefers-color-scheme: dark)" srcset="./cards/icons/nextjs-dark.svg" /><img src="./cards/icons/nextjs-light.svg" width="18" height="18" alt="Next.js" title="Next.js" /></picture> | [rythamo.com](https://rythamo.com) |
| **Think Tank Academy** | Client mobile app built and published on Google Play | <img src="./cards/icons/flutter.svg" width="18" height="18" alt="Flutter" title="Flutter" />&nbsp;<img src="./cards/icons/android.svg" width="18" height="18" alt="Android" title="Android" /> | [Case study](https://rythamo.com) |
| **Rythamo Day** | Offline wellness journal with mood tracking and streaks | <img src="./cards/icons/flutter.svg" width="18" height="18" alt="Flutter" title="Flutter" />&nbsp;<img src="./cards/icons/dart.svg" width="18" height="18" alt="Dart" title="Dart" /> | [Google Play](https://play.google.com/store/apps/details?id=com.rythamo.journal.journal_app) |
| **NewsGram · Ramannapalli** | Local village and community news Android app | <img src="./cards/icons/android.svg" width="18" height="18" alt="Android" title="Android" /> | [Google Play](https://play.google.com/store/apps/details?id=cc.rythamo.newsgram) |
| **Zyro** | Offline habit tracker and task manager | <img src="./cards/icons/android.svg" width="18" height="18" alt="Android" title="Android" /> | [Google Play](https://play.google.com/store/apps/details?id=com.pavanabharath.zyro) |
| **Health Metro** | Healthcare connectivity web platform | <picture><source media="(prefers-color-scheme: dark)" srcset="./cards/icons/web-dark.svg" /><img src="./cards/icons/web-light.svg" width="18" height="18" alt="Web" title="Web" /></picture> | [healthmetro.in](https://healthmetro.in) |
| **VALORIX Hackathon** | Website for a 24-hour national hackathon | <picture><source media="(prefers-color-scheme: dark)" srcset="./cards/icons/nextjs-dark.svg" /><img src="./cards/icons/nextjs-light.svg" width="18" height="18" alt="Next.js" title="Next.js" /></picture> | [hackvalorix.vercel.app](https://hackvalorix.vercel.app) |

### Systems & Open Source

- **[ryth-browser](https://github.com/Rythamo8055/ryth-browser)**: sub-100KB Linux browser shell written in C, GTK3, and WebKitGTK (no Chromium or Electron).
- **[1mb-arcade](https://github.com/Rythamo8055/1mb-arcade)**: 100 arcade games compiled into one sub-1MB binary using C and raylib.
- **[kinetic-typography-kit](https://github.com/Rythamo8055/kinetic-typography-kit)**: HTML canvas text overlays and dual-video text mattes composited with ffmpeg.
- **[remotion-agent](https://github.com/Rythamo8055/remotion-agent)**: Remotion video creation agent split into 5 sub-agents.

---

### About & FAQ

<details>
<summary><strong>Who is Vishnu Vardhan M (Rythamo8055)?</strong></summary>

<br />

Vishnu Vardhan M (`@Rythamo8055`) is a software engineer and founder of **Rythamo Studio** ([rythamo.com](https://rythamo.com)). He builds Flutter and Kotlin apps on Google Play, Next.js web apps, agent security tooling, and small C/Rust desktop utilities. Personal index: [me.rythamo.com](https://me.rythamo.com).

</details>

<details>
<summary><strong>What does Rythamo Studio do?</strong></summary>

<br />

1. **Agent security and token margin audits**: hard per-key spend caps, model routing, prompt caching, and tightened MCP/tool permissions for AI teams spending \$5k+/month on LLM APIs.
2. **SaaS bill rescue and self-hosted ops stacks**: migrating teams off monthly SaaS rent onto open-source tools on accounts they own.
3. **Mobile and web builds**: Flutter and Android apps shipped to Google Play, plus fast Next.js sites.

Capability overview: [Capability Deck (PDF)](https://rythamo.com/rythamo-studio-capability-deck.pdf).

</details>

<details>
<summary><strong>How to get in touch</strong></summary>

<br />

- Studio: [rythamo.com](https://rythamo.com)
- Email: [vishnuvardhanthe8055@gmail.com](mailto:vishnuvardhanthe8055@gmail.com)
- Portfolio and resume: [me.rythamo.com](https://me.rythamo.com) · [Resume PDF](https://raw.githubusercontent.com/Rythamo8055/Rythamo8055/main/resume.pdf)

</details>

---

<p align="center">
  <a href="https://rythamo.com">Rythamo Studio</a> &nbsp;·&nbsp;
  <a href="https://me.rythamo.com">Portfolio</a> &nbsp;·&nbsp;
  <a href="https://linkedin.com/in/vishnu-vardhan8055">LinkedIn</a> &nbsp;·&nbsp;
  <a href="https://raw.githubusercontent.com/Rythamo8055/Rythamo8055/main/resume.pdf">Resume PDF</a> &nbsp;·&nbsp;
  <a href="mailto:vishnuvardhanthe8055@gmail.com">Email</a>
</p>

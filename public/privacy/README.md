# Privacy Policy Center

Public static pages for ForestMusic Android app privacy policies.

These files live under `public/privacy/` so Vite copies them into `dist/privacy/`
unchanged. Apache can serve nested URLs directly (no React Router).

## Live URL structure

| URL | Purpose |
| --- | --- |
| `/privacy/` | Directory of audited app policies |
| `/privacy/hexonica/` | Hexonica RuStore / Ads-era policy (English) |
| `/privacy/hexonica/ru.html` | Hexonica RuStore / Ads-era policy (Russian) |
| `/privacy/hexonica/googleplay/` | Hexonica Google Play No Ads policy (English) |
| `/privacy/hexonica/googleplay/ru.html` | Hexonica Google Play No Ads policy (Russian) |
| `/privacy/shiftcalendar/` | Shift Calendar / Мой график смен (English) |
| `/privacy/shiftcalendar/ru.html` | Shift Calendar / Мой график смен (Russian) |
| `/privacy/knitcounter/` | Vyazalnya / Knit Counter (English) |
| `/privacy/knitcounter/ru.html` | Вязальня / Knit Counter (Russian) |
| `/privacy/morse-trainer/` | Morse Trainer / Морзе-тренер (English) |
| `/privacy/morse-trainer/ru.html` | Морзе-тренер / Morse Trainer (Russian) |
| `/privacy/tile/` | Tile Calculator / Калькулятор плитки (English) |
| `/privacy/tile/ru.html` | Калькулятор плитки / Tile Calculator (Russian) |
| `/privacy/tile/googleplay/` | Tile Calculator — Google Play profile (English) |
| `/privacy/tile/googleplay/ru.html` | Калькулятор плитки — Google Play profile (Russian) |
| `/privacy/wallpaper/` | Wallpaper Calculator / Калькулятор обоев — RuStore profile v1.1 (English) |
| `/privacy/wallpaper/ru.html` | Калькулятор обоев — RuStore profile v1.1 (Russian) |
| `/privacy/wallpaper/googleplay/` | Wallpaper Calculator — Google Play profile v1.1 (English) |
| `/privacy/wallpaper/googleplay/ru.html` | Калькулятор обоев — Google Play profile v1.1 (Russian) |
| `/privacy/foundation/` | Concrete & Rebar Calculator / Калькулятор фундамента (English; canonical for Google Play) |
| `/privacy/foundation/ru.html` | Калькулятор фундамента (Russian; preferred for RuStore) |
| `/privacy/foundation/hi.html` | Foundation Calculator (Hindi) |
| `/privacy/foundation/es.html` | Foundation Calculator (Spanish) |
| `/privacy/foundation/pt-BR.html` | Foundation Calculator (Brazilian Portuguese) |
| `/privacy/foundation/de.html` | Foundation Calculator (German) |
| `/privacy/foundation/fr.html` | Foundation Calculator (French) |
| `/privacy/foundation/id.html` | Foundation Calculator (Indonesian) |
| `/privacy/foundation/tr.html` | Foundation Calculator (Turkish) |
| `/privacy/foundation/pl.html` | Foundation Calculator (Polish) |
| `/privacy/foundation/it.html` | Foundation Calculator (Italian) |

| `/privacy/forest-words/` | Forest Words (English; both store profiles) |
| `/privacy/forest-words/ru.html` | Forest Words (Russian) |
| `/privacy/forest-words/uz.html` | Forest Words (Uzbek) |

| `/privacy/mylearn/` | Student Planner: Timetable / Моя учёба (English; both store profiles) |
| `/privacy/mylearn/ru.html` | Моя учёба (Russian) |

Do **not** add placeholder policies for apps whose data collection has not been audited.

## Adding another app (pattern)

1. Audit the app’s actual saves, SDKs, consent and Data Safety answers.
2. Create `public/privacy/<slug>/`:
   - `index.html` — English (or primary) policy
   - `ru.html` — Russian (recommended)
3. Reuse `/privacy/privacy.css` and the same header/footer chrome.
4. Set SEO tags: `<title>`, `meta description`, `link rel="canonical"`,
   `hreflang` alternates, Open Graph.
5. Add a card to `public/privacy/index.html` linking to `/privacy/<slug>/`.
6. Build and verify files exist under `dist/privacy/<slug>/`.
7. Deploy the landing site as usual (owner step — not automatic).

Suggested slug examples: `hexonica`, `nonogram`, `watersort` — kebab-case,
stable, no package name in the path.

## Source of Hexonica text

Technical claims were taken from the audited Hexonica drafts in
`alex1c/conectCellsRustore` (`docs/privacy/`), restyled for this site.
Do not invent new collection claims without evidence.

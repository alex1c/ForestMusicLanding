# ForestMusic Landing

Официальный сайт личного бренда Android-разработчика **ForestMusic**
([forest-music.ru](https://forest-music.ru)).

Статический one-page сайт: портфолио приложений в RuStore и обращения
на разработку Android-приложений под заказ.

## Stack

- Vite
- React 19
- TypeScript
- CSS (без UI-framework)

Роутер не используется — только якорные секции.

## GitHub

Репозиторий — **source of truth** для кода.

GitHub Pages **не используется** и не должен быть включён.
Production hosting — собственный Linux-сервер с Apache.

## Local development

```bash
npm ci
npm run dev
```

## Production build

```bash
npm ci
npm run build
```

Результат: готовый статический сайт в каталоге `dist/`.

## Production preview

```bash
npm run preview
```

Локальный просмотр содержимого `dist/` перед выкладкой на сервер.

## Scripts

| Command | Description |
| --- | --- |
| `npm run dev` | Dev-сервер |
| `npm run build` | Production-сборка в `dist/` |
| `npm run preview` | Локальный просмотр `dist/` |
| `npm run lint` | Oxlint |
| `npm run typecheck` | TypeScript project references check |

## Server DocumentRoot

Production VirtualHost уже настроен на `forest-music.ru`.

```text
/var/www/forest-music.ru/public
```

На сервер выкладывается **содержимое** `dist/`, не папка `dist` целиком:

```text
dist/*
→
/var/www/forest-music.ru/public/
```

После deployment должно получиться:

```text
/var/www/forest-music.ru/public/index.html
/var/www/forest-music.ru/public/assets/...
```

а не:

```text
/var/www/forest-music.ru/public/dist/index.html
```

### Пример rsync

```bash
npm ci
npm run build

rsync -avz --delete \
  ./dist/ \
  user@server:/var/www/forest-music.ru/public/
```

### Пример scp

```bash
npm ci
npm run build

scp -r ./dist/* user@server:/var/www/forest-music.ru/public/
```

### Production deploy (Timeweb via GitHub Actions)

Manual workflow: **Actions → Deploy to Timeweb** (`workflow_dispatch` only).

- Docs + secrets + rollback: [`docs/DEPLOY_TIMEWEB.md`](./docs/DEPLOY_TIMEWEB.md)
- Transfer: `rsync` **without** `--delete`
- Does not auto-deploy on every push

Deployment на сервер выполняется отдельно (GHA manual run) и не запускается
из этого README автоматически.

SPA fallback (`.htaccess`) не требуется: сайт одностраничный без React Router.

Статические политики конфиденциальности лежат в `public/privacy/` и копируются
в `dist/privacy/` как обычные файлы. Прямые URL вида `/privacy/` и
`/privacy/hexonica/` обслуживаются Apache через `DirectoryIndex index.html`
(отдельный SPA rewrite не нужен).

## Privacy Policy Center

Каталог политик: [`public/privacy/`](./public/privacy/).

| URL | Содержание |
| --- | --- |
| `/privacy/` | Список аудированных приложений |
| `/privacy/hexonica/` | Hexonica (EN) |
| `/privacy/hexonica/ru.html` | Гексоника (RU) |
| `/privacy/knitcounter/` | Вязальня / Knit Counter (EN) |
| `/privacy/knitcounter/ru.html` | Вязальня / Knit Counter (RU) |
| `/privacy/morse-trainer/` | Морзе-тренер / Morse Trainer (EN) |
| `/privacy/morse-trainer/ru.html` | Морзе-тренер / Morse Trainer (RU) |

Как добавить ещё одно приложение: см. [`public/privacy/README.md`](./public/privacy/README.md).
Не публиковать заглушки для неаудированных приложений.

## Assets

Логотип:

```text
public/logo.png
public/logo-header.png
```

Иконки приложений:

```text
public/apps/<slug>/icon.webp
```

Скриншоты featured-приложений:

```text
public/apps/<slug>/screen-1.webp
public/apps/<slug>/screen-2.webp
```

Каталог приложений: `src/data/apps.ts`.

## Yandex Metrika

Счётчик: `42579109` (подключается один раз в `index.html`).

Init: webvisor, trackHash, clickmap, ecommerce `dataLayer`,
accurateTrackBounce, trackLinks.

Helper: `src/lib/metrika.ts` → `trackGoal(name)`.

## Contacts

First release: email only.

- Email assembled at runtime in `src/data/contacts.ts`
- Public mailbox: rustore-alex1c / yandex.ru

Config: `src/data/contacts.ts`

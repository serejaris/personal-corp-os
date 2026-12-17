# Старт за 2 минуты

Этот чек-лист работает на Windows, macOS и Linux в любом агенте: Claude Code, Codex, Cursor, Antigravity, OpenCode или Qoder. Читать его целиком необязательно: отдайте ссылку агенту, и он проведёт вас по шагам.

## 1. Отдайте инструкцию агенту

Создайте пустую папку `hq`, откройте в ней агента и вставьте этот промпт:

```text
Проведи меня по инструкции https://raw.githubusercontent.com/serejaris/personal-corp-os/main/SETUP.ru.md
Сначала проверь, есть ли уже штаб (файл hq.json) в этой или родительских папках, и проверь git и gh.
Разверни файлы из templates/hq.manifest.json без симлинков, затем попроси меня назвать одну реальную задачу на сегодня и запиши её.
После каждого шага жди моего ответа. Если что-то не сработало, чини вместе со мной.
```

Если агента ещё нет на компьютере, начните с гайда [Как установить Claude Code](https://sereja.tech/blog/kak-ustanovit-claude-code/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=claude-code).

## 2. Агент проверяет среду и разворачивает папку `hq`

Инструкция для агента:

1. Проверь наличие `hq.json` в текущей папке и выше по дереву. Если штаб уже существует, предложи работать в нём и пропусти создание.
2. Прочитай манифест `https://raw.githubusercontent.com/serejaris/personal-corp-os/main/templates/hq.manifest.json` и запиши все файлы из массива `files` в текущую папку `hq` в кодировке UTF-8 (существующие файлы с правками пользователя не перезаписывай).
3. Проверь установленные инструменты без изменения настроек:

```bash
git --version
gh auth status
```

Клонировать репозиторий `personal-corp-os`, ставить Python или создавать симлинки на этом шаге не нужно: все файлы штаба уже созданы из манифеста.

## 3. Заведите первую реальную задачу

Сразу проверьте систему на живом деле, до заполнения анкеты `me.md`. Напишите агенту одну задачу, которую нужно сделать сегодня.

Агент читает `hq.json` и `AGENTS.md`, записывает задачу в `tasks.md` (уровень `L0`) и предлагает первый шаг. Когда задача появилась в файле, штаб работает. После этого ответьте на три коротких вопроса в `me.md`, чтобы агент запомнил контекст.

## 4. Подключите плагин (по желанию)

Плагин добавляет готовые скиллы `manager`, `daily`, `retro` и `bench-audit`.

В Claude Code:

```bash
claude plugin marketplace add serejaris/personal-corp-os
claude plugin install personal-corp-os@personal-corp-os
```

В Codex:

```bash
codex plugin marketplace add serejaris/personal-corp-os
codex plugin add personal-corp-os@personal-corp-os
```

Для любого другого агента (Cursor, Antigravity, OpenCode, Qoder) скопируйте нужную папку из `skills/` в `hq/.agents/skills/` и проверьте строку в таблице "Скиллы" файла `hq/AGENTS.md`.

## 5. Выложите штаб в приватный GitHub (когда понадобится уровень `L2`)

Этот шаг можно сделать сразу или позже, когда одного файла `tasks.md` станет мало. Выполняйте команды изнутри папки `hq`.

```bash
git init -b main
git add .
git commit -m "init: hq starter"
gh repo create hq --private --source=. --push
gh repo view --json name,isPrivate
```

Перед отправкой убедитесь, что в папке нет файлов с паролями и ключами (`.gitignore` из шаблона уже закрывает `.env*`, ключи и тяжёлые медиа), а `gh repo view` вернул `"isPrivate": true`. После создания репозитория поменяйте в `hq.json` поле `"tasks"` с `"L0"` на `"L2"`.

## Как штаб растёт дальше

- **Задачи (`hq.json` -> `tasks`):** старт в одном файле `tasks.md` (`L0`), затем папка `tasks/` по дням (`L1`), затем GitHub Issues (`L2`).
- **Модели и бенчи:** лёгкий реестр моделей и прогонов лежит прямо в `hq/bench/` (`models.yml`, `runs/index.jsonl`). Запустите скилл `bench-audit`, чтобы агент сам собрал карту доступных харнесов и аккаунтов в `stack/capabilities.md` без секретов.
- **Отдельные направления:** когда срабатывает одно из четырёх ограничений в `hq/AGENTS.md` (тяжёлые файлы крупнее 5–10 МБ, шум в трекере, другие права доступа или свой стек сборки), направление выносится в соседнюю папку `../<отдел>`, а в `hq/AGENTS.md` остаётся одна строка-маршрут.

## Почитать, если захочется

Главы открытой книги без регистрации:

- [Харнесы](https://book.vibecoding.phd/harnesses/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=harnesses): что такое агент и чем отличаются клиенты
- [Агент на компьютере](https://book.vibecoding.phd/agent-on-computer/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=agent-on-computer): как агент работает с локальными файлами
- [Штаб HQ](https://book.vibecoding.phd/hq/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=hq): зачем нужна папка штаба и что в ней лежит
- [Git](https://book.vibecoding.phd/git/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=git): история изменений простыми словами
- [GitHub](https://book.vibecoding.phd/github/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=github): задачи и приватные репозитории в облаке

# Старт за 2 минуты

Этот гайд помогает за пару минут собрать личный штаб: одну закрытую папку на компьютере, из которой любой агент понимает ваши правила и задачи. Подходит для Windows, macOS и Linux в Claude Code, Codex, Cursor, Antigravity, OpenCode или Qoder.

Читать всё целиком необязательно: отдайте ссылку агенту, и он проведёт вас по шагам.

## 1. Отдайте инструкцию агенту

Создайте на компьютере пустую папку `hq`, откройте в ней своего агента и отправьте эту просьбу:

```text
Проведи меня по инструкции https://raw.githubusercontent.com/serejaris/personal-corp-os/main/SETUP.ru.md
Сначала проверь, есть ли уже готовый штаб рядом, и собери стартовую папку сам.
Затем попроси меня назвать одну реальную задачу на сегодня и запиши её.
После каждого шага жди моего ответа. Если что-то не сработало, чини вместе со мной.
```

Если агента ещё нет на компьютере, начните с гайда [Как установить Claude Code](https://sereja.tech/blog/kak-ustanovit-claude-code/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=claude-code).

## 2. Проверьте систему на живой задаче

Вам ничего скачивать и настраивать руками не придётся: агент сам соберёт нужные файлы внутри папки `hq` и попросит назвать одно дело на сегодня.

Назовите реальную задачу. Агент запишет её в список (`tasks.md`) и предложит первый шаг. Когда дело пошло, ответьте на три коротких вопроса о себе в файле `me.md`, чтобы агент помнил ваш контекст в новых чатах.

## 3. Подключите готовые навыки (по желанию)

Когда освоитесь со списком задач, можно подключить плагин со скиллами для ведения дня, недельных итогов и проверки моделей (`manager`, `daily`, `retro`, `bench-audit`).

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

В других клиентах достаточно попросить агента скопировать нужную папку из `skills/` в `hq/.agents/skills/`.

## 4. Сохраните штаб в закрытом облаке (когда понадобится)

Сначала достаточно файлов на диске. Когда захотите резервную копию, работу с другого компьютера или общий трекер задач, попросите агента сохранить папку в закрытый репозиторий на GitHub (защита от случайной отправки паролей и ключей уже встроена в шаблон).

## Как система растёт с вашими делами

- **Задачи растут в три ступени:** сначала один общий список (`tasks.md`), затем отдельные файлы по дням (`tasks/`), затем трекер задач в GitHub Issues. Переходите выше только когда текущий способ начинает теснить.
- **Выбор моделей без догадок:** скилл `bench-audit` сам проверяет, какие агенты и аккаунты у вас уже работают, и помогает сравнивать модели на ваших реальных задачах (результаты хранятся в `hq/bench/`).
- **Отдельные папки под крупные проекты:** пока файлы лёгкие, всё живёт внутри одного закрытого штаба. Выносите направление в соседнюю папку рядом с `hq`, когда появляются тяжёлые видео или архивы крупнее 5–10 МБ, своя большая очередь задач, доступ для других людей или отдельная сборка кода.

## Технические шаги для агента

Этот блок нужен самому агенту (человеку запоминать его не нужно):

1. Найди маркер `hq.json` в текущей или родительских папках. Если штаб уже существует, предложи работать в нём.
2. Если штаба нет, прочитай манифест `https://raw.githubusercontent.com/serejaris/personal-corp-os/main/templates/hq.manifest.json` и запиши файлы из массива `files` в текущую папку `hq` в UTF-8 без симлинков (существующие файлы пользователя не перезаписывай).
3. Проверь наличие `git` (`git --version`) и `gh` (`gh auth status`) без изменения настроек.
4. Запиши первую задачу пользователя в `tasks.md` (режим `"tasks": "L0"` в `hq.json`), затем предложи заполнить 3 блока в `me.md`.
5. Когда пользователь захочет приватный GitHub (уровень `L2`), выполни изнутри `hq` (убедившись, что нет секретов):

```bash
git init -b main
git add .
git commit -m "init: hq starter"
gh repo create hq --private --source=. --push
gh repo view --json name,isPrivate
```

Проверь `"isPrivate": true` и обнови `"tasks"` в `hq.json` с `"L0"` на `"L2"`.

## Почитать, если захочется

Главы открытой книги без регистрации:

- [Харнесы](https://book.vibecoding.phd/harnesses/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=harnesses): что такое агент и чем отличаются клиенты
- [Агент на компьютере](https://book.vibecoding.phd/agent-on-computer/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=agent-on-computer): как агент работает с локальными файлами
- [Штаб HQ](https://book.vibecoding.phd/hq/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=hq): зачем нужна папка штаба и что в ней лежит
- [Git](https://book.vibecoding.phd/git/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=git): история изменений простыми словами
- [GitHub](https://book.vibecoding.phd/github/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=github): задачи и приватные репозитории в облаке

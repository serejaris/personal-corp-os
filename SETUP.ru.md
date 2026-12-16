# Старт за 15 минут

Чек-лист перед практикой. Читать его целиком не нужно: агент пройдёт его с вами сам.

## 1. Отдайте этот файл агенту

Откройте своего агента: Claude Code, Codex, Cursor или любой другой. Вставьте промпт:

```text
Проведи меня по чек-листу https://raw.githubusercontent.com/serejaris/personal-corp-os/main/SETUP.ru.md
Сначала сам проверь, что у меня уже стоит. Потом веди по одному шагу.
После каждого шага жди моего ответа. Если что-то сломалось, чини вместе со мной.
```

Агента ещё нет? Начните с гайда [Как установить Claude Code](https://sereja.tech/blog/kak-ustanovit-claude-code/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=claude-code).

## 2. Проверьте git и GitHub

```bash
git --version
gh auth status
```

- Обе команды ответили без ошибки: у вас Уровень 2, задачи можно вести в GitHub Issues.
- `gh` нет или не хочется сейчас возиться с GitHub: берите Уровень 1. Задачи лежат в папке `tasks/` у вас на диске, GitHub для этого не нужен. Перейти на Уровень 2 можно позже.
- Нет `git`: попросите агента поставить его.

## 3. Поставьте штаб и скилл manager

Сначала скопируйте папку [`templates/hq`](./templates/hq/) к себе, назовите её `hq` и заполните `me.md`. Это ваш штаб.

Потом поставьте `manager` одним из путей.

**Плагин.** В Claude Code:

```bash
claude plugin marketplace add serejaris/personal-corp-os
claude plugin install personal-corp-os@personal-corp-os
```

В Codex:

```bash
codex plugin marketplace add serejaris/personal-corp-os
codex plugin add personal-corp-os@personal-corp-os
```

**Копия скилла.** Скопируйте папку [`skills/manager`](./skills/manager/) в `hq/skills/manager` и добавьте строку `| задачи, синк сессии | skills/manager/SKILL.md |` в таблицу "Скиллы" в `hq/AGENTS.md`. Так агент увидит скилл без плагина. Подойдёт любой агент.

## 4. Проверьте, что всё работает

Откройте агента в папке штаба и скажите:

```text
Прочитай AGENTS.md и заведи первую задачу через manager.
```

Появилась задача в `tasks.md` (или в `tasks/`) либо issue на GitHub: вы готовы к практике.

Для Уровня 2 папка штаба должна быть репозиторием на GitHub: `gh repo create hq --private --source=hq --push`, а в раздел "Очередь и задачи" файла `hq/AGENTS.md` добавьте строку "Задачи лежат в GitHub Issues этого репозитория".

## Почитать, если захочется

Главы открытой книги, без регистрации:

- [Харнесы](https://book.vibecoding.phd/harnesses/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=harnesses): что такое агент и чем они различаются
- [Агент на компьютере](https://book.vibecoding.phd/agent-on-computer/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=agent-on-computer): как агент работает с вашими файлами
- [Штаб HQ](https://book.vibecoding.phd/hq/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=hq): зачем папка штаба и что в ней лежит
- [Git](https://book.vibecoding.phd/git/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=git): история изменений простыми словами
- [GitHub](https://book.vibecoding.phd/github/?utm_source=personal_corp_os&utm_medium=setup_guide&utm_campaign=pc4_launch&utm_content=github): задачи и репозитории в облаке

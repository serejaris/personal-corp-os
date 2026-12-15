---
name: corp-new
description: >-
  Создать или подключить отдел штаба: папку corp-<домен>, правила, словарь,
  скиллы, tasks/ и двустороннюю связь со штабом (при необходимости ставит штаб
  из agent-starter).
disable-model-invocation: true
---

# corp-new

- Пустой отдел получает каркас с заполняемыми местами, готовые шаблоны из `templates/` уже заполнены.
- Существующие файлы человека и незакоммиченная работа не трогаются.
- Отдел локальный, GitHub не обязателен.
- Команды для macOS и Linux (zsh, bash), на Windows используй эквиваленты в PowerShell.

## 1. Найти штаб

Штаб это папка с `me.md` или `stack/harness.md` (как в скилле `hq`, шаг 1):

```sh
for d in . ./hq .. ../hq ~/Documents/GitHub/hq ~/hq
do
  { [ -e "$d/me.md" ] || [ -e "$d/stack/harness.md" ]; } && (cd "$d" && pwd -P)
done | sort -u
```

- Один результат: это `HQ`, его родитель это `ROOT`.
- Несколько: спроси одной строкой, какой брать.
- Открыт отдел со ссылкой `../<папка>` на штаб в правилах: бери штаб по ней.
- Ничего не найдено: перейди к шагу 2.

## 2. Поставить штаб из agent-starter (если штаба нет)

По умолчанию `HQ` это `~/Documents/GitHub/hq` (если есть `~/Documents/GitHub`), иначе спроси путь латиницей одной строкой.

```sh
ROOT=~/Documents/GitHub
HQ="$ROOT/hq"
git clone https://github.com/serejaris/agent-starter.git "$HQ"
git -C "$HQ" remote rename origin upstream
mkdir -p "$HQ/stack"
```

Затем пройди `$HQ/.agents/skills/hq` (харнес, правила, `me.md`). Готово, когда в `$HQ` есть связанные `AGENTS.md` и `CLAUDE.md`, `.agents/skills/hq` и `stack/harness.md`.

## 3. Имя отдела и проверка папки

Имя папки `corp-<домен>` латиницей в нижнем регистре (`corp-sales`, `corp-learn`). Если домен назван по-русски, предложи латинский слаг одной строкой. Если домен уже в карте отделов штаба, уточни до правок, нужен ли новый отдел.

```sh
SLUG=corp-<домен>
D="$ROOT/$SLUG"
test -d "$D" && echo "папка есть"
grep -n "$SLUG" "$HQ/AGENTS.md" "$HQ/CLAUDE.md" 2>/dev/null
```

- **Папка `$D` уже существует**: сохрани файлы человека, доустанови только недостающие элементы каркаса (`tasks/`, `CONTEXT.md` из `templates/common/`, недостающие строки `.gitignore` в конец файла, отсутствующие симлинки `CLAUDE.md` и `.claude/skills`, отсутствующие разделы "Словарь" и "Задачи" в `AGENTS.md`), затем выполни шаг 6 (связь) и шаг 7 (проверка).
- **Готовые шаблоны** (`templates/<slug>/`): если домен совпал, предложи готовый шаблон или пустой каркас одной строкой (при выборе шаблона имя папки берётся из него).

| Шаблон | Домен |
|---|---|
| `templates/corp-research/` | исследования, ресёрч, разведка |
| `templates/corp-it/` | ИТ, машины, серверы, сеть, доступы, ключи, ноутбуки, принтеры |

## 4. Каркас отдела

```sh
C="<папка этого скилла>/templates/common"
mkdir -p "$D/.agents/skills" "$D/.claude" "$D/tasks"
touch "$D/tasks/.gitkeep"
ln -s AGENTS.md "$D/CLAUDE.md"
ln -s ../.agents/skills "$D/.claude/skills"
cp "$C/gitignore" "$D/.gitignore"
sed "s|<slug>|$SLUG|g" "$C/CONTEXT.md" > "$D/CONTEXT.md"
git -C "$D" init -b main
```

- `.gitignore` (в шаблоне без точки, чтобы не действовать на папку скилла) ставится до первого коммита и отсекает секреты, видео, аудио, архивы и временные файлы.
- `CONTEXT.md` хранит словарь терминов отдела (если человек уже назвал термины, запиши их сразу, своих не придумывай).

На Windows без режима разработчика используй таблицу вместо `ln -s`:

| Связь | macOS и Linux | Windows |
|---|---|---|
| Правила для Claude Code | `ln -s AGENTS.md CLAUDE.md` | `CLAUDE.md` из одной строки `@AGENTS.md` |
| Скиллы для Claude Code | `ln -s ../.agents/skills .claude/skills` | `cmd /c mklink /J .claude\skills .agents\skills` |

### Пустой каркас: `AGENTS.md` и `README.md`

Запиши `$D/AGENTS.md` (подставь `<slug>` и `<HQ>`):

~~~markdown
# <slug>

Это отдел штаба `../<HQ>`: там общие правила, карта отделов и `me.md`.

## Назначение

<одна-две строки: что хранит и делает этот отдел>

## Канон

- <путь/файл>: <что здесь живёт>.

## Словарь

Слова отдела и что они значат лежат в `CONTEXT.md`. Читай его перед работой. Договорились о новом слове или человек поправил слово: сразу допиши определение туда.

## Задачи

Задачи отдела лежат в `tasks/`.

## Границы

- Секреты, токены, пароли и платёжные данные не хранить.
- Видео, аудио, архивы и секреты в git не идут, их отсекает `.gitignore`. Файл больше 50 МБ другого типа: допиши его в `.gitignore` и скажи человеку, коммит с ним не повторяй.
- Вместо копирования содержимого отдела в другие папки ставь ссылку на файл-владелец.
- Карту отделов не дублируй, она живёт в штабе.

## Проверка

```bash
git diff --check
```
~~~

`$D/README.md` (одна строка): `<slug>: <домен одной строкой>. Правила для агентов в AGENTS.md.`

### Готовый шаблон `corp-research`

Поверх общих папок, симлинков, `.gitignore`, `CONTEXT.md` и `README.md` (файлы `.tmpl` переименовываются в `SKILL.md`):

```sh
T="<папка этого скилла>/templates/corp-research"
cp "$T/INDEX.md" "$T/tags.md" "$D/"
sed "s|<HQ>|$(basename "$HQ")|g" "$T/AGENTS.md" > "$D/AGENTS.md"
mkdir -p "$D/.agents/skills/corp-research"
cp "$T/skills/corp-research/SKILL.md.tmpl" "$D/.agents/skills/corp-research/SKILL.md"
```

### Готовый шаблон `corp-it`

Заменяет общий `CONTEXT.md`, подставляет `<HQ>` в `AGENTS.md`, копирует `agents/`, `devices/`, `skills/` и убирает суффикс `.tmpl`:

```sh
T="<папка этого скилла>/templates/corp-it"
sed "s|<HQ>|$(basename "$HQ")|g" "$T/AGENTS.md" > "$D/AGENTS.md"
sed "s|<slug>|$SLUG|g" "$T/CONTEXT.md" > "$D/CONTEXT.md"
cp -R "$T/agents" "$T/devices" "$D/"
cp -R "$T/skills/." "$D/.agents/skills/"
find "$D/.agents/skills" -name 'SKILL.md.tmpl' | while read -r f; do mv "$f" "${f%.tmpl}"; done
chmod +x "$D"/.agents/skills/device-inventory/scripts/*.sh
```

После установки `corp-it` подскажи первый шаг: снять опись ноутбука скиллом `device-inventory` по готовому промпту из `devices/README.md` (раздел "С чего начать"), не заполняя опись руками.

### Первый коммит (любая ветка шага 4)

```sh
git -C "$D" add -A && git -C "$D" commit -m "chore: init $SLUG"
```

## 5. Приватный репозиторий на GitHub (только по запросу)

Пропусти, если человек не просил GitHub. Проверь `gh auth status` и создай приватный репозиторий:

```sh
gh repo create "$SLUG" --private --source "$D" --remote origin --push
```

## 6. Связь со штабом в правилах

- **Штаб -> отдел**: допиши отдел в карту отделов штаба (`$HQ/AGENTS.md` или `projects.md`) в принятом там формате с путём `../<slug>` и задачами: `- <Имя отдела>: ../<slug>. Задачи отдела лежат в ../<slug>/tasks/.` (следуй правилам карты в штабе, если они заданы).
- **Отдел -> штаб**: убедись, что сразу после заголовка `$D/AGENTS.md` стоит ссылка на `../<HQ>` и есть строка `Задачи отдела лежат в tasks/`.

В штабе закоммить только эту правку. Пуш делай только по правилам человека.

## 7. Проверка и отчёт

```sh
[ "$(readlink "$D/CLAUDE.md")" = AGENTS.md ] && echo "OK CLAUDE.md -> AGENTS.md"
[ "$(readlink "$D/.claude/skills")" = ../.agents/skills ] && echo "OK .claude/skills -> ../.agents/skills"
[ -d "$D/tasks" ] && echo "OK tasks/"
git -C "$D" check-ignore -q zoom.mp4 && git -C "$D" check-ignore -q .env && echo "OK .gitignore"
[ -f "$D/CONTEXT.md" ] && grep -q "CONTEXT.md" "$D/AGENTS.md" && echo "OK CONTEXT.md"
grep -q "\.\./$(basename "$HQ")" "$D/AGENTS.md" && echo "OK отдел -> штаб"
grep -q "Задачи отдела лежат в" "$D/AGENTS.md" && echo "OK путь задач"
cat "$HQ/AGENTS.md" "$HQ/CLAUDE.md" "$HQ/projects.md" 2>/dev/null | grep -q "\.\./$SLUG\|\`$SLUG\`" && echo "OK штаб -> отдел"
```

Выведи человеку таблицу `OK / FAIL` по шагам, добавленную строку карты штаба и следующий шаг (самостоятельно или через `/grill-me`): для пустого каркаса заполнить назначение, канон и словарь, для `corp-research` прочитать правила и дополнить словарь, для `corp-it` прочитать правила и снять опись первой машины.

## 8. Как добавить скилл в отдел

Определи харнес из `$HQ/stack/harness.md` и ОС (`uname` или `$env:OS`). Скилл хранится в `$D/.agents/skills/<имя>/SKILL.md` (для Claude Code нужен симлинк `.claude/skills` из шага 4).

| Харнес | Правила | Папка скиллов | Вызов |
|---|---|---|---|
| Claude Code | `CLAUDE.md` | `.claude/skills/` -> `.agents/skills/` | `/<имя>` |
| Codex | `AGENTS.md` | `.agents/skills/` | `$<имя>` или `/skills` |

1. Имя скилла латиницей через дефис. При совпадении со скиллом в `~/.claude/skills` или `~/.agents/skills` предупреди о конфликте вызова.
2. В `SKILL.md` укажи `name`, `description` и шаги, ссылаясь на `AGENTS.md` без копирования правил отдела.
3. Закоммить в репозиторий отдела и проверь видимость скилла (Codex перезапустить после добавления).

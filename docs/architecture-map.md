---
status: current
mode: greenfield-bootstrap
updated_at: "2026-12-18"
reflects_commit: "8e11f96"
language: "Python 3.11+"
build_cmd: "python3 -m compileall -q terminal_runner tests"
test_cmd: "python3 -m unittest discover -s tests"
lint_cmd: ""
migration_tool: ""
frontend: "curses"
---

# Architecture map — terminal-runner

> Погоджена цільова архітектура каркаса термінальної гри. На момент фіксації в репозиторії є бриф, реалізація запланована в [плані каркаса](features/_scaffold/tasks.json).

## Stack

- Python 3.11+ і модуль стандартної бібліотеки `curses` для клавіатури й екрана. Запуск із кореня репозиторію — `python3 -m terminal_runner`. Додаткові пакети для запуску не потрібні. [ADR 0001](adr/0001-python-curses.md)
- Збірка каркаса перевіряє компіляцію Python-модулів. Тести працюють через `unittest`, а GitHub Actions повторює перевірки на macOS і Linux. Окремий лінтер для каркаса не обрано. [План каркаса, S2 і S4](features/_scaffold/tasks.json)

## C4 — system as it is

Діаграма показує цільовий стан. Пакети та файли рівнів належать одному локальному застосунку.

```mermaid
C4Container
    title Цільова архітектура Terminal Runner
    Person(player, "Гравець", "Запускає гру у своєму терміналі")
    System_Boundary(game, "Terminal Runner") {
        Container(app, "terminal_runner", "Python і curses", "Приймає команди, оновлює стан гри й відображає кадри")
        ContainerDb(level_files, "levels", "Текстові файли UTF-8", "Зберігає початкові карти авторських рівнів")
    }
    Rel(player, app, "Керує клавіатурою та бачить стан гри в терміналі")
    Rel(app, level_files, "Читає початкову карту при завантаженні рівня")
```

## Module inventory

| Module | Path | Layers | Wired at | Responsibility |
|---|---|---|---|---|
| `terminal_runner` | `terminal_runner/__main__.py` | Точка входу | `python3 -m terminal_runner` | Розбирає аргументи й запускає термінальну сесію. |
| `terminal_runner.game` | `terminal_runner/game.py` | Ігрові правила | `terminal_runner/terminal.py` | Оновлює стан партії за командою та кроком часу. |
| `terminal_runner.terminal` | `terminal_runner/terminal.py` | Термінальний інтерфейс і цикл гри | `terminal_runner/__main__.py` | Читає клавіші, відміряє час, викликає ігровий крок і відображає стан. |
| `terminal_runner.levels` | `terminal_runner/levels.py`, `terminal_runner/assets/levels/` | Завантаження даних | `terminal_runner/__main__.py` | Читає вбудовані карти, перевіряє формат і передає початковий опис рівня грі. |
| `tests` | `tests/` | Автоматизовані перевірки | `python3 -m unittest discover -s tests` | Перевіряє ігрові правила без термінала та запуск через звичайну точку входу. |

## Conventions (cited — the rules a new feature must match)

- **Module wiring / registration.** Точка входу з’єднує завантажувач, ігровий стан і термінальний цикл. Ігровий модуль отримує готовий опис рівня. [ADR 0002](adr/0002-separate-game-and-terminal.md)
- **Error handling.** Завантажувач повідомляє про помилки читання й формату разом із назвою рівня. Точка входу завершує невдалий запуск із коротким повідомленням у `stderr` та ненульовим кодом. Термінальна обгортка відновлює стан термінала після виходу з гри. [ADR 0001](adr/0001-python-curses.md) · [ADR 0003](adr/0003-text-levels-in-memory-sessions.md)
- **IDs.** Для рівня використовують стабільну назву файла без розширення. Порядок проходження оголошують окремо в завантажувачі. [ADR 0003](adr/0003-text-levels-in-memory-sessions.md)
- **Persistence / DB access.** Карти рівнів читаються з файлів пакета. Стан поточної партії існує в пам’яті процесу. [ADR 0003](adr/0003-text-levels-in-memory-sessions.md)
- **Migrations.** База даних і міграції для каркаса не потрібні. [ADR 0003](adr/0003-text-levels-in-memory-sessions.md)
- **Tests.** Правила перевіряються звичайними викликами з контрольованим кроком часу. Перевірка входу запускає `python3 -m terminal_runner` у псевдотерміналі та завершує сесію клавішею виходу. [ADR 0002](adr/0002-separate-game-and-terminal.md) · [План каркаса, S2](features/_scaffold/tasks.json)
- **Inter-module communication.** Прямі виклики Python. Термінальний адаптер передає ігрові команди й тривалість кроку та отримує стан для відображення. [ADR 0002](adr/0002-separate-game-and-terminal.md)
- **UI / styling.** Відображення символів і статусу зосереджене в термінальному адаптері. [ADR 0001](adr/0001-python-curses.md) · [ADR 0002](adr/0002-separate-game-and-terminal.md)

## Datastores

| Store | Engine | Accessed via | Notes |
|---|---|---|---|
| Початкові карти | Текстові файли UTF-8 у пакеті | `terminal_runner.levels` | Власні карти, доступні лише для читання під час гри. |
| Поточна партія | Пам’ять процесу | `terminal_runner.game` | Повтор рівня відновлює стан із початкової карти. |

## Frontend / UI foundation

- Термінальний інтерфейс використовує `curses`. Адаптер `terminal.py` володіє таблицею символів і рендером. Базова сітка використовує один моноширинний символ на ігрову клітинку. Конкретні символи, кольори та вигляд екранів визначить специфікація. [ADR 0001](adr/0001-python-curses.md)
- Термінальний цикл перетворює клавіші на команди гри й відображає стан з ігрового модуля. Каркас дасть перший приклад запуску й виходу через той самий адаптер. [ADR 0002](adr/0002-separate-game-and-terminal.md) · [План каркаса, S1](features/_scaffold/tasks.json)

## Where things live / closest precedents

- Ігрові правила й поведінка об’єктів належать `terminal_runner/game.py`. Їхні тести належать `tests/`. [ADR 0002](adr/0002-separate-game-and-terminal.md)
- Робота з клавішами й екраном належить `terminal_runner/terminal.py`. Карти рівнів належать `terminal_runner/assets/levels/`. [ADR 0002](adr/0002-separate-game-and-terminal.md) · [ADR 0003](adr/0003-text-levels-in-memory-sessions.md)

## Constraints & known tech-debt

- Цільові платформи першої версії — macOS і Linux. README має містити точну команду запуску й мінімальну версію Python. Повний прохід рівнів на обох платформах залишається критерієм приймання гри. [Бриф, §§5–7](idea-brief.md#5-out-of-scope)
- Каркас перевіряє запуск і вихід. Темп гри, керування в реальному часі та формат повноцінних рівнів уточнюються під час специфікації й приймання. [Бриф, §§6–8](idea-brief.md#6-risks)

## Reconciliation with the authored architecture doc

Окремого авторського документа про архітектуру немає. Цільовий фундамент спирається на [бриф гри](idea-brief.md) і рішення [ADR 0001](adr/0001-python-curses.md), [ADR 0002](adr/0002-separate-game-and-terminal.md) та [ADR 0003](adr/0003-text-levels-in-memory-sessions.md).

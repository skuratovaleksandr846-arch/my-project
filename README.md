# my_project

Базовый учебный проект Python.

## Структура

```text
my_project/
├── src/
│   └── my_project/
│       ├── __init__.py
│       └── main.py
├── tests/
│   └── test_main.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Как запустить

```bash
cd ~/Downloads/my_project
source .venv/bin/activate
python src/my_project/main.py
```

Ожидаемый вывод: `Привет, мир!`

## Как поставить зависимости заново

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Как запустить тесты

```bash
source .venv/bin/activate
PYTHONPATH=src pytest
```

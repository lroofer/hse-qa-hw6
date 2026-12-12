# Результаты проверок

Локальный запуск.

Пути внутри проекта указаны от его корня.

```text
Python 3.13.15
openjdk version "21.0.11" 2026-04-21 LTS
OpenJDK Runtime Environment Corretto-21.0.11.10.1 (build 21.0.11+10-LTS)
OpenJDK 64-Bit Server VM Corretto-21.0.11.10.1 (build 21.0.11+10-LTS, mixed mode, sharing)
```

## 1. Black

`black --check --diff --workers 1 src tests vulture_whitelist.py`

Код возврата 0.

```text
All done! ✨ 🍰 ✨
19 files would be left unchanged.
```

## 2. Flake8

`flake8 -j 1 --extend-ignore=CCR001 src`

Код возврата 0.

Вывод пуст.

## 3. Когнитивная сложность

`flake8 -j 1 --select=CCR001 --max-cognitive-complexity=7 src`

Код возврата 0.

Вывод пуст.

## 4. Pyrefly

`pyrefly check`

Код возврата 0.

```text
 INFO Checking project configured at `./pyrefly.toml`
 INFO 0 errors
```

## 5. Vulture, src

`vulture src vulture_whitelist.py`

Код возврата 0.

Вывод пуст.

## 5. Vulture, tests

`vulture tests vulture_whitelist.py`

Код возврата 0.

Вывод пуст.

## 6. Bandit, src

`bandit -r src -f txt`

Код возврата 0.

```text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.13.15
Run started:2026-12-12 18:12:05.262911+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 521
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 2

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
```

## 6. Bandit, tests

`bandit -r tests -c bandit-tests.yaml -f txt`

Код возврата 0.

```text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	using config: bandit-tests.yaml
[main]	INFO	running on Python 3.13.15
Run started:2026-12-12 18:12:05.437188+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 1393
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 2

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
```

## 7. pytest

`python -m pytest -q`

Код возврата 0.

```text
........................................................................ [ 90%]
........                                                                 [100%]
80 passed in 5.91s
```

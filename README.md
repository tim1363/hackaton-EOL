# EOL / RoboHack 2.0

Учим Go1 ходить и ориентироваться в симуляторе.

[ТЗ](docs/technical-specification.pdf) · [Симулятор](docs/simulator.md) · [Кабинет](https://robohack.mirea.ru/cabinet)

## Этапы

| Этап | Дедлайн (МСК) | Что готово | Статус |
| --- | --- | --- | --- |
| [T1 / Контейнер](stages/T1/) | 19.11, 12:00 | [Коммит и образ из кабинета](docs/submission.md#что-отправили) | Сдано |
| [T2 / Защита суставов](stages/T2/) | 21.11, 12:00 | [Образ в Harbor и поля для сдачи](docs/t2-submission.md) | Готово к отправке |
| [T4 / Одометрия](stages/T4/) | 24.11, 12:00 | [Оценка эксперта и повторная проверка](docs/t4-submission.md#после-оценки-эксперта) | Сдано, эксперт 17/20 |
| [T3 / Ходьба](stages/T3/) | 27.11, 12:00 | [Образ и материалы обучения](docs/t3-t4-submission.md#t3) | Готово к отправке |
| [T5 / Навигация и ArUco](stages/T5/) | 27.11, 12:00 | Nav2, карта по лидару, детектор с пяти камер | Дедлайн прошёл, проверяем на трассе |

## Как проверить образ T1

Из корня репозитория, с Docker и Buildx:

```bash
docker buildx build --platform linux/amd64 --load -t robohack-participant:t1 stages/T1
python3 stages/T1/verify_t1.py robohack-participant:t1
```

Без Docker: [лог проверки T1 в CI](https://github.com/tim1363/hackaton-EOL/actions/runs/44300117644).

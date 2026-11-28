# Сдача T4

Дедлайн: 24 ноября, 12:00 МСК. В [кабинете](https://robohack.mirea.ru/cabinet?event=robohack-2-0) откройте T4, вставьте два поля и нажмите «Опубликовать решение». Собрать образ заново не нужно.

**Коммит**

```text
https://github.com/tim1363/hackaton-EOL/commit/3e4f86934a161373fa09bc45488643753a38744b
```

**Команда загрузки**

```bash
docker pull --platform linux/amd64 registry.cookcloud.ru/end-of-line/end-of-line@sha256:8b5d73c8caf9cbe93d394f3c219349c6cda0847f5b68a3642687a72785772e1e
```

[Проверка в публичном Gazebo](https://github.com/tim1363/hackaton-EOL/actions/runs/44891122646): RPE 0,89%, одометрия и TF около 50 Гц, дрейф за 10 с около 4 мм и 0,005°. Это наш прогон, не оценка Judge.

## После оценки эксперта

За T4 эксперт поставил 17/20. Все баллы за RPE и дрейф получили, за публикацию `/odom` и TF получили 0/3. Почему критерий не засчитали, в кабинете не указано.

В новой версии одометрия публикует до 100 раз в секунду, не повторяет метки времени и использует одну метку для TF и `/odom`. [Повторный прогон в публичном Gazebo](https://github.com/tim1363/hackaton-EOL/actions/runs/46125154022) проверил именно пары `/odom` и TF: минимум 91 Гц в пятисекундном окне, максимальная пауза 40 мс. RPE 1,15%, дрейф 7,2 мм за 10 с.

Исправленный образ отдельный. Заявку и оценку в кабинете не меняли. Ссылки ниже нужны только если организаторы разрешат исправление:

- [Коммит новой сборки](https://github.com/tim1363/hackaton-EOL/commit/f98778ed5b6b8fcffdbd36d9ac03ea96ce630295)

```bash
docker pull --platform linux/amd64 registry.cookcloud.ru/end-of-line/end-of-line@sha256:56be922352192b704632235ff9ae5351c1bedc8df5b6bbefc7a62f19f4631cf6
```

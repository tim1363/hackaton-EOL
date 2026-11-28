# T5 / Навигация и ArUco

[ТЗ (PDF)](spec.pdf) · [Прогоны на публичных трассах](https://github.com/tim1363/hackaton-EOL/actions/workflows/t5-submission.yml)

Nav2 принимает цель через `/navigate_to_pose` и пишет скорости в `/cmd_vel`. Одометрия берёт движение из лидара и IMU. Из сканов строится карта по ходу заезда, без файлов карты или заранее заданного маршрута. Узел карты публикует `map → odom`; одометрия публикует `odom → trunk`.

Отдельный узел читает RGB-кадры пяти камер и ищет метки `DICT_4X4_50`. В `/aruco/detections` уходят только ID, найденные в свежих кадрах.

## Как проверить

Из корня репозитория с Docker. `SIM_IMAGE` указывает на публичный образ организаторов, скачанный из Harbor.

```bash
docker buildx build --platform linux/amd64 --load \
  -f stages/T5/Dockerfile -t eol-t5:local .
bash stages/T5/test_image.sh eol-t5:local "$SIM_IMAGE" 2.0
bash stages/T5/test_image.sh eol-t5:local "$SIM_IMAGE" 1.0
```

Тест отправляет цель по Action API и сверяет итоговую позу с диагностическим топиком симулятора. Участник этот топик не читает. Проверка не повторяет закрытый Judge и не оценивает контактные силы.

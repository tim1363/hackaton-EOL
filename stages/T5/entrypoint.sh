#!/usr/bin/env bash
set -eo pipefail
case "${1:-}" in
  ping)
    printf '%s\n' '{"protocol_version":"1.0","supported_tasks":["T4","T5"],"self_trained_rl":false,"preferred_speed_mps":null}'
    exit 0
    ;;
  T4|T5) ;;
  *)
    printf '%s\n' 'Supported commands: ping, T4, T5' >&2
    exit 64
    ;;
esac
source /opt/ros/humble/setup.bash
export RMW_IMPLEMENTATION="${RMW_IMPLEMENTATION:-rmw_cyclonedds_cpp}"
export PYTHONPATH="/opt/rh/T4${PYTHONPATH:+:$PYTHONPATH}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONUNBUFFERED=1
if [[ $1 == T4 ]]; then
  exec python3 /opt/rh/T4/odom_prototype.py
fi
exec ros2 launch /opt/rh/T5/participant.launch.py

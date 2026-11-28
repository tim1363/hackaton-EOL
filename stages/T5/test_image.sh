#!/usr/bin/env bash
set -euo pipefail
image=${1:?Participant image required}
simulator=${2:?Public simulator image required}
width=${3:?Course width required}
profile=${4:-visual}
[[ "$profile" == visual || "$profile" == geometry ]]
network=t5-check-$$
sim=t5-sim-$$
participant=t5-participant-$$
driver=t5-driver-$$
cleanup() {
  docker logs --tail 70 "$sim" 2>/dev/null || true
  docker logs --tail 140 "$participant" 2>/dev/null || true
  docker rm -f "$sim" "$participant" "$driver" >/dev/null 2>&1 || true
  docker network rm "$network" >/dev/null 2>&1 || true
}
trap cleanup EXIT

test "$(docker image inspect "$image" --format '{{.Os}}/{{.Architecture}}')" = linux/amd64
test "$(docker image inspect "$image" --format '{{.Config.User}}')" = 10001:10001
ping=$(timeout 10s docker run --rm --network none "$image" ping)
python3 -c 'import json,sys; assert json.loads(sys.argv[1]) == dict(protocol_version="1.0",supported_tasks=["T4","T5"],self_trained_rl=False,preferred_speed_mps=None)' "$ping"
docker network create --internal "$network" >/dev/null
args=(--network "$network" -e ROS_DOMAIN_ID=155 -e ROS_LOCALHOST_ONLY=0 -e RMW_IMPLEMENTATION=rmw_cyclonedds_cpp -e CYCLONEDDS_URI=)
docker run -d --init --name "$sim" "${args[@]}" -e "COURSE_WIDTH=$width" \
  -e "T5_TEST_PROFILE=$profile" -e LIBGL_ALWAYS_SOFTWARE=1 -e LP_NUM_THREADS=2 \
  --entrypoint bash --user 1000:1000 "$simulator" -c '
    source /opt/ros/humble/setup.bash
    source /home/ros/go1_ws/install/setup.bash
    source /etc/go1_sim_env.sh
    if [[ "$T5_TEST_PROFILE" == visual ]]; then
      Xvfb :99 -screen 0 640x480x24 -nolisten tcp -ac >/tmp/xvfb.log 2>&1 &
      display_pid=$!
      for attempt in {1..60}; do
        [[ -S /tmp/.X11-unix/X99 ]] && break
        kill -0 "$display_pid" || break
        sleep 0.1
      done
      if [[ ! -S /tmp/.X11-unix/X99 ]]; then cat /tmp/xvfb.log >&2; exit 1; fi
      export DISPLAY=:99
      cameras=(cameras:=true cam_width:=320 cam_height:=276 cam_rate:=5)
    else
      cameras=(cameras:=false rgbd_camera:=false)
    fi
    exec ros2 launch go1_simulation scenario.launch.py scenario:=course \
      width:="$COURSE_WIDTH" gui:=false lockstep:=true auto_goal:=false "${cameras[@]}"
  '
docker run -d --name "$participant" "${args[@]}" "$image" T5
docker create --name "$driver" "${args[@]}" -e "COURSE_WIDTH=$width" \
  -e "T5_TEST_PROFILE=$profile" --entrypoint bash "$image" -c '
  set -e
  PYTHONPATH=/opt/rh/T5 python3 -m unittest discover -s /tmp -p test_grid.py -v
  source /opt/ros/humble/setup.bash
  timeout 1400s python3 -u /tmp/t5_test_course.py "$COURSE_WIDTH" "$T5_TEST_PROFILE"
' >/dev/null
docker cp "$(dirname "$0")/test_course.py" "$driver:/tmp/t5_test_course.py"
docker cp "$(dirname "$0")/test_grid.py" "$driver:/tmp/test_grid.py"
docker start -a "$driver"

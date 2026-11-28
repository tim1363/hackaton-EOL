#!/usr/bin/env bash
set -euo pipefail
image=${1:?Participant image required}
simulator=${2:?Public simulator image required}
width=${3:?Course width required}
network=t5-check-$$
sim=t5-sim-$$
participant=t5-participant-$$
cleanup() {
  docker logs --tail 70 "$sim" 2>/dev/null || true
  docker logs --tail 140 "$participant" 2>/dev/null || true
  docker rm -f "$sim" "$participant" >/dev/null 2>&1 || true
  docker network rm "$network" >/dev/null 2>&1 || true
}
trap cleanup EXIT

test "$(docker image inspect "$image" --format '{{.Os}}/{{.Architecture}}')" = linux/amd64
test "$(docker image inspect "$image" --format '{{.Config.User}}')" = 10001:10001
ping=$(timeout 10s docker run --rm --network none "$image" ping)
python3 -c 'import json,sys; assert json.loads(sys.argv[1]) == dict(protocol_version="1.0",supported_tasks=["T4","T5"],self_trained_rl=False,preferred_speed_mps=None)' "$ping"
docker network create --internal "$network" >/dev/null
args=(--network "$network" -e ROS_DOMAIN_ID=155 -e ROS_LOCALHOST_ONLY=0 -e RMW_IMPLEMENTATION=rmw_cyclonedds_cpp -e CYCLONEDDS_URI=)
docker run -d --name "$sim" "${args[@]}" -e "COURSE_WIDTH=$width" \
  --entrypoint bash --user 1000:1000 "$simulator" -c '
    source /opt/ros/humble/setup.bash
    source /home/ros/go1_ws/install/setup.bash
    source /etc/go1_sim_env.sh
    exec ros2 launch go1_simulation scenario.launch.py scenario:=course \
      width:="$COURSE_WIDTH" gui:=false lockstep:=true cameras:=true auto_goal:=false
  '
docker run -d --name "$participant" "${args[@]}" "$image" T5
docker run --rm "${args[@]}" -e "COURSE_WIDTH=$width" --entrypoint bash "$image" -c '
  source /opt/ros/humble/setup.bash
  timeout 1160s python3 -u /opt/rh/T5/test_course.py "$COURSE_WIDTH"
'

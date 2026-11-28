"""Public test only. Truth is never passed to the participant."""
import json
import math
import sys
import time

import rclpy
from action_msgs.msg import GoalStatus
from geometry_msgs.msg import PoseWithCovarianceStamped
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import OccupancyGrid, Odometry
from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from std_msgs.msg import Bool, String


class Course(Node):
    def __init__(self):
        super().__init__("t5_public_test")
        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.ready = False
        self.mapped = False
        self.truth = None
        self.ids = set()
        self.report_at = 0.0
        self.create_subscription(Bool, "/go1_ready", self.on_ready, latched)
        self.create_subscription(OccupancyGrid, "/map", self.on_map, latched)
        self.create_subscription(Odometry, "/odom/ground_truth", self.on_truth, qos_profile_sensor_data)
        self.create_subscription(String, "/aruco/detections", self.on_detection, 10)
        self.client = ActionClient(self, NavigateToPose, "/navigate_to_pose")
        self.initial = self.create_publisher(PoseWithCovarianceStamped, "/initialpose", 10)

    def on_ready(self, message):
        self.ready = message.data

    def on_map(self, _message):
        self.mapped = True

    def on_truth(self, message):
        self.truth = message

    def on_detection(self, message):
        ids = json.loads(message.data)["ids"]
        assert isinstance(ids, list) and all(type(item) is int and 0 <= item < 50 for item in ids)
        self.ids.update(ids)

    def until(self, condition, timeout):
        deadline = time.monotonic() + timeout
        while not condition():
            rclpy.spin_once(self, timeout_sec=0.1)
            now = time.monotonic()
            if now > self.report_at + 25 and self.truth:
                position = self.truth.pose.pose.position
                print(f"course truth x={position.x:.2f} y={position.y:.2f} tags={sorted(self.ids)}", flush=True)
                self.report_at = now
            if now > deadline:
                raise TimeoutError(f"Ready={self.ready}, map={self.mapped}, truth={self.truth is not None}, "
                                   f"action={self.client.server_is_ready()}")


def main():
    width = float(sys.argv[1])
    check_cameras = sys.argv[2] == "visual"
    rclpy.init(args=[])
    node = Course()
    try:
        node.until(lambda: node.ready and node.truth and node.client.server_is_ready() and node.mapped, 150)
        start = PoseWithCovarianceStamped()
        start.header.frame_id = "map"
        start.pose.pose.orientation.w = 1.0
        node.initial.publish(start)
        settle = time.monotonic() + 3
        node.until(lambda: time.monotonic() >= settle, 5)
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = "map"
        goal.pose.pose.position.x = 22.7
        goal.pose.pose.position.y = 0.0 if width == 1.0 else 0.35
        goal.pose.pose.orientation.w = 1.0
        reply = node.client.send_goal_async(goal)
        node.until(reply.done, 20)
        assert reply.result().accepted
        outcome = reply.result().get_result_async()
        node.until(outcome.done, 1170 if check_cameras else 300)
        pose = node.truth.pose.pose
        tilt = pose.orientation
        yaw = math.atan2(2 * (tilt.w * tilt.z + tilt.x * tilt.y),
                         1 - 2 * (tilt.y * tilt.y + tilt.z * tilt.z))
        error = math.hypot(pose.position.x - goal.pose.pose.position.x,
                           pose.position.y - goal.pose.pose.position.y)
        result = dict(width=width, cameras=check_cameras, status=outcome.result().status, distance_error_m=error,
                      yaw_error_deg=abs(math.degrees(yaw)), ids=sorted(node.ids))
        print("PUBLIC_T5_RESULT=" + json.dumps(result), flush=True)
        assert result["status"] == GoalStatus.STATUS_SUCCEEDED
        assert error <= 0.5 and abs(yaw) <= math.pi / 6
        if check_cameras:
            assert node.ids
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()

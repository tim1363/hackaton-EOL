from array import array
import math

import numpy as np
import rclpy
from geometry_msgs.msg import PoseWithCovarianceStamped, TransformStamped
from nav_msgs.msg import OccupancyGrid
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformBroadcaster, TransformException, TransformListener

from grid import ScanGrid, planar_rotation
from scan_match import quaternion_matrix, yaw_of


def quaternion(message):
    return [message.x, message.y, message.z, message.w]


class LocalMap(Node):
    def __init__(self):
        super().__init__("go1_scan_map", parameter_overrides=[
            Parameter("use_sim_time", Parameter.Type.BOOL, True)])
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.broadcaster = TransformBroadcaster(self)
        self.grid = ScanGrid()
        self.offset = np.zeros(2)
        self.yaw = 0.0
        self.dirty = False
        self.last_scan_ns = None
        self.pending_pose = None
        self.publisher = self.create_publisher(
            OccupancyGrid, "/map", QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        self.create_subscription(LaserScan, "/scan", self.on_scan, qos_profile_sensor_data)
        self.create_subscription(PoseWithCovarianceStamped, "/initialpose", self.on_initial_pose, 10)
        self.create_timer(0.05, self.broadcast)
        self.create_timer(0.5, self.publish_map)

    def on_initial_pose(self, message):
        if message.header.frame_id == "map":
            self.pending_pose = message.pose.pose

    def apply_initial_pose(self):
        pose = self.pending_pose
        if pose is None:
            return
        try:
            base = self.buffer.lookup_transform("odom", "trunk", Time()).transform
            yaw = yaw_of(quaternion(pose.orientation)) - yaw_of(quaternion(base.rotation))
        except TransformException:
            return
        except ValueError:
            self.pending_pose = None
            return
        requested = np.array([pose.position.x, pose.position.y])
        if np.isfinite(requested).all():
            self.yaw = yaw
            self.offset = requested - planar_rotation(yaw) @ [base.translation.x, base.translation.y]
            self.grid.evidence.fill(0)
            self.dirty = True
        self.pending_pose = None

    def broadcast(self):
        self.apply_initial_pose()
        stamp = self.get_clock().now()
        if stamp.nanoseconds <= 0:
            return
        transform = TransformStamped()
        transform.header.stamp = stamp.to_msg()
        transform.header.frame_id = "map"
        transform.child_frame_id = "odom"
        transform.transform.translation.x, transform.transform.translation.y = map(float, self.offset)
        transform.transform.rotation.z = math.sin(self.yaw / 2)
        transform.transform.rotation.w = math.cos(self.yaw / 2)
        self.broadcaster.sendTransform(transform)

    def on_scan(self, scan):
        stamp = Time.from_msg(scan.header.stamp)
        if self.last_scan_ns is not None and stamp.nanoseconds - self.last_scan_ns < 180_000_000:
            return
        if (not scan.header.frame_id or not math.isfinite(scan.angle_increment)
                or not math.isfinite(scan.range_max) or scan.range_max <= 0.34):
            return
        try:
            pose = self.buffer.lookup_transform("odom", scan.header.frame_id, Time()).transform
            rotation = quaternion_matrix(quaternion(pose.rotation))
        except (TransformException, ValueError):
            return
        values = np.asarray(scan.ranges[::3], dtype=float)
        angles = scan.angle_min + np.arange(len(values)) * (scan.angle_increment * 3)
        limit = min(8.0, scan.range_max)
        mask = ~np.isnan(values) & (values >= max(0.34, scan.range_min)) & np.isfinite(angles)
        values, angles = values[mask], angles[mask]
        hit = values < limit
        reach = np.minimum(values, limit)
        local = np.column_stack((reach * np.cos(angles), reach * np.sin(angles), np.zeros(len(reach))))
        rotated = local @ rotation.T
        keep = ~hit | (rotated[:, 2] + pose.translation.z > -0.15)
        start = planar_rotation(self.yaw) @ [pose.translation.x, pose.translation.y] + self.offset
        ends = rotated[keep, :2] @ planar_rotation(self.yaw).T + start
        self.grid.update(start, ends, hit[keep])
        self.last_scan_ns = stamp.nanoseconds
        self.dirty = True

    def publish_map(self):
        if not self.dirty:
            return
        message = OccupancyGrid()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = "map"
        message.info.resolution = self.grid.resolution
        message.info.width = message.info.height = self.grid.evidence.shape[0]
        message.info.origin.position.x = message.info.origin.position.y = self.grid.origin
        message.info.origin.orientation.w = 1.0
        message.data = array("b", self.grid.occupancy().tobytes())
        self.publisher.publish(message)
        self.dirty = False


def main():
    rclpy.init()
    node = LocalMap()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()

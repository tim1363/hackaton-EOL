import json

import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import QoSProfile
from sensor_msgs.msg import Image
from std_msgs.msg import String

CAMERAS = ("camera", "camera_chin", "camera_left", "camera_right", "camera_rearDown")


class Markers(Node):
    def __init__(self):
        super().__init__("go1_aruco", parameter_overrides=[
            Parameter("use_sim_time", Parameter.Type.BOOL, True)])
        cv2.setNumThreads(1)
        dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        self.detector = cv2.aruco.ArucoDetector(dictionary)
        self.publisher = self.create_publisher(String, "/aruco/detections", 10)
        self.images = {}
        self.seen_cameras = set()
        image_qos = QoSProfile(depth=2)
        for camera in CAMERAS:
            self.create_subscription(Image, f"/{camera}/image_raw",
                                     lambda message, key=camera: self.store(key, message),
                                     image_qos)
        self.create_timer(0.10, self.detect)

    def store(self, camera, message):
        if camera not in self.seen_cameras:
            self.seen_cameras.add(camera)
            self.get_logger().info(f"RGB stream: {camera} ({message.encoding})")
        self.images[camera] = message

    def detect(self):
        images, self.images = self.images, {}
        if not images:
            return
        now = self.get_clock().now().nanoseconds
        found = set()
        for image in images.values():
            stamp = image.header.stamp.sec * 1_000_000_000 + image.header.stamp.nanosec
            if not -120_000_000 <= now - stamp <= 260_000_000 or image.encoding != "rgb8":
                continue
            if image.step < 3 * image.width or len(image.data) != image.step * image.height:
                continue
            rows = np.frombuffer(image.data, dtype=np.uint8).reshape(image.height, image.step)
            rgb = rows[:, :3 * image.width].reshape(image.height, image.width, 3)
            _, ids, _ = self.detector.detectMarkers(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY))
            if ids is not None:
                found.update(map(int, ids.ravel()))
        if found:
            self.publisher.publish(String(data=json.dumps({"ids": sorted(found)})))


def main():
    rclpy.init()
    node = Markers()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()

FROM ros:humble-ros-core-jammy

RUN apt-get update \
    && apt-get install -y --no-install-recommends python3-pip \
        ros-humble-geometry-msgs ros-humble-nav-msgs ros-humble-rclpy \
        ros-humble-rmw-cyclonedds-cpp ros-humble-rosgraph-msgs \
        ros-humble-sensor-msgs ros-humble-tf2-ros-py ros-humble-launch-ros \
        ros-humble-nav2-planner ros-humble-nav2-smac-planner \
        ros-humble-nav2-controller ros-humble-nav2-regulated-pure-pursuit-controller \
        ros-humble-dwb-core ros-humble-dwb-critics ros-humble-dwb-plugins \
        ros-humble-nav2-bt-navigator ros-humble-nav2-behaviors \
        ros-humble-nav2-lifecycle-manager ros-humble-nav2-msgs \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m pip install --no-cache-dir 'numpy==1.26.4' 'opencv-contrib-python-headless==4.11.0.86' \
    && useradd --uid 10001 --user-group --create-home participant

COPY stages/T4/odom_prototype.py stages/T4/scan_match.py /opt/rh/T4/
COPY stages/T5/grid.py stages/T5/local_map.py stages/T5/markers.py \
     stages/T5/nav2.yaml stages/T5/navigate.xml stages/T5/navigate_through.xml \
     stages/T5/participant.launch.py /opt/rh/T5/
COPY --chmod=0755 stages/T5/entrypoint.sh /entrypoint.sh
ENV HOME=/home/participant
WORKDIR /home/participant
USER 10001:10001
ENTRYPOINT ["/entrypoint.sh"]
CMD ["ping"]

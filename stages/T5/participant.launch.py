from launch import LaunchDescription
from launch.actions import EmitEvent, ExecuteProcess, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch_ros.actions import Node


def generate_launch_description():
    parameters = "/opt/rh/T5/nav2.yaml"
    nodes = [
        ("nav2_planner", "planner_server"),
        ("nav2_controller", "controller_server"),
        ("nav2_behaviors", "behavior_server"),
        ("nav2_bt_navigator", "bt_navigator"),
    ]
    programs = [Node(package=package, executable=name, name=name,
                     parameters=[parameters], output="screen") for package, name in nodes]
    for script in ("/opt/rh/T4/odom_prototype.py", "/opt/rh/T5/local_map.py", "/opt/rh/T5/markers.py"):
        programs.append(ExecuteProcess(cmd=["python3", script], output="screen"))
    programs.append(Node(package="nav2_lifecycle_manager", executable="lifecycle_manager",
                         name="lifecycle_manager_navigation", output="screen",
                         parameters=[{"use_sim_time": True, "autostart": True, "bond_timeout": 0.0,
                                      "node_names": [name for _, name in nodes]}]))
    handlers = [RegisterEventHandler(OnProcessExit(target_action=process, on_exit=[
        EmitEvent(event=Shutdown(reason="A participant process exited"))
    ])) for process in programs]
    return LaunchDescription(handlers + programs)

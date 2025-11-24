#!/usr/bin/env python3
"""
Simple reactive obstacle avoidance node for ROS2.
Subscribes to /scan (LaserScan) and publishes to /cmd_vel (Twist).
Run manually in a terminal while Gazebo is running:

python3 src/mt_robot_simulation/scripts/auto_avoid.py

Algorithm:
- If minimum distance in the front cone is greater than min_distance -> move forward
- Else -> rotate in the direction with more free space until front is clear
"""
import math
import time
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class AutoAvoid(Node):
    def __init__(self):
        super().__init__('auto_avoid')

        # parameters (can be tuned)
        self.declare_parameter('forward_speed', 0.6)
        self.declare_parameter('turn_speed', 1.0)
        self.declare_parameter('min_distance', 0.6)
        self.declare_parameter('front_angle_deg', 30.0)
        self.declare_parameter('side_angle_deg', 90.0)
        self.declare_parameter('rate_hz', 10.0)
        self.declare_parameter('hysteresis', 0.15)

        self.forward_speed = self.get_parameter('forward_speed').value
        self.turn_speed = self.get_parameter('turn_speed').value
        self.min_distance = self.get_parameter('min_distance').value
        self.front_angle = math.radians(self.get_parameter('front_angle_deg').value)
        self.side_angle = math.radians(self.get_parameter('side_angle_deg').value)
        self.rate_hz = self.get_parameter('rate_hz').value
        self.hysteresis = self.get_parameter('hysteresis').value

        self.scan = None
        self.state = 'forward'  # or 'rotate'
        self.rotate_dir = 1

        self.sub = self.create_subscription(LaserScan, '/scan', self.scan_cb, 10)
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.timer = self.create_timer(1.0 / self.rate_hz, self.timer_cb)

        self.get_logger().info('AutoAvoid node started')

    def scan_cb(self, msg: LaserScan):
        self.scan = msg

    def get_sector_indices(self, msg: LaserScan, angle_min, angle_max):
        # convert angles to indices safely
        if msg is None:
            return 0, -1
        amin = msg.angle_min
        amax = msg.angle_max
        ainc = msg.angle_increment
        n = len(msg.ranges)
        # clamp
        start_idx = int(max(0, math.floor((angle_min - amin) / ainc)))
        end_idx = int(min(n - 1, math.ceil((angle_max - amin) / ainc)))
        return start_idx, end_idx

    def min_in_sector(self, msg: LaserScan, angle_center, angle_width):
        half = angle_width / 2.0
        start, end = self.get_sector_indices(msg, angle_center - half, angle_center + half)
        if start > end:
            return float('inf')
        vals = [r for r in msg.ranges[start:end+1] if not math.isinf(r) and not math.isnan(r)]
        if not vals:
            return float('inf')
        return min(vals)

    def avg_in_sector(self, msg: LaserScan, angle_center, angle_width):
        half = angle_width / 2.0
        start, end = self.get_sector_indices(msg, angle_center - half, angle_center + half)
        if start > end:
            return 0.0
        vals = [r for r in msg.ranges[start:end+1] if not math.isinf(r) and not math.isnan(r)]
        if not vals:
            return 0.0
        return sum(vals) / len(vals)

    def timer_cb(self):
        if self.scan is None:
            # no scan yet
            return

        msg = Twist()
        front_min = self.min_in_sector(self.scan, 0.0, self.front_angle)

        # debug logging occasionally
        # self.get_logger().debug(f'front_min: {front_min:.3f}')

        threshold = self.min_distance if self.state == 'forward' else (self.min_distance + self.hysteresis)

        if front_min > threshold:
            # path is clear
            self.state = 'forward'
            msg.linear.x = self.forward_speed
            msg.angular.z = 0.0
            self.pub.publish(msg)
            return

        # obstacle detected in front -> rotate
        self.state = 'rotate'

        # compare average left vs right to choose direction
        left_avg = self.avg_in_sector(self.scan, self.side_angle/2.0, self.side_angle)
        right_avg = self.avg_in_sector(self.scan, -self.side_angle/2.0, self.side_angle)

        # if left is more free -> turn left (positive z), else turn right
        if left_avg > right_avg:
            self.rotate_dir = 1
        else:
            self.rotate_dir = -1

        msg.linear.x = 0.0
        msg.angular.z = self.rotate_dir * self.turn_speed
        self.pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = AutoAvoid()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # stop robot
        t = Twist()
        t.linear.x = 0.0
        t.angular.z = 0.0
        node.pub.publish(t)
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
A simple keyboard teleop node for ROS2 that publishes to /cmd_vel.
Run it in a terminal (not via launch) so it can read keyboard input.
"""
import sys
import termios
import tty
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

# Key mapping
move_bindings = {
    'w': (1, 0),
    's': (-1, 0),
    'a': (0, 1),
    'd': (0, -1),
    'q': (1, 1),
    'e': (1, -1),
    'z': (-1, 1),
    'c': (-1, -1),
}

speed_bindings = {
    '1': (0.5, 0.5),
    '2': (1.0, 1.0),
    '3': (1.5, 1.5),
}

msg_instructions = '''
Keyboard Teleop -- control the robot using WASD keys
---------------------------
Moving around:
   q    w    e
   a    s    d
   z    x    c

w/s : forward/back
a/d : rotate left/right (when used alone)
q/e/z/c : combinations

1/2/3 : set speed multiplier (default 1)
space or x : stop
CTRL-C to quit
'''

class TeleopNode(Node):
    def __init__(self):
        super().__init__('teleop_keyboard')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)  # 添加斜杠
        # 增强默认速度：更快的线速度和角速度
        self.linear_speed = 1.2
        self.angular_speed = 2.4
        self.get_logger().info('Keyboard teleop node started')

    def publish_twist(self, lin, ang):
        msg = Twist()
        msg.linear.x = lin
        msg.angular.z = ang
        self.pub.publish(msg)
        self.get_logger().info(f'Publishing: linear={lin:.2f}, angular={ang:.2f}')


def get_key(timeout=0.1):
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        rlist = []
        # use select so it doesn't block indefinitely
        import select
        rlist, _, _ = select.select([fd], [], [], timeout)
        if rlist:
            key = sys.stdin.read(1)
        else:
            key = ''
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return key


def main(args=None):
    print(msg_instructions)
    rclpy.init(args=args)
    node = TeleopNode()

    try:
        speed_mul = 1.0
        while rclpy.ok():
            key = get_key()
            if key == '\x03':  # ctrl-c
                break
            if key in move_bindings:
                linear_dir, ang_dir = move_bindings[key]
                lin = linear_dir * node.linear_speed * speed_mul
                ang = ang_dir * node.angular_speed * speed_mul
                node.publish_twist(lin, ang)
            elif key in speed_bindings:
                lin_s, ang_s = speed_bindings[key]
                node.linear_speed = lin_s
                node.angular_speed = ang_s
                print(f"Speeds set: linear={lin_s} m/s, angular={ang_s} rad/s")
            elif key == ' ' or key == 'x':
                node.publish_twist(0.0, 0.0)
                print("Stopping")
            elif key == '':
                # no key pressed, continue
                pass
            else:
                # unknown key -> stop
                node.publish_twist(0.0, 0.0)
                print(f"Unknown key: {key}, stopping")
    except Exception as e:
        print(e)
    finally:
        # stop the robot before exit
        node.publish_twist(0.0, 0.0)
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
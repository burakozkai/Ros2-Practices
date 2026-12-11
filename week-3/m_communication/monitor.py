import rclpy
from rclpy.node import Node
from my_interfaces.msg import RobotStatus

class Monitor(Node):
    def __init__(self):
        super().__init__('monitor')
        self.declare_parameter('low_battery_threshold', 20.0)

        self.subscription = self.create_subscription(
            RobotStatus,
            'robot_status',
            self.listener_callback,
            10
        )

    def listener_callback(self, msg):
        threshold = float(self.get_parameter('low_battery_threshold').value)
        if msg.battery < threshold:
            self.get_logger().warn(f"DIKKAT! Batarya kritik seviyede: %{msg.battery:.1f}")
        else:
            self.get_logger().info(f"Batarya: %{msg.battery:.1f} | Hiz: {msg.speed} m/s")

def main(args=None):
    rclpy.init(args=args)
    node = Monitor()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()

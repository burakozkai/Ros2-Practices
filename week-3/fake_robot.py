import rclpy
from rclpy.node import Node
from my_interfaces.msg import RobotStatus
from my_interfaces.srv import SetSpeedLimit
from std_srvs.srv import Trigger
from rcl_interfaces.msg import SetParametersResult 

class FakeRobot(Node):
    def __init__(self):
        super().__init__('fake_robot')

        self.declare_parameter('robot_name', 'AlphaBot')
        self.declare_parameter('publish_rate', 1.0)
        self.declare_parameter('battery_drain_per_sec', 2.0)
        self.declare_parameter('low_battery_threshold', 20.0)

        self.robot_name = str(self.get_parameter('robot_name').value)
        self.publish_rate = float(self.get_parameter('publish_rate').value)
        self.battery_drain_per_sec = float(
            self.get_parameter('battery_drain_per_sec').value
        )
        self.low_battery_threshold = float(
            self.get_parameter('low_battery_threshold').value
        )    
        self.battery = 100.0
        self.speed = 1.0
        self.emergency_stop = False

        self.add_on_set_parameters_callback(self.on_set_parameters)
        self.publisher_ = self.create_publisher(RobotStatus, 'robot_status', 10)
        self.timer = self.create_timer(1.0 / self.publish_rate, self.publish_status)
        
        # Servisler
        self.speed_srv = self.create_service(SetSpeedLimit, 'set_speed_limit', self.set_speed_callback)
        self.reset_srv = self.create_service(Trigger, 'reset_battery', self.reset_battery_callback)

    def on_set_parameters(self, params):
        for param in params:
            if param.name in(
                'publish_rate',
                'battery_drain_per_sec',
                'low_battery_threshold',
            ):
                val = float(param.value)
                if val <= 0.0:
                    return SetParametersResult(
                        successful=False,
                        reason=f"{param.name} sıfırıdan büyük olmalıdır.",
                    )   
        return SetParametersResult(successful=True)

    def publish_status(self):
        self.robot_name = str(self.get_parameter('robot_name').value)
        new_rate = float(self.get_parameter('publish_rate').value)
        self.battery_drain_per_sec = float(
            self.get_parameter('battery_drain_per_sec').value)
        self.low_battery_threshold = float(
            self.get_parameter('low_battery_threshold').value)
        if abs(new_rate - self.publish_rate) > 1e-6:
            self.publish_rate = new_rate
            self.timer.cancel()
            self.timer = self.create_timer(1.0 / self.publish_rate, self.publish_status)
    
        msg = RobotStatus()
        msg.name = self.robot_name
        if self.battery > 0.0:
            drain = self.battery_drain_per_sec / self.publish_rate
            self.battery = max(0.0, self.battery - drain)

        if self.battery <= self.low_battery_threshold:
            self.get_logger().warn(
                f"[{self.robot_name}] Düşük batarya: %{self.battery:.1f} (Eşik: %{self.low_battery_threshold:.1f})"
            )
        msg.battery = self.battery
        msg.speed = self.speed
        msg.emergency_stop = self.emergency_stop
        msg.stamp = self.get_clock().now().to_msg()
        
        self.publisher_.publish(msg)

    def set_speed_callback(self, request, response):
        if 0.0 <= request.limit <= 2.0:
            self.speed = request.limit
            response.success = True
            response.message = "Hiz basariyla guncellendi."
        else:
            response.success = False
            response.message = "Hata: Limit 0-2.0 m/s arasinda olmali!"
        return response

    def reset_battery_callback(self, request, response):
        self.battery = 100.0
        response.success = True
        response.message = "Batarya %100'e sifirlandi."
        return response

def main(args=None):
    rclpy.init(args=args)
    node = FakeRobot()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()

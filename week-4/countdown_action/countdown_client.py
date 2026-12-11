import sys
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node

from my_interfaces.action import Countdown


class CountdownActionClient(Node):
    def __init__(self):
        super().__init__('countdown_action_client')
        self._action_client = ActionClient(self, Countdown, 'countdown')

    def send_goal(self, start_from: int):
        self.get_logger().info('/countdown action server bekleniyor...')
        self._action_client.wait_for_server()

        goal_msg = Countdown.Goal()
        goal_msg.start_from = start_from

        self.get_logger().info(f'Goal gonderiliyor: start_from={start_from}')
        send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback,
        )
        send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().warn('Goal sunucu tarafindan REDDEDILDI.')
            rclpy.shutdown()
            return

        self.get_logger().info('Goal sunucu tarafindan KABUL EDILDI.')
        get_result_future = goal_handle.get_result_async()
        get_result_future.add_done_callback(self.get_result_callback)

    def feedback_callback(self, feedback_msg):
        feedback = feedback_msg.feedback
        self.get_logger().info(f'Feedback alindi -> current: {feedback.current}')

    def get_result_callback(self, future):
        result = future.result().result
        self.get_logger().info(
            f'Sonuc alindi -> finished: {result.finished}, steps_done: {result.steps_done}'
        )
        rclpy.shutdown()


def main(args=None):
    rclpy.init(args=args)
    client = CountdownActionClient()

    start_from = 5
    if len(sys.argv) > 1:
        try:
            start_from = int(sys.argv[1])
        except ValueError:
            client.get_logger().warn('Gecersiz arguman, varsayilan start_from=5 kullaniliyor.')

    client.send_goal(start_from)
    rclpy.spin(client)


if __name__ == '__main__':
    main()
import time
import rclpy
from rclpy.action import ActionServer, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node

from my_interfaces.action import Countdown


class CountdownActionServer(Node):
    def __init__(self):
        super().__init__('countdown_action_server')
        self._action_server = ActionServer(
            self,
            Countdown,
            'countdown',
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            callback_group=ReentrantCallbackGroup(),
        )
        self.get_logger().info('/countdown Action Server hazir.')

    def goal_callback(self, goal_request):
        self.get_logger().info(f'Yeni goal geldi: start_from={goal_request.start_from}')
        if goal_request.start_from < 0:
            self.get_logger().warn('start_from 0 dan kucuk! Goal reddedildi (REJECT).')
            return GoalResponse.REJECT
        self.get_logger().info('Goal kabul edildi (ACCEPT).')
        return GoalResponse.ACCEPT

    async def execute_callback(self, goal_handle):
        feedback_msg = Countdown.Feedback()
        current = goal_handle.request.start_from
        steps_done = 0

        while current >= 0:
            feedback_msg.current = current
            self.get_logger().info(f'Feedback: current={current}')
            goal_handle.publish_feedback(feedback_msg)

            current -= 1
            steps_done += 1
            time.sleep(1.0)

        goal_handle.succeed()
        result = Countdown.Result()
        result.finished = True
        result.steps_done = steps_done
        self.get_logger().info(
            f'Tamamlandi -> finished={result.finished}, steps_done={result.steps_done}'
        )
        return result


def main(args=None):
    rclpy.init(args=args)
    node = CountdownActionServer()
    executor = MultiThreadedExecutor()
    rclpy.spin(node, executor=executor)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
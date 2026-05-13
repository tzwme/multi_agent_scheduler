"""
multi_agent_scheduler.py
多 Agent 协作机器人任务调度系统示例框架
"""

import time
import threading
from queue import Queue
import random

# -----------------------------
# 任务定义
# -----------------------------
class Task:
    def __init__(self, task_id, priority=1, location=(0, 0)):
        self.task_id = task_id
        self.priority = priority
        self.location = location
        self.assigned_robot = None

# -----------------------------
# 机器人定义
# -----------------------------
class Robot:
    def __init__(self, robot_id, location=(0,0)):
        self.robot_id = robot_id
        self.location = location
        self.current_task = None

    def move_to(self, location):
        # 简单模拟移动
        print(f"[Robot-{self.robot_id}] Moving from {self.location} to {location}")
        time.sleep(random.uniform(0.1, 0.5))  # 模拟移动时间
        self.location = location

    def execute_task(self, task):
        self.current_task = task
        print(f"[Robot-{self.robot_id}] Executing Task-{task.task_id}")
        self.move_to(task.location)
        time.sleep(random.uniform(0.2, 0.5))  # 模拟执行时间
        print(f"[Robot-{self.robot_id}] Completed Task-{task.task_id}")
        self.current_task = None

# -----------------------------
# 任务感知 Agent
# -----------------------------
class TaskPerceptionAgent(threading.Thread):
    def __init__(self, task_queue):
        super().__init__()
        self.task_queue = task_queue
        self.running = True

    def run(self):
        task_id = 1
        while self.running:
            # 模拟任务生成
            new_task = Task(task_id=task_id, priority=random.randint(1,3),
                            location=(random.randint(0,10), random.randint(0,10)))
            print(f"[TaskAgent] New Task-{task_id} generated at {new_task.location}")
            self.task_queue.put(new_task)
            task_id += 1
            time.sleep(random.uniform(0.5, 1.5))  # 新任务间隔

    def stop(self):
        self.running = False

# -----------------------------
# 协作调度 Agent
# -----------------------------
class CollaborationAgent(threading.Thread):
    def __init__(self, robots, task_queue):
        super().__init__()
        self.robots = robots
        self.task_queue = task_queue
        self.running = True

    def run(self):
        while self.running:
            if not self.task_queue.empty():
                task = self.task_queue.get()
                # 简单策略：分配最近空闲机器人
                available_robots = [r for r in self.robots if r.current_task is None]
                if available_robots:
                    robot = min(available_robots,
                                key=lambda r: self.distance(r.location, task.location))
                    task.assigned_robot = robot.robot_id
                    threading.Thread(target=robot.execute_task, args=(task,)).start()
                    print(f"[CollabAgent] Assigned Task-{task.task_id} to Robot-{robot.robot_id}")
            time.sleep(0.1)

    def distance(self, loc1, loc2):
        return ((loc1[0]-loc2[0])**2 + (loc1[1]-loc2[1])**2)**0.5

    def stop(self):
        self.running = False

# -----------------------------
# 主程序
# -----------------------------
if __name__ == "__main__":
    # 初始化任务队列和机器人
    task_queue = Queue()
    robots = [Robot(robot_id=i+1, location=(0,0)) for i in range(3)]

    # 启动任务感知 Agent
    task_agent = TaskPerceptionAgent(task_queue)
    task_agent.start()

    # 启动协作调度 Agent
    collab_agent = CollaborationAgent(robots, task_queue)
    collab_agent.start()

    try:
        # 主线程可用于监控或UI
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping agents...")
        task_agent.stop()
        collab_agent.stop()
        task_agent.join()
        collab_agent.join()
        print("All agents stopped.")
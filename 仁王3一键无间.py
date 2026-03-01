from pynput import keyboard, mouse
import threading
import time
from dataclasses import dataclass
from typing import List

@dataclass
class ClickAction:
    delay: float  # 延迟时间（秒）
    
class EnhancedMouseScript:
    def __init__(self):
        self.is_running = False
        self.should_exit = False
        self.click_count = 0
        self.start_time = None
        self.keyboard_listener = None
        self.mouse_controller = mouse.Controller()
        
        # 定义点击序列：延迟时间（单位：秒）
        self.click_sequence = [
            ClickAction(1.280),   
            ClickAction(0.900),   
            ClickAction(0.860),   
            ClickAction(0.900),
            ClickAction(1.300),
        ]
        
    def main_loop(self):
        """主循环"""
        sequence_index = 0
        
        while not self.should_exit:
            if self.is_running:
                if sequence_index == 0:
                    self.start_time = time.time()
                    print(f"\n[开始执行] 点击序列 | 已点击次数: {self.click_count}")
                
                # 执行点击
                self.mouse_controller.click(mouse.Button.left)
                self.click_count += 1
                
                print(f"点击 #{self.click_count} | 序列步骤: {sequence_index+1}/{len(self.click_sequence)}")
                
                # 获取当前步骤的延迟
                current_delay = self.click_sequence[sequence_index].delay
                
                # 延迟（可中断）
                if not self.wait_with_interrupt(current_delay):
                    sequence_index = 0
                    continue
                
                # 移动到下一个步骤
                sequence_index = (sequence_index + 1) % len(self.click_sequence)
                
                # 如果回到序列开始，显示统计信息
                if sequence_index == 0 and self.start_time:
                    elapsed = time.time() - self.start_time
                    print(f"[完成一轮] 用时: {elapsed:.2f}秒")
            else:
                time.sleep(0.1)
    
    def wait_with_interrupt(self, seconds):
        """可中断的延迟"""
        check_interval = 0.1
        steps = int(seconds / check_interval)
        
        for i in range(steps):
            if not self.is_running or self.should_exit:
                return False
            time.sleep(check_interval)
        
        # 处理剩余时间
        remainder = seconds - steps * check_interval
        if remainder > 0:
            time.sleep(remainder)
        
        return True if self.is_running and not self.should_exit else False
    
    def on_press(self, key):
        """键盘事件处理"""
        try:
            if key == keyboard.Key.f10:
                self.toggle_running()
            elif key == keyboard.Key.f11:
                # self.exit_program()
                self.pause_program()
            elif key == keyboard.Key.f9:
                self.show_status()
        except AttributeError:
            pass
    
    def toggle_running(self):
        """切换运行状态"""
        
        if self.is_running:
            pass
        else:
            self.is_running = not self.is_running
            print(f"\n{'='*40}")
            print("状态: 运行中")
            print(f"{'='*40}")
    
    def show_status(self):
        """显示状态信息（按F9触发）"""
        status = "运行中" if self.is_running else "已停止"
        print(f"\n{'='*40}")
        print(f"当前状态: {status}")
        print(f"总计点击次数: {self.click_count}")
        print("点击序列配置:")
        for i, action in enumerate(self.click_sequence, 1):
            print(f"  步骤{i}: 延迟 {action.delay*1000:.0f}ms")
        print(f"控制热键:")
        print(f"  F10: 开始/停止")
        print(f"  F11: 退出程序")
        print(f"  F9: 显示本状态")
        print(f"{'='*40}")
    
    def start_listener(self):
        """启动键盘监听"""
        print("="*50)
        print("鼠标自动点击脚本 v1.0")
        print("="*50)
        print("点击序列配置:")
        for i, action in enumerate(self.click_sequence, 1):
            print(f"  步骤{i}: 点击 → 延迟 {action.delay*1000:.0f}ms")
        print("\n控制热键:")
        print("  F10: 开始/停止自动点击")
        print("  F11: 退出程序")
        print("  F9: 显示状态信息")
        print("\n注意: 程序运行时，鼠标会按照上述序列自动点击")
        print("="*50)
        print("当前状态: 已停止 (按F10开始)")
        
        with keyboard.Listener(on_press=self.on_press) as listener:
            self.keyboard_listener = listener
            listener.join()
    
    def pause_program(self):
        """暂停程序（按F11触发）"""
        print(f"\n{'='*40}")
        print("状态: 已停止")
        print(f"{'='*40}")
        self.is_running = False
    
    def exit_program(self):
        """退出程序"""
        print(f"\n{'='*40}")
        print("正在退出程序...")
        print(f"最终统计:")
        print(f"  - 总计点击次数: {self.click_count}")
        print(f"  - 最终状态: {'运行中' if self.is_running else '已停止'}")
        print(f"{'='*40}")
        
        self.should_exit = True
        self.is_running = False
        time.sleep(0.3)
        
        if self.keyboard_listener:
            self.keyboard_listener.stop()

if __name__ == "__main__":
    script = EnhancedMouseScript()
    
    # 启动主循环线程
    main_thread = threading.Thread(target=script.main_loop, daemon=True)
    main_thread.start()
    
    # 启动键盘监听
    try:
        script.start_listener()
    except KeyboardInterrupt:
        script.exit_program()
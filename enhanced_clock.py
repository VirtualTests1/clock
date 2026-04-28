from datetime import datetime
import tkinter as tk
import math
import sys


class EnhancedClock:
    def __init__(self):
        self.root = tk.Tk()
        
        # 窗口配置
        self.window_width = 600
        self.window_height = 600
        self.is_always_on_top = False
        self.is_borderless = False
        self.is_transparent = False
        self.is_dragging = False
        self.drag_offset_x = 0
        self.drag_offset_y = 0
        
        # 时钟配置
        self.center_x = 300
        self.center_y = 300
        self.clock_radius = 200
        
        # 指针样式配置
        self.hand_style = "line"  # "line", "icon"
        self.smooth_animation = True
        
        # 背景色配置
        self.current_time_period = None
        
        # 设置窗口
        self.setup_window()
        
        # 创建画布
        self.canvas = tk.Canvas(
            self.root, 
            width=self.window_width, 
            height=self.window_height,
            highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # 绘制表盘
        self.draw_clock_face()
        
        # 创建指针
        self.create_hands()
        
        # 绑定事件
        self.bind_events()
        
        # 启动时钟更新
        self.update_clock()
        
    def setup_window(self):
        """设置窗口基本属性"""
        self.root.title("Enhanced Clock")
        self.root.geometry(f"{self.window_width}x{self.window_height}")
        self.root.resizable(True, True)
        self.root.minsize(300, 300)
        
        # 设置默认背景色
        self.update_background_color()
        
        # 尝试设置图标
        try:
            self.root.iconbitmap(r"./img/icon/clock-icon.ico")
        except:
            pass
        
    def get_time_period(self):
        """根据当前时间获取时段"""
        hour = datetime.now().hour
        if 6 <= hour < 12:
            return "morning"
        elif 12 <= hour < 18:
            return "afternoon"
        elif 18 <= hour < 24:
            return "evening"
        else:
            return "night"
            
    def get_background_colors(self, period):
        """根据时段获取背景色"""
        color_schemes = {
            "morning": {
                "bg": "#87CEEB",
                "face_start": "#FFE4B5",
                "face_end": "#FFE4E1",
                "border": "#CD853F"
            },
            "afternoon": {
                "bg": "#FFD700",
                "face_start": "#FFFACD",
                "face_end": "#F0E68C",
                "border": "#DAA520"
            },
            "evening": {
                "bg": "#FF6347",
                "face_start": "#FFB6C1",
                "face_end": "#FFA07A",
                "border": "#DC143C"
            },
            "night": {
                "bg": "#191970",
                "face_start": "#2F4F4F",
                "face_end": "#1C1C1C",
                "border": "#4682B4"
            }
        }
        return color_schemes.get(period, color_schemes["night"])
        
    def update_background_color(self):
        """根据当前时段更新背景色"""
        period = self.get_time_period()
        if period != self.current_time_period:
            self.current_time_period = period
            colors = self.get_background_colors(period)
            self.root.configure(bg=colors["bg"])
            
    def draw_gradient_oval(self, x1, y1, x2, y2, color1, color2, border_color, border_width=3):
        """绘制带渐变效果的椭圆"""
        # 绘制外部阴影效果
        shadow_offset = 5
        self.canvas.create_oval(
            x1 + shadow_offset, y1 + shadow_offset,
            x2 + shadow_offset, y2 + shadow_offset,
            fill="#333333", outline=""
        )
        
        # 绘制边框
        self.canvas.create_oval(
            x1 - border_width, y1 - border_width,
            x2 + border_width, y2 + border_width,
            outline=border_color, width=border_width * 2
        )
        
        # 绘制内部渐变（通过多层椭圆模拟）
        steps = 20
        for i in range(steps):
            ratio = i / steps
            r1, g1, b1 = self.hex_to_rgb(color1)
            r2, g2, b2 = self.hex_to_rgb(color2)
            
            r = int(r1 + (r2 - r1) * ratio)
            g = int(g1 + (g2 - g1) * ratio)
            b = int(b1 + (b2 - b1) * ratio)
            
            color = f"#{r:02x}{g:02x}{b:02x}"
            
            offset = i * 2
            self.canvas.create_oval(
                x1 + offset, y1 + offset,
                x2 - offset, y2 - offset,
                fill=color, outline=""
            )
            
    def hex_to_rgb(self, hex_color):
        """将十六进制颜色转换为RGB"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        
    def draw_clock_face(self):
        """绘制表盘，包括刻度、数字标度等"""
        colors = self.get_background_colors(self.get_time_period())
        
        # 绘制渐变表盘
        self.draw_gradient_oval(
            self.center_x - self.clock_radius,
            self.center_y - self.clock_radius,
            self.center_x + self.clock_radius,
            self.center_y + self.clock_radius,
            colors["face_start"],
            colors["face_end"],
            colors["border"]
        )
        
        # 绘制刻度和数字
        self.draw_ticks_and_numbers()
        
        # 绘制中心点
        self.canvas.create_oval(
            self.center_x - 8, self.center_y - 8,
            self.center_x + 8, self.center_y + 8,
            fill="#333333", outline=""
        )
        self.canvas.create_oval(
            self.center_x - 4, self.center_y - 4,
            self.center_x + 4, self.center_y + 4,
            fill="#FFD700", outline=""
        )
        
    def draw_ticks_and_numbers(self):
        """绘制刻度和数字标度"""
        for i in range(60):
            angle = math.radians(i * 6 - 90)
            
            # 计算刻度位置
            if i % 5 == 0:
                # 长刻度（小时刻度）
                outer_radius = self.clock_radius - 15
                inner_radius = self.clock_radius - 35
                tick_width = 4
                tick_color = "#333333"
                
                # 绘制数字
                number_radius = self.clock_radius - 50
                num_x = self.center_x + number_radius * math.cos(angle)
                num_y = self.center_y + number_radius * math.sin(angle)
                
                hour_number = (i // 5) if i != 0 else 12
                self.canvas.create_text(
                    num_x, num_y,
                    text=str(hour_number),
                    font=("Arial", 18, "bold"),
                    fill="#333333"
                )
            else:
                # 短刻度（分钟刻度）
                outer_radius = self.clock_radius - 15
                inner_radius = self.clock_radius - 25
                tick_width = 2
                tick_color = "#666666"
            
            # 计算刻度端点
            x1 = self.center_x + inner_radius * math.cos(angle)
            y1 = self.center_y + inner_radius * math.sin(angle)
            x2 = self.center_x + outer_radius * math.cos(angle)
            y2 = self.center_y + outer_radius * math.sin(angle)
            
            # 绘制刻度
            self.canvas.create_line(
                x1, y1, x2, y2,
                width=tick_width,
                fill=tick_color,
                capstyle=tk.ROUND
            )
            
    def create_hands(self):
        """创建时钟指针"""
        if self.hand_style == "line":
            # 线条样式指针
            self.hour_hand = self.canvas.create_line(
                self.center_x, self.center_y,
                self.center_x, self.center_y - 100,
                width=8,
                fill="#333333",
                capstyle=tk.ROUND,
                tags="hour_hand"
            )
            
            self.minute_hand = self.canvas.create_line(
                self.center_x, self.center_y,
                self.center_x, self.center_y - 140,
                width=5,
                fill="#666666",
                capstyle=tk.ROUND,
                tags="minute_hand"
            )
            
            self.second_hand = self.canvas.create_line(
                self.center_x, self.center_y,
                self.center_x, self.center_y - 160,
                width=2,
                fill="#FF0000",
                capstyle=tk.ROUND,
                tags="second_hand"
            )
        else:
            # 图标样式指针
            self.hour_hand = self.create_icon_hand("#333333", 100, "hour")
            self.minute_hand = self.create_icon_hand("#666666", 140, "minute")
            self.second_hand = self.create_icon_hand("#FF0000", 160, "second")
            
    def create_icon_hand(self, color, length, hand_type):
        """创建图标样式的指针"""
        # 创建简单的图标指针（多边形）
        points = [
            self.center_x, self.center_y - length,
            self.center_x - 5, self.center_y,
            self.center_x + 5, self.center_y
        ]
        return self.canvas.create_polygon(
            points,
            fill=color,
            outline=color,
            tags=f"{hand_type}_hand"
        )
        
    def calculate_hand_endpoint(self, angle, length):
        """根据角度计算指针终点"""
        # 修正坐标系（0度在顶部）
        rad = math.radians(angle - 90)
        x = self.center_x + length * math.cos(rad)
        y = self.center_y + length * math.sin(rad)
        return x, y
        
    def update_hand_position(self, hand, angle, length):
        """更新指针位置"""
        if self.hand_style == "line":
            x, y = self.calculate_hand_endpoint(angle, length)
            self.canvas.coords(
                hand,
                self.center_x, self.center_y,
                x, y
            )
        else:
            # 图标指针旋转
            x, y = self.calculate_hand_endpoint(angle, length)
            # 简单实现：重新定位多边形
            if length == 100:  # 时针
                points = [
                    self.center_x, y,
                    self.center_x - 5, self.center_y,
                    self.center_x + 5, self.center_y
                ]
            elif length == 140:  # 分针
                points = [
                    self.center_x, y,
                    self.center_x - 4, self.center_y,
                    self.center_x + 4, self.center_y
                ]
            else:  # 秒针
                points = [
                    self.center_x, y,
                    self.center_x - 2, self.center_y,
                    self.center_x + 2, self.center_y
                ]
            self.canvas.coords(hand, *points)
            
    def update_clock(self):
        """更新时钟显示"""
        now = datetime.now()
        
        # 计算当前时间角度
        if self.smooth_animation:
            # 平滑动画：使用毫秒级精度
            second = now.second + now.microsecond / 1000000
            minute = now.minute + second / 60
            hour = (now.hour % 12) + minute / 60
        else:
            # 跳秒效果
            second = now.second
            minute = now.minute
            hour = now.hour % 12
        
        # 计算角度
        second_angle = second * 6
        minute_angle = minute * 6
        hour_angle = hour * 30
        
        # 更新指针位置
        self.update_hand_position(self.hour_hand, hour_angle, 100)
        self.update_hand_position(self.minute_hand, minute_angle, 140)
        self.update_hand_position(self.second_hand, second_angle, 160)
        
        # 更新背景色（每分钟检查一次）
        if now.second == 0:
            self.update_background_color()
        
        # 安排下一次更新
        if self.smooth_animation:
            # 平滑动画：每50ms更新一次
            self.root.after(50, self.update_clock)
        else:
            # 跳秒效果：每秒更新一次
            self.root.after(1000, self.update_clock)
            
    def bind_events(self):
        """绑定事件处理"""
        # 鼠标事件
        self.canvas.bind("<Enter>", self.on_mouse_enter)
        self.canvas.bind("<Leave>", self.on_mouse_leave)
        
        # 拖拽移动事件
        self.canvas.bind("<Button-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.do_drag)
        self.canvas.bind("<ButtonRelease-1>", self.stop_drag)
        
        # 右键菜单
        self.canvas.bind("<Button-3>", self.show_context_menu)
        
        # 创建右键菜单
        self.create_context_menu()
        
    def create_context_menu(self):
        """创建右键菜单"""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="置顶", command=self.toggle_always_on_top)
        self.context_menu.add_command(label="无边框", command=self.toggle_borderless)
        self.context_menu.add_command(label="透明", command=self.toggle_transparent)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="切换指针样式", command=self.toggle_hand_style)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="退出", command=self.root.quit)
        
    def show_context_menu(self, event):
        """显示右键菜单"""
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()
            
    def toggle_always_on_top(self):
        """切换窗口置顶状态"""
        self.is_always_on_top = not self.is_always_on_top
        self.root.attributes("-topmost", self.is_always_on_top)
        self.update_context_menu_labels()
        
    def toggle_borderless(self):
        """切换无边框状态"""
        self.is_borderless = not self.is_borderless
        self.root.overrideredirect(self.is_borderless)
        self.update_context_menu_labels()
        
    def toggle_transparent(self):
        """切换透明状态"""
        self.is_transparent = not self.is_transparent
        if self.is_transparent:
            self.root.attributes("-alpha", 0.7)
        else:
            self.root.attributes("-alpha", 1.0)
        self.update_context_menu_labels()
        
    def toggle_hand_style(self):
        """切换指针样式"""
        self.hand_style = "icon" if self.hand_style == "line" else "line"
        # 清除旧指针
        self.canvas.delete("hour_hand")
        self.canvas.delete("minute_hand")
        self.canvas.delete("second_hand")
        # 创建新指针
        self.create_hands()
        # 重新绘制表盘背景（因为指针在背景之上）
        self.canvas.tag_raise("hour_hand")
        self.canvas.tag_raise("minute_hand")
        self.canvas.tag_raise("second_hand")
        
    def update_context_menu_labels(self):
        """更新右键菜单标签"""
        # 由于tkinter Menu没有简单的方法直接修改标签，这里简化处理
        pass
        
    def on_mouse_enter(self, event):
        """鼠标进入事件"""
        # 显示时间提示
        now = datetime.now()
        time_str = now.strftime("%Y-%m-%d %H:%M:%S")
        
        # 创建提示框
        self.tooltip = tk.Toplevel(self.root)
        self.tooltip.overrideredirect(True)
        self.tooltip.attributes("-topmost", True)
        
        # 计算提示框位置
        x = event.x_root + 15
        y = event.y_root + 15
        
        self.tooltip.geometry(f"+{x}+{y}")
        
        # 创建标签
        label = tk.Label(
            self.tooltip,
            text=time_str,
            font=("Arial", 12),
            bg="#FFFFE0",
            relief=tk.SOLID,
            borderwidth=1,
            padx=5,
            pady=3
        )
        label.pack()
        
        # 启动定时更新
        self.update_tooltip()
        
    def update_tooltip(self):
        """更新提示框时间"""
        if hasattr(self, 'tooltip') and self.tooltip.winfo_exists():
            now = datetime.now()
            time_str = now.strftime("%Y-%m-%d %H:%M:%S")
            
            # 获取所有标签组件
            for widget in self.tooltip.winfo_children():
                if isinstance(widget, tk.Label):
                    widget.config(text=time_str)
            
            # 每秒更新一次
            self.root.after(1000, self.update_tooltip)
            
    def on_mouse_leave(self, event):
        """鼠标离开事件"""
        if hasattr(self, 'tooltip'):
            self.tooltip.destroy()
            delattr(self, 'tooltip')
            
    def start_drag(self, event):
        """开始拖拽"""
        self.is_dragging = True
        self.drag_offset_x = event.x
        self.drag_offset_y = event.y
        
    def do_drag(self, event):
        """执行拖拽"""
        if self.is_dragging:
            x = self.root.winfo_x() + (event.x - self.drag_offset_x)
            y = self.root.winfo_y() + (event.y - self.drag_offset_y)
            self.root.geometry(f"+{x}+{y}")
            
    def stop_drag(self, event):
        """停止拖拽"""
        self.is_dragging = False
        
    def run(self):
        """运行时钟应用"""
        self.root.mainloop()


def main():
    """主函数"""
    app = EnhancedClock()
    app.run()


if __name__ == "__main__":
    main()

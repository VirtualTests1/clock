from datetime import datetime
import tkinter as tk
import math


class EnhancedClock:
    def __init__(self):
        self.root = tk.Tk()
        
        # 窗口配置
        self.base_window_size = 600
        self.current_window_width = self.base_window_size
        self.current_window_height = self.base_window_size
        
        self.is_always_on_top = False
        self.is_borderless = False
        self.is_transparent = False
        self.is_dragging = False
        self.drag_offset_x = 0
        self.drag_offset_y = 0
        
        # 指针样式配置
        self.hand_style = "line"  # "line", "icon"
        self.smooth_animation = True
        
        # 背景色配置
        self.current_time_period = None
        
        # 存储所有表盘元素（用于重绘）
        self.clock_elements = []
        
        # 设置窗口
        self.setup_window()
        
        # 创建画布
        self.canvas = tk.Canvas(
            self.root, 
            width=self.current_window_width, 
            height=self.current_window_height,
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
        self.root.geometry(f"{self.current_window_width}x{self.current_window_height}")
        self.root.resizable(True, True)
        self.root.minsize(300, 300)
        
        # 设置默认背景色
        self.update_background_color()
        
        # 尝试设置图标
        try:
            self.root.iconbitmap(r"./img/icon/clock-icon.ico")
        except:
            pass
        
    def get_scale_factor(self):
        """获取当前缩放比例（基于初始尺寸的比例）"""
        min_dimension = min(self.current_window_width, self.current_window_height)
        return min_dimension / self.base_window_size
        
    def get_center(self):
        """获取表盘中心点坐标"""
        return {
            "x": self.current_window_width / 2,
            "y": self.current_window_height / 2
        }
        
    def get_clock_radius(self):
        """获取表盘半径（基于窗口尺寸的比例）"""
        scale = self.get_scale_factor()
        base_radius = 200
        return base_radius * scale
        
    def get_hand_lengths(self):
        """获取指针长度（基于表盘半径的比例）"""
        radius = self.get_clock_radius()
        return {
            "hour": radius * 0.5,
            "minute": radius * 0.7,
            "second": radius * 0.8
        }
        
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
                "face_start": "#FFFAF0",
                "face_end": "#FFF5EE",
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
                "face_start": "#FFE4E1",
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
        scale = self.get_scale_factor()
        border_width = border_width * scale
        
        # 绘制外部阴影效果（多层阴影增加立体感）
        for i in range(3, 0, -1):
            shadow_offset = i * 2 * scale
            shadow_alpha = 50 + i * 20  # 从深到浅
            shadow_color = f"#{shadow_alpha:02x}{shadow_alpha:02x}{shadow_alpha:02x}"
            element = self.canvas.create_oval(
                x1 + shadow_offset, y1 + shadow_offset,
                x2 + shadow_offset, y2 + shadow_offset,
                fill=shadow_color, outline=""
            )
            self.clock_elements.append(element)
        
        # 绘制边框
        element = self.canvas.create_oval(
            x1 - border_width, y1 - border_width,
            x2 + border_width, y2 + border_width,
            outline=border_color, width=border_width * 2
        )
        self.clock_elements.append(element)
        
        # 绘制内部渐变（通过多层椭圆模拟）
        steps = 30
        for i in range(steps):
            ratio = i / steps
            r1, g1, b1 = self.hex_to_rgb(color1)
            r2, g2, b2 = self.hex_to_rgb(color2)
            
            r = int(r1 + (r2 - r1) * ratio)
            g = int(g1 + (g2 - g1) * ratio)
            b = int(b1 + (b2 - b1) * ratio)
            
            color = f"#{r:02x}{g:02x}{b:02x}"
            
            offset = i * (border_width / steps)
            element = self.canvas.create_oval(
                x1 + offset, y1 + offset,
                x2 - offset, y2 - offset,
                fill=color, outline=""
            )
            self.clock_elements.append(element)
            
    def hex_to_rgb(self, hex_color):
        """将十六进制颜色转换为RGB"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        
    def draw_clock_face(self):
        """绘制表盘，包括刻度、数字标度等"""
        # 清除旧的表盘元素
        self.clear_clock_elements()
        
        center = self.get_center()
        radius = self.get_clock_radius()
        colors = self.get_background_colors(self.get_time_period())
        
        # 绘制渐变表盘
        self.draw_gradient_oval(
            center["x"] - radius,
            center["y"] - radius,
            center["x"] + radius,
            center["y"] + radius,
            colors["face_start"],
            colors["face_end"],
            colors["border"]
        )
        
        # 绘制刻度和数字
        self.draw_ticks_and_numbers()
        
        # 绘制中心点
        center_size = 8 * self.get_scale_factor()
        element = self.canvas.create_oval(
            center["x"] - center_size, center["y"] - center_size,
            center["x"] + center_size, center["y"] + center_size,
            fill="#333333", outline=""
        )
        self.clock_elements.append(element)
        
        inner_center_size = 4 * self.get_scale_factor()
        element = self.canvas.create_oval(
            center["x"] - inner_center_size, center["y"] - inner_center_size,
            center["x"] + inner_center_size, center["y"] + inner_center_size,
            fill="#FFD700", outline=""
        )
        self.clock_elements.append(element)
        
    def draw_ticks_and_numbers(self):
        """绘制刻度和数字标度 - 提升清晰度版本"""
        center = self.get_center()
        radius = self.get_clock_radius()
        scale = self.get_scale_factor()
        
        for i in range(60):
            angle = math.radians(i * 6 - 90)
            
            # 计算刻度位置
            if i % 5 == 0:
                # 长刻度（小时刻度）- 更粗、更长、对比度更高
                outer_radius = radius - 10 * scale
                inner_radius = radius - 40 * scale
                tick_width = 6 * scale
                tick_color = "#1a1a1a"  # 更深的颜色
                
                # 绘制刻度阴影
                shadow_offset = 2 * scale
                shadow_x1 = center["x"] + inner_radius * math.cos(angle) + shadow_offset
                shadow_y1 = center["y"] + inner_radius * math.sin(angle) + shadow_offset
                shadow_x2 = center["x"] + outer_radius * math.cos(angle) + shadow_offset
                shadow_y2 = center["y"] + outer_radius * math.sin(angle) + shadow_offset
                element = self.canvas.create_line(
                    shadow_x1, shadow_y1, shadow_x2, shadow_y2,
                    width=tick_width,
                    fill="#888888",
                    capstyle=tk.ROUND
                )
                self.clock_elements.append(element)
                
                # 绘制主刻度
                x1 = center["x"] + inner_radius * math.cos(angle)
                y1 = center["y"] + inner_radius * math.sin(angle)
                x2 = center["x"] + outer_radius * math.cos(angle)
                y2 = center["y"] + outer_radius * math.sin(angle)
                element = self.canvas.create_line(
                    x1, y1, x2, y2,
                    width=tick_width,
                    fill=tick_color,
                    capstyle=tk.ROUND
                )
                self.clock_elements.append(element)
                
                # 绘制数字 - 更大、更清晰
                number_radius = radius - 55 * scale
                num_x = center["x"] + number_radius * math.cos(angle)
                num_y = center["y"] + number_radius * math.sin(angle)
                
                hour_number = (i // 5) if i != 0 else 12
                
                # 数字阴影
                shadow_offset_num = 2 * scale
                element = self.canvas.create_text(
                    num_x + shadow_offset_num, num_y + shadow_offset_num,
                    text=str(hour_number),
                    font=("Arial", int(20 * scale), "bold"),
                    fill="#555555"
                )
                self.clock_elements.append(element)
                
                # 主数字
                element = self.canvas.create_text(
                    num_x, num_y,
                    text=str(hour_number),
                    font=("Arial", int(20 * scale), "bold"),
                    fill="#0a0a0a"  # 更深的颜色
                )
                self.clock_elements.append(element)
            else:
                # 短刻度（分钟刻度）
                outer_radius = radius - 12 * scale
                inner_radius = radius - 25 * scale
                tick_width = 3 * scale
                tick_color = "#4a4a4a"
            
                # 计算刻度端点
                x1 = center["x"] + inner_radius * math.cos(angle)
                y1 = center["y"] + inner_radius * math.sin(angle)
                x2 = center["x"] + outer_radius * math.cos(angle)
                y2 = center["y"] + outer_radius * math.sin(angle)
                
                # 绘制刻度
                element = self.canvas.create_line(
                    x1, y1, x2, y2,
                    width=tick_width,
                    fill=tick_color,
                    capstyle=tk.ROUND
                )
                self.clock_elements.append(element)
                
    def clear_clock_elements(self):
        """清除所有表盘元素（不包括指针）"""
        for element in self.clock_elements:
            try:
                self.canvas.delete(element)
            except:
                pass
        self.clock_elements = []
        
    def create_hands(self):
        """创建时钟指针"""
        center = self.get_center()
        lengths = self.get_hand_lengths()
        scale = self.get_scale_factor()
        
        # 清除旧指针
        if hasattr(self, 'hour_hand'):
            try:
                self.canvas.delete(self.hour_hand)
            except:
                pass
        if hasattr(self, 'minute_hand'):
            try:
                self.canvas.delete(self.minute_hand)
            except:
                pass
        if hasattr(self, 'second_hand'):
            try:
                self.canvas.delete(self.second_hand)
            except:
                pass
        
        if self.hand_style == "line":
            # 线条样式指针
            self.hour_hand = self.canvas.create_line(
                center["x"], center["y"],
                center["x"], center["y"] - lengths["hour"],
                width=int(8 * scale),
                fill="#222222",
                capstyle=tk.ROUND,
                tags="hour_hand"
            )
            
            self.minute_hand = self.canvas.create_line(
                center["x"], center["y"],
                center["x"], center["y"] - lengths["minute"],
                width=int(5 * scale),
                fill="#555555",
                capstyle=tk.ROUND,
                tags="minute_hand"
            )
            
            self.second_hand = self.canvas.create_line(
                center["x"], center["y"],
                center["x"], center["y"] - lengths["second"],
                width=int(2 * scale),
                fill="#CC0000",
                capstyle=tk.ROUND,
                tags="second_hand"
            )
        else:
            # 图标样式指针 - 修复：使用多边形但真正旋转
            self.hour_hand = self.create_icon_hand("#222222", lengths["hour"], "hour")
            self.minute_hand = self.create_icon_hand("#555555", lengths["minute"], "minute")
            self.second_hand = self.create_icon_hand("#CC0000", lengths["second"], "second")
            
    def create_icon_hand(self, color, length, hand_type):
        """创建图标样式的指针 - 改进版本"""
        center = self.get_center()
        scale = self.get_scale_factor()
        
        # 根据指针类型设置宽度
        if hand_type == "hour":
            width = 8 * scale
        elif hand_type == "minute":
            width = 5 * scale
        else:  # second
            width = 2 * scale
        
        # 创建初始角度为12点方向的多边形
        points = [
            center["x"], center["y"] - length,  # 顶部点
            center["x"] - width, center["y"],      # 左底部
            center["x"] + width, center["y"]       # 右底部
        ]
        
        # 存储指针信息以便后续更新
        hand = self.canvas.create_polygon(
            points,
            fill=color,
            outline=color,
            tags=f"{hand_type}_hand"
        )
        
        # 存储指针的长度和类型，以便更新时使用
        return hand
        
    def calculate_hand_endpoint(self, angle, length):
        """根据角度计算指针终点"""
        center = self.get_center()
        # 修正坐标系（0度在顶部）
        rad = math.radians(angle - 90)
        x = center["x"] + length * math.cos(rad)
        y = center["y"] + length * math.sin(rad)
        return x, y
        
    def update_hand_position(self, hand, angle, length, hand_type):
        """更新指针位置 - 修复版本"""
        center = self.get_center()
        scale = self.get_scale_factor()
        
        if self.hand_style == "line":
            x, y = self.calculate_hand_endpoint(angle, length)
            self.canvas.coords(
                hand,
                center["x"], center["y"],
                x, y
            )
        else:
            # 图标指针：计算旋转多边形
            x, y = self.calculate_hand_endpoint(angle, length)
            
            # 根据指针类型设置宽度
            if hand_type == "hour":
                width = 8 * scale
            elif hand_type == "minute":
                width = 5 * scale
            else:  # second
                width = 2 * scale
            
            # 重新计算多边形点
            # 这是一个简化的三角形，需要考虑旋转
            # 我们需要计算三个点在特定角度的位置
            
            # 计算旋转后的三个点
            rad = math.radians(angle - 90)
            
            # 顶部点（指针尖）
            tip_x = center["x"] + length * math.cos(rad)
            tip_y = center["y"] + length * math.sin(rad)
            
            # 底部两个点（需要垂直于指针方向）
            perp_rad = rad + math.pi / 2  # 垂直方向
            base_left_x = center["x"] + width * math.cos(perp_rad)
            base_left_y = center["y"] + width * math.sin(perp_rad)
            base_right_x = center["x"] - width * math.cos(perp_rad)
            base_right_y = center["y"] - width * math.sin(perp_rad)
            
            points = [
                tip_x, tip_y,
                base_left_x, base_left_y,
                base_right_x, base_right_y
            ]
            
            self.canvas.coords(hand, *points)
            
    def update_clock(self):
        """更新时钟显示"""
        now = datetime.now()
        center = self.get_center()
        lengths = self.get_hand_lengths()
        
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
        
        # 更新指针位置 - 修复：传递指针类型
        self.update_hand_position(self.hour_hand, hour_angle, lengths["hour"], "hour")
        self.update_hand_position(self.minute_hand, minute_angle, lengths["minute"], "minute")
        self.update_hand_position(self.second_hand, second_angle, lengths["second"], "second")
        
        # 确保指针在最上层
        self.canvas.tag_raise(self.second_hand)
        self.canvas.tag_raise(self.minute_hand)
        self.canvas.tag_raise(self.hour_hand)
        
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
        
        # 窗口大小变化事件
        self.root.bind("<Configure>", self.on_window_resize)
        
        # 创建右键菜单
        self.create_context_menu()
        
    def on_window_resize(self, event):
        """窗口大小变化事件处理"""
        # 只处理窗口大小变化，不处理位置变化
        if event.widget == self.root:
            new_width = event.width
            new_height = event.height
            
            # 检查是否真的是大小变化
            if (new_width != self.current_window_width or 
                new_height != self.current_window_height):
                self.current_window_width = new_width
                self.current_window_height = new_height
                
                # 重新绘制表盘
                self.draw_clock_face()
                
                # 重新创建指针
                self.create_hands()
                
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
        # 重新创建指针
        self.create_hands()
        # 确保指针在最上层
        self.canvas.tag_raise(self.hour_hand)
        self.canvas.tag_raise(self.minute_hand)
        self.canvas.tag_raise(self.second_hand)
        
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

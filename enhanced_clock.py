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
        """根据时段获取背景色和元素颜色配置"""
        color_schemes = {
            "morning": {
                # 背景色
                "bg": "#87CEEB",
                "face_start": "#FFFAF0",
                "face_end": "#FFF5EE",
                "border": "#CD853F",
                # 刻度颜色 - 浅色背景用深色
                "major_tick": "#2C1810",      # 深棕色 - 小时刻度
                "minor_tick": "#5C4033",      # 中棕色 - 分钟刻度
                "tick_shadow": "#A0826D",     # 浅棕色 - 刻度阴影
                # 数字颜色
                "number": "#1A0F0A",          # 极深棕色 - 主数字
                "number_shadow": "#6B5344",   # 中棕色 - 数字阴影
                # 描边颜色（用于数字和刻度）
                "stroke": "#FFFFFF"            # 白色描边 - 增加对比度
            },
            "afternoon": {
                # 背景色
                "bg": "#FFD700",
                "face_start": "#FFFACD",
                "face_end": "#F0E68C",
                "border": "#DAA520",
                # 刻度颜色
                "major_tick": "#8B4513",      # 鞍棕色
                "minor_tick": "#CD853F",      # 秘鲁色
                "tick_shadow": "#DEB887",     # 棕褐色
                # 数字颜色
                "number": "#654321",          # 深棕色
                "number_shadow": "#D2B48C",   # 棕褐色
                # 描边颜色
                "stroke": "#FFFFFF"
            },
            "evening": {
                # 背景色
                "bg": "#FF6347",
                "face_start": "#FFE4E1",
                "face_end": "#FFA07A",
                "border": "#DC143C",
                # 刻度颜色
                "major_tick": "#8B0000",      # 暗红色
                "minor_tick": "#CD5C5C",      # 印度红
                "tick_shadow": "#F08080",     # 浅珊瑚色
                # 数字颜色
                "number": "#4A0000",          # 极深红色
                "number_shadow": "#E9967A",   # 深珊瑚色
                # 描边颜色
                "stroke": "#FFFFFF"
            },
            "night": {
                # 背景色 - 深色背景
                "bg": "#191970",
                "face_start": "#2F4F4F",
                "face_end": "#1C1C1C",
                "border": "#4682B4",
                # 刻度颜色 - 深色背景用浅色
                "major_tick": "#F0F8FF",      # 爱丽丝蓝 - 浅色
                "minor_tick": "#B0C4DE",      # 浅钢蓝
                "tick_shadow": "#4682B4",     # 钢蓝 - 深色阴影
                # 数字颜色 - 浅色高对比度
                "number": "#FFFFFF",          # 白色 - 主数字
                "number_shadow": "#1E3A5F",   # 深蓝色 - 数字阴影（深色背景上的阴影效果）
                # 描边颜色 - 深色描边增加浅色数字的轮廓
                "stroke": "#000000"            # 黑色描边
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
        """绘制刻度和数字标度 - 动态颜色版本"""
        center = self.get_center()
        radius = self.get_clock_radius()
        scale = self.get_scale_factor()
        colors = self.get_background_colors(self.get_time_period())
        
        for i in range(60):
            angle = math.radians(i * 6 - 90)
            
            # 计算刻度位置
            if i % 5 == 0:
                # 长刻度（小时刻度）
                outer_radius = radius - 10 * scale
                inner_radius = radius - 45 * scale  # 更长的刻度
                tick_width = 8 * scale  # 更粗的刻度
                
                # 绘制刻度阴影（增加立体感）
                shadow_offset = 3 * scale
                shadow_x1 = center["x"] + inner_radius * math.cos(angle) + shadow_offset
                shadow_y1 = center["y"] + inner_radius * math.sin(angle) + shadow_offset
                shadow_x2 = center["x"] + outer_radius * math.cos(angle) + shadow_offset
                shadow_y2 = center["y"] + outer_radius * math.sin(angle) + shadow_offset
                element = self.canvas.create_line(
                    shadow_x1, shadow_y1, shadow_x2, shadow_y2,
                    width=tick_width,
                    fill=colors["tick_shadow"],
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
                    fill=colors["major_tick"],
                    capstyle=tk.ROUND
                )
                self.clock_elements.append(element)
                
                # 绘制数字 - 带描边效果
                number_radius = radius - 65 * scale
                num_x = center["x"] + number_radius * math.cos(angle)
                num_y = center["y"] + number_radius * math.sin(angle)
                
                hour_number = (i // 5) if i != 0 else 12
                font_size = int(22 * scale)
                font = ("Arial", font_size, "bold")
                
                # 数字描边效果（通过8个方向的偏移绘制）
                stroke_offset = 2 * scale
                stroke_directions = [
                    (-stroke_offset, 0), (stroke_offset, 0),
                    (0, -stroke_offset), (0, stroke_offset),
                    (-stroke_offset, -stroke_offset), (stroke_offset, -stroke_offset),
                    (-stroke_offset, stroke_offset), (stroke_offset, stroke_offset)
                ]
                
                for dx, dy in stroke_directions:
                    element = self.canvas.create_text(
                        num_x + dx, num_y + dy,
                        text=str(hour_number),
                        font=font,
                        fill=colors["stroke"]
                    )
                    self.clock_elements.append(element)
                
                # 数字阴影（增加立体感）
                shadow_offset_num = 3 * scale
                element = self.canvas.create_text(
                    num_x + shadow_offset_num, num_y + shadow_offset_num,
                    text=str(hour_number),
                    font=font,
                    fill=colors["number_shadow"]
                )
                self.clock_elements.append(element)
                
                # 主数字（最上层）
                element = self.canvas.create_text(
                    num_x, num_y,
                    text=str(hour_number),
                    font=font,
                    fill=colors["number"]
                )
                self.clock_elements.append(element)
            else:
                # 短刻度（分钟刻度）
                outer_radius = radius - 12 * scale
                inner_radius = radius - 28 * scale  # 稍长一点
                tick_width = 4 * scale  # 稍粗一点
                
                # 计算刻度端点
                x1 = center["x"] + inner_radius * math.cos(angle)
                y1 = center["y"] + inner_radius * math.sin(angle)
                x2 = center["x"] + outer_radius * math.cos(angle)
                y2 = center["y"] + outer_radius * math.sin(angle)
                
                # 绘制刻度
                element = self.canvas.create_line(
                    x1, y1, x2, y2,
                    width=tick_width,
                    fill=colors["minor_tick"],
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
        """创建时钟指针 - 高区分度版本"""
        center = self.get_center()
        lengths = self.get_hand_lengths()
        scale = self.get_scale_factor()
        
        # 清除旧指针（包括主体和描边）
        # 清除描边指针
        if hasattr(self, 'hour_hand_stroke'):
            try:
                self.canvas.delete(self.hour_hand_stroke)
            except:
                pass
        if hasattr(self, 'minute_hand_stroke'):
            try:
                self.canvas.delete(self.minute_hand_stroke)
            except:
                pass
        if hasattr(self, 'second_hand_stroke'):
            try:
                self.canvas.delete(self.second_hand_stroke)
            except:
                pass
        
        # 清除主体指针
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
            # 线条样式指针 - 高区分度设计
            
            # ============ 时针设计 ============
            # 特点：深蓝色、最宽、有白色描边、端点样式不同、有尾部
            hour_color = "#1A237E"           # 深蓝色 - 与分针的灰色形成强烈对比
            hour_stroke_color = "#E3F2FD"     # 浅蓝色描边 - 增加轮廓清晰度
            hour_width = int(14 * scale)      # 最宽 - 视觉上最突出
            hour_tail_length = 25 * scale     # 尾部长度 - 增加辨识度
            
            # 时针描边（更宽的底层）
            self.hour_hand_stroke = self.canvas.create_line(
                center["x"], center["y"] + hour_tail_length,
                center["x"], center["y"] - lengths["hour"],
                width=int(hour_width + 6 * scale),
                fill=hour_stroke_color,
                capstyle=tk.PROJECTING,
                tags="hour_hand_stroke"
            )
            
            # 时针主体
            self.hour_hand = self.canvas.create_line(
                center["x"], center["y"] + hour_tail_length,
                center["x"], center["y"] - lengths["hour"],
                width=hour_width,
                fill=hour_color,
                capstyle=tk.PROJECTING,
                tags="hour_hand"
            )
            
            # ============ 分针设计 ============
            # 特点：深灰色、中等宽度、有深色描边、不同端点样式、有尾部
            minute_color = "#424242"         # 深灰色 - 与时针的蓝色区分
            minute_stroke_color = "#BDBDBD"   # 浅灰色描边
            minute_width = int(7 * scale)     # 中等宽度 - 比时针细
            minute_tail_length = 35 * scale   # 尾部比时针长
            
            # 分针描边
            self.minute_hand_stroke = self.canvas.create_line(
                center["x"], center["y"] + minute_tail_length,
                center["x"], center["y"] - lengths["minute"],
                width=int(minute_width + 4 * scale),
                fill=minute_stroke_color,
                capstyle=tk.ROUND,
                tags="minute_hand_stroke"
            )
            
            # 分针主体
            self.minute_hand = self.canvas.create_line(
                center["x"], center["y"] + minute_tail_length,
                center["x"], center["y"] - lengths["minute"],
                width=minute_width,
                fill=minute_color,
                capstyle=tk.ROUND,
                tags="minute_hand"
            )
            
            # ============ 秒针设计 ============
            # 特点：红色、最细、有白色描边、不同端点样式、有平衡尾部
            second_color = "#D32F2F"         # 鲜艳红色 - 一眼可辨
            second_stroke_color = "#FFFFFF"   # 白色描边 - 在任何背景上都清晰
            second_width = int(3 * scale)     # 最细
            second_tail_length = 50 * scale   # 最长的尾部 - 平衡视觉
            
            # 秒针描边
            self.second_hand_stroke = self.canvas.create_line(
                center["x"], center["y"] + second_tail_length,
                center["x"], center["y"] - lengths["second"],
                width=int(second_width + 4 * scale),
                fill=second_stroke_color,
                capstyle=tk.BUTT,
                tags="second_hand_stroke"
            )
            
            # 秒针主体
            self.second_hand = self.canvas.create_line(
                center["x"], center["y"] + second_tail_length,
                center["x"], center["y"] - lengths["second"],
                width=second_width,
                fill=second_color,
                capstyle=tk.BUTT,
                tags="second_hand"
            )
        else:
            # 图标样式指针 - 高区分度版本
            # 时针：深蓝色、宽三角形
            # 分针：深灰色、中等三角形
            # 秒针：红色、细三角形
            
            self.hour_hand = self.create_icon_hand(
                "#1A237E",      # 深蓝色
                lengths["hour"], 
                "hour",
                tail_length=25 * scale
            )
            self.minute_hand = self.create_icon_hand(
                "#424242",      # 深灰色
                lengths["minute"], 
                "minute",
                tail_length=35 * scale
            )
            self.second_hand = self.create_icon_hand(
                "#D32F2F",      # 红色
                lengths["second"], 
                "second",
                tail_length=50 * scale
            )
            
    def create_icon_hand(self, color, length, hand_type, tail_length=0):
        """创建图标样式的指针 - 带尾部的高区分度版本"""
        center = self.get_center()
        scale = self.get_scale_factor()
        
        # 根据指针类型设置宽度和描边颜色
        if hand_type == "hour":
            width = 12 * scale
            stroke_color = "#E3F2FD"  # 浅蓝色描边
        elif hand_type == "minute":
            width = 7 * scale
            stroke_color = "#BDBDBD"  # 浅灰色描边
        else:  # second
            width = 3 * scale
            stroke_color = "#FFFFFF"  # 白色描边
        
        # 创建初始角度为12点方向的多边形（带尾部）
        # 形状：箭头形状，带有尾部
        points = [
            center["x"], center["y"] - length,                    # 顶部点（指针尖）
            center["x"] - width, center["y"] - width * 0.3,      # 左肩上
            center["x"] - width * 0.4, center["y"],                # 左肩下
            center["x"] - width * 0.2, center["y"] + tail_length, # 左尾
            center["x"] + width * 0.2, center["y"] + tail_length, # 右尾
            center["x"] + width * 0.4, center["y"],                # 右肩下
            center["x"] + width, center["y"] - width * 0.3         # 右肩上
        ]
        
        # 创建描边（底层，稍大）
        stroke_points = [
            center["x"], center["y"] - length,
            center["x"] - width * 1.3, center["y"] - width * 0.3,
            center["x"] - width * 0.6, center["y"],
            center["x"] - width * 0.3, center["y"] + tail_length,
            center["x"] + width * 0.3, center["y"] + tail_length,
            center["x"] + width * 0.6, center["y"],
            center["x"] + width * 1.3, center["y"] - width * 0.3
        ]
        
        # 存储描边引用
        if hand_type == "hour":
            self.hour_hand_stroke = self.canvas.create_polygon(
                stroke_points,
                fill=stroke_color,
                outline=stroke_color,
                tags=f"{hand_type}_hand_stroke"
            )
        elif hand_type == "minute":
            self.minute_hand_stroke = self.canvas.create_polygon(
                stroke_points,
                fill=stroke_color,
                outline=stroke_color,
                tags=f"{hand_type}_hand_stroke"
            )
        else:  # second
            self.second_hand_stroke = self.canvas.create_polygon(
                stroke_points,
                fill=stroke_color,
                outline=stroke_color,
                tags=f"{hand_type}_hand_stroke"
            )
        
        # 创建主体指针
        hand = self.canvas.create_polygon(
            points,
            fill=color,
            outline=color,
            tags=f"{hand_type}_hand"
        )
        
        return hand
        
    def calculate_hand_endpoint(self, angle, length):
        """根据角度计算指针终点"""
        center = self.get_center()
        # 修正坐标系（0度在顶部）
        rad = math.radians(angle - 90)
        x = center["x"] + length * math.cos(rad)
        y = center["y"] + length * math.sin(rad)
        return x, y
        
    def get_hand_tail_length(self, hand_type):
        """获取指针尾部长度"""
        scale = self.get_scale_factor()
        if hand_type == "hour":
            return 25 * scale
        elif hand_type == "minute":
            return 35 * scale
        else:  # second
            return 50 * scale
            
    def get_hand_width(self, hand_type):
        """获取指针宽度"""
        scale = self.get_scale_factor()
        if hand_type == "hour":
            return 14 * scale if self.hand_style == "line" else 12 * scale
        elif hand_type == "minute":
            return 7 * scale
        else:  # second
            return 3 * scale
            
    def get_stroke_hand(self, hand_type):
        """获取描边指针引用"""
        if hand_type == "hour":
            return getattr(self, 'hour_hand_stroke', None)
        elif hand_type == "minute":
            return getattr(self, 'minute_hand_stroke', None)
        else:  # second
            return getattr(self, 'second_hand_stroke', None)
            
    def update_hand_position(self, hand, angle, length, hand_type):
        """更新指针位置 - 支持描边和尾部的完整版本"""
        center = self.get_center()
        scale = self.get_scale_factor()
        tail_length = self.get_hand_tail_length(hand_type)
        width = self.get_hand_width(hand_type)
        stroke_hand = self.get_stroke_hand(hand_type)
        
        # 计算旋转角度
        rad = math.radians(angle - 90)
        
        if self.hand_style == "line":
            # 线条样式指针（带尾部和描边）
            
            # 计算起点（尾部）和终点（指针尖）
            # 尾部在相反方向
            tail_rad = rad + math.pi  # 相反方向
            
            start_x = center["x"] + tail_length * math.cos(tail_rad)
            start_y = center["y"] + tail_length * math.sin(tail_rad)
            end_x = center["x"] + length * math.cos(rad)
            end_y = center["y"] + length * math.sin(rad)
            
            # 更新描边（如果存在）
            if stroke_hand:
                # 描边需要更宽的宽度
                self.canvas.coords(
                    stroke_hand,
                    start_x, start_y,
                    end_x, end_y
                )
            
            # 更新主体指针
            self.canvas.coords(
                hand,
                start_x, start_y,
                end_x, end_y
            )
        else:
            # 图标样式指针（带尾部的复杂多边形）
            
            # 计算各个点的位置
            # 1. 顶部点（指针尖）
            tip_x = center["x"] + length * math.cos(rad)
            tip_y = center["y"] + length * math.sin(rad)
            
            # 2. 肩部点（宽度方向）
            perp_rad = rad + math.pi / 2  # 垂直方向
            
            # 计算不同位置的宽度比例
            shoulder_width = width
            base_width = width * 0.4
            tail_width = width * 0.2
            
            # 左肩上部
            left_shoulder_x = center["x"] + shoulder_width * math.cos(perp_rad) + length * 0.1 * math.cos(rad)
            left_shoulder_y = center["y"] + shoulder_width * math.sin(perp_rad) + length * 0.1 * math.sin(rad)
            
            # 左肩下部
            left_base_x = center["x"] + base_width * math.cos(perp_rad)
            left_base_y = center["y"] + base_width * math.sin(perp_rad)
            
            # 左尾部
            tail_rad = rad + math.pi  # 相反方向
            left_tail_x = center["x"] + tail_width * math.cos(perp_rad) + tail_length * math.cos(tail_rad)
            left_tail_y = center["y"] + tail_width * math.sin(perp_rad) + tail_length * math.sin(tail_rad)
            
            # 右尾部
            right_tail_x = center["x"] - tail_width * math.cos(perp_rad) + tail_length * math.cos(tail_rad)
            right_tail_y = center["y"] - tail_width * math.sin(perp_rad) + tail_length * math.sin(tail_rad)
            
            # 右肩下部
            right_base_x = center["x"] - base_width * math.cos(perp_rad)
            right_base_y = center["y"] - base_width * math.sin(perp_rad)
            
            # 右肩上部
            right_shoulder_x = center["x"] - shoulder_width * math.cos(perp_rad) + length * 0.1 * math.cos(rad)
            right_shoulder_y = center["y"] - shoulder_width * math.sin(perp_rad) + length * 0.1 * math.sin(rad)
            
            # 主体指针点
            points = [
                tip_x, tip_y,
                left_shoulder_x, left_shoulder_y,
                left_base_x, left_base_y,
                left_tail_x, left_tail_y,
                right_tail_x, right_tail_y,
                right_base_x, right_base_y,
                right_shoulder_x, right_shoulder_y
            ]
            
            # 描边点（稍大）
            stroke_scale = 1.3
            stroke_points = [
                tip_x, tip_y,
                center["x"] + shoulder_width * stroke_scale * math.cos(perp_rad) + length * 0.1 * math.cos(rad),
                center["y"] + shoulder_width * stroke_scale * math.sin(perp_rad) + length * 0.1 * math.sin(rad),
                center["x"] + base_width * stroke_scale * math.cos(perp_rad),
                center["y"] + base_width * stroke_scale * math.sin(perp_rad),
                center["x"] + tail_width * stroke_scale * math.cos(perp_rad) + tail_length * math.cos(tail_rad),
                center["y"] + tail_width * stroke_scale * math.sin(perp_rad) + tail_length * math.sin(tail_rad),
                center["x"] - tail_width * stroke_scale * math.cos(perp_rad) + tail_length * math.cos(tail_rad),
                center["y"] - tail_width * stroke_scale * math.sin(perp_rad) + tail_length * math.sin(tail_rad),
                center["x"] - base_width * stroke_scale * math.cos(perp_rad),
                center["y"] - base_width * stroke_scale * math.sin(perp_rad),
                center["x"] - shoulder_width * stroke_scale * math.cos(perp_rad) + length * 0.1 * math.cos(rad),
                center["y"] - shoulder_width * stroke_scale * math.sin(perp_rad) + length * 0.1 * math.sin(rad)
            ]
            
            # 更新描边（如果存在）
            if stroke_hand:
                self.canvas.coords(stroke_hand, *stroke_points)
            
            # 更新主体指针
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
        
        # 确保指针层级正确
        # 从下到上的顺序：时针描边 -> 分针描边 -> 秒针描边 -> 时针主体 -> 分针主体 -> 秒针主体
        # 这样即使重叠也能区分
        if hasattr(self, 'hour_hand_stroke'):
            self.canvas.tag_raise(self.hour_hand_stroke)
        if hasattr(self, 'minute_hand_stroke'):
            self.canvas.tag_raise(self.minute_hand_stroke)
        if hasattr(self, 'second_hand_stroke'):
            self.canvas.tag_raise(self.second_hand_stroke)
        
        # 主体指针在描边之上
        self.canvas.tag_raise(self.hour_hand)
        self.canvas.tag_raise(self.minute_hand)
        self.canvas.tag_raise(self.second_hand)
        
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

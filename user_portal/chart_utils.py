"""
純 Python 生成 SVG 圖表工具
不需要任何外部庫，直接輸出 SVG 字符串
"""

import math
import random


def render_bar_chart(data, labels, title="", width=500, height=300, bar_color="#8b0000"):
    """生成柱狀圖 SVG"""
    if not data:
        return "<p>暫無數據</p>"
    
    n = len(data)
    max_val = max(data) if max(data) > 0 else 1
    bar_width = max(30, min(60, (width - 60) // n))
    gap = max(10, min(30, (width - 60 - bar_width * n) // (n - 1))) if n > 1 else 0
    chart_height = height - 60
    
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" style="width:100%;max-width:{width}px;">'
    
    if title:
        svg += f'<text x="{width//2}" y="20" text-anchor="middle" font-size="14" font-weight="bold" fill="#8b0000">{title}</text>'
    
    for i in range(5):
        y = height - 40 - (chart_height * i // 4)
        val = max_val * i // 4
        svg += f'<line x1="40" y1="{y}" x2="{width-20}" y2="{y}" stroke="#e8d8c0" stroke-width="1"/>'
        svg += f'<text x="35" y="{y+4}" text-anchor="end" font-size="10" fill="#5c4a32">{val}</text>'
    
    for i in range(n):
        bar_h = (data[i] / max_val) * chart_height
        x = 50 + i * (bar_width + gap)
        y = height - 40 - bar_h
        
        svg += f'<rect x="{x}" y="{y}" width="{bar_width}" height="{bar_h}" fill="{bar_color}" rx="3" ry="3" opacity="0.85">'
        svg += f'<title>{labels[i]}: {data[i]}</title>'
        svg += f'</rect>'
        
        svg += f'<text x="{x + bar_width//2}" y="{y-5}" text-anchor="middle" font-size="10" fill="#8b0000">{data[i]}</text>'
        
        label = labels[i][:8] + '...' if len(labels[i]) > 8 else labels[i]
        svg += f'<text x="{x + bar_width//2}" y="{height-20}" text-anchor="middle" font-size="9" fill="#5c4a32" transform="rotate(-30,{x + bar_width//2},{height-20})">{label}</text>'
    
    svg += '</svg>'
    return svg


def render_horizontal_bar_chart(data, labels, title="", width=500, height=0, bar_color="#8b6f47"):
    """生成橫向柱狀圖 SVG"""
    if not data:
        return "<p>暫無數據</p>"
    
    n = len(data)
    max_val = max(data) if max(data) > 0 else 1
    bar_height = max(20, min(40, 400 // n))
    gap = 10
    chart_height = n * (bar_height + gap) + 60
    if height == 0:
        height = chart_height
    
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" style="width:100%;max-width:{width}px;">'
    
    if title:
        svg += f'<text x="{width//2}" y="20" text-anchor="middle" font-size="14" font-weight="bold" fill="#8b0000">{title}</text>'
    
    for i in range(5):
        x = 120 + (width - 140) * i // 4
        val = max_val * i // 4
        svg += f'<text x="{x}" y="35" text-anchor="middle" font-size="9" fill="#5c4a32">{val}</text>'
    
    for i in range(n):
        bar_w = (data[i] / max_val) * (width - 140)
        y = 50 + i * (bar_height + gap)
        label = labels[i][:12] + '..' if len(labels[i]) > 12 else labels[i]
        
        svg += f'<text x="110" y="{y + bar_height//2 + 4}" text-anchor="end" font-size="11" fill="#2c241b">{label}</text>'
        
        svg += f'<rect x="120" y="{y}" width="{bar_w}" height="{bar_height}" fill="{bar_color}" rx="3" ry="3" opacity="0.85">'
        svg += f'<title>{labels[i]}: {data[i]}</title>'
        svg += f'</rect>'
        
        svg += f'<text x="{125 + bar_w}" y="{y + bar_height//2 + 4}" font-size="11" fill="#8b0000">{data[i]}</text>'
    
    svg += '</svg>'
    return svg


def render_donut_chart(data, labels, title="", size=300):
    """生成環形圖（甜甜圈）SVG"""
    if not data:
        return "<p>暫無數據</p>"
    
    total = sum(data)
    if total == 0:
        return "<p>暫無數據</p>"
    
    colors = ['#8b0000', '#d4af37', '#5a0000', '#8b6f47', '#2c241b', '#b8965a', 
              '#6b3a2a', '#4a2c1a', '#a0522d', '#cd853f', '#8b4513', '#deb887']
    
    cx = size // 2
    cy = size // 2
    outer_r = size // 2 - 20
    inner_r = outer_r * 0.6
    
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" style="width:100%;max-width:{size}px;">'
    
    if title:
        svg += f'<text x="{cx}" y="18" text-anchor="middle" font-size="13" font-weight="bold" fill="#8b0000">{title}</text>'
    
    start_angle = -90
    
    for i in range(len(data)):
        if data[i] == 0:
            continue
        
        angle = (data[i] / total) * 360
        end_angle = start_angle + angle
        color = colors[i % len(colors)]
        percent = round(data[i] / total * 100, 1)
        
        sr = math.radians(start_angle)
        er = math.radians(end_angle)
        
        x1 = cx + outer_r * math.cos(sr)
        y1 = cy + outer_r * math.sin(sr)
        x2 = cx + outer_r * math.cos(er)
        y2 = cy + outer_r * math.sin(er)
        
        x3 = cx + inner_r * math.cos(er)
        y3 = cy + inner_r * math.sin(er)
        x4 = cx + inner_r * math.cos(sr)
        y4 = cy + inner_r * math.sin(sr)
        
        large_arc = 1 if angle > 180 else 0
        
        path = f'M {x1} {y1} '
        path += f'A {outer_r} {outer_r} 0 {large_arc} 1 {x2} {y2} '
        path += f'L {x3} {y3} '
        path += f'A {inner_r} {inner_r} 0 {large_arc} 0 {x4} {y4} '
        path += 'Z'
        
        svg += f'<path d="{path}" fill="{color}" opacity="0.85">'
        svg += f'<title>{labels[i]}: {data[i]} ({percent}%)</title>'
        svg += f'</path>'
        
        start_angle = end_angle
    
    svg += f'<text x="{cx}" y="{cy - 5}" text-anchor="middle" font-size="22" font-weight="bold" fill="#8b0000">{total}</text>'
    svg += f'<text x="{cx}" y="{cy + 12}" text-anchor="middle" font-size="10" fill="#5c4a32">總計</text>'
    
    svg += '</svg>'
    return svg


def render_line_chart(data, labels, title="", width=500, height=300, line_color="#8b0000"):
    """生成折線圖 SVG"""
    if not data or len(data) < 2:
        return "<p>暫無足夠數據</p>"
    
    n = len(data)
    max_val = max(data) if max(data) > 0 else 1
    min_val = min(data)
    val_range = max_val - min_val if max_val != min_val else 1
    
    chart_h = height - 60
    chart_w = width - 60
    
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" style="width:100%;max-width:{width}px;">'
    
    if title:
        svg += f'<text x="{width//2}" y="18" text-anchor="middle" font-size="14" font-weight="bold" fill="#8b0000">{title}</text>'
    
    for i in range(5):
        y = height - 40 - (chart_h * i // 4)
        val = max_val - (val_range * i // 4)
        svg += f'<line x1="50" y1="{y}" x2="{width-10}" y2="{y}" stroke="#e8d8c0" stroke-width="1"/>'
        svg += f'<text x="45" y="{y+4}" text-anchor="end" font-size="9" fill="#5c4a32">{int(val)}</text>'
    
    points = []
    for i in range(n):
        x = 50 + (chart_w * i // (n - 1))
        y = height - 40 - ((data[i] - min_val) / val_range * chart_h)
        points.append((x, y))
    
    if len(points) > 1:
        path = f'M {points[0][0]} {points[0][1]}'
        for p in points[1:]:
            path += f' L {p[0]} {p[1]}'
        path += f' L {points[-1][0]} {height - 40} L {points[0][0]} {height - 40} Z'
        svg += f'<path d="{path}" fill="{line_color}" opacity="0.1"/>'
    
    if len(points) > 1:
        path = f'M {points[0][0]} {points[0][1]}'
        for p in points[1:]:
            path += f' L {p[0]} {p[1]}'
        svg += f'<path d="{path}" stroke="{line_color}" stroke-width="2.5" fill="none" stroke-linejoin="round"/>'
    
    for i, (x, y) in enumerate(points):
        svg += f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="{line_color}" stroke-width="2">'
        svg += f'<title>{labels[i]}: {data[i]}</title>'
        svg += f'</circle>'
        if n <= 15 or i % max(1, n // 10) == 0 or i == n - 1:
            label = labels[i][:6] + '..' if len(labels[i]) > 6 else labels[i]
            svg += f'<text x="{x}" y="{height-22}" text-anchor="middle" font-size="8" fill="#5c4a32" transform="rotate(-20,{x},{height-22})">{label}</text>'
    
    svg += '</svg>'
    return svg


def render_kpi_card(value, label, icon="", color="#8b0000"):
    """生成 KPI 卡片 HTML"""
    svg = f'''
    <div style="background:linear-gradient(135deg,{color},{darken_color(color, 0.3)});color:#fdf6e3;border-radius:8px;padding:18px 15px;text-align:center;box-shadow:0 4px 12px rgba(30,20,10,0.2);">
        <div style="font-size:2.2em;font-weight:bold;">{value}</div>
        <div style="font-size:0.95em;opacity:0.9;margin-top:3px;">{icon} {label}</div>
    </div>
    '''
    return svg


def darken_color(hex_color, factor=0.3):
    """簡單顏色加深"""
    hex_color = hex_color.lstrip('#')
    try:
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        r, g, b = int(r * (1 - factor)), int(g * (1 - factor)), int(b * (1 - factor))
        return f'#{r:02x}{g:02x}{b:02x}'
    except:
        return '#5a0000'


# ============================================================
# 雷達圖
# ============================================================

def render_radar_chart(data_series, labels, dimensions, title="", size=400):
    """生成雷達圖 SVG"""
    if not data_series or not labels:
        return "<p>暫無數據</p>"
    
    n = len(labels)
    if n < 3:
        return "<p>至少需要3個維度</p>"
    
    cx = size // 2
    cy = size // 2
    radius = min(cx, cy) - 40
    
    max_val = max(max(d['values']) for d in data_series) if data_series else 1
    if max_val == 0:
        max_val = 1
    
    colors = ['#8b0000', '#d4af37', '#2c241b', '#8b6f47', '#5a0000', '#b8965a']
    
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size+40}" style="width:100%;max-width:{size}px;">'
    
    if title:
        svg += f'<text x="{cx}" y="18" text-anchor="middle" font-size="14" font-weight="bold" fill="#8b0000">{title}</text>'
    
    for level in range(1, 6):
        r = radius * level / 5
        points = []
        for i in range(n):
            angle = 2 * math.pi * i / n - math.pi / 2
            x = cx + r * math.cos(angle)
            y = cy + 25 + r * math.sin(angle)
            points.append(f'{x},{y}')
        svg += f'<polygon points="{" ".join(points)}" fill="none" stroke="#e8d8c0" stroke-width="1"/>'
        val = int(max_val * level / 5)
        svg += f'<text x="{cx + r + 5}" y="{cy + 28}" font-size="8" fill="#5c4a32">{val}</text>'
    
    for i in range(n):
        angle = 2 * math.pi * i / n - math.pi / 2
        x = cx + radius * math.cos(angle)
        y = cy + 25 + radius * math.sin(angle)
        svg += f'<line x1="{cx}" y1="{cy+25}" x2="{x}" y2="{y}" stroke="#e8d8c0" stroke-width="1"/>'
        lx = cx + (radius + 20) * math.cos(angle)
        ly = cy + 25 + (radius + 20) * math.sin(angle)
        svg += f'<text x="{lx}" y="{ly+4}" text-anchor="middle" font-size="10" fill="#2c241b">{labels[i]}</text>'
    
    for idx, series in enumerate(data_series):
        color = colors[idx % len(colors)]
        values = series['values']
        points = []
        for i in range(n):
            val = values[i] if i < len(values) else 0
            r = radius * val / max_val
            angle = 2 * math.pi * i / n - math.pi / 2
            x = cx + r * math.cos(angle)
            y = cy + 25 + r * math.sin(angle)
            points.append((x, y))
        
        pts_str = ' '.join([f'{p[0]},{p[1]}' for p in points])
        svg += f'<polygon points="{pts_str}" fill="{color}" opacity="0.15" stroke="{color}" stroke-width="2"/>'
        
        for x, y in points:
            svg += f'<circle cx="{x}" cy="{y}" r="4" fill="{color}" stroke="#fff" stroke-width="1.5"/>'
        
        lx = 15
        ly = size + 10 + idx * 18
        svg += f'<rect x="{lx}" y="{ly-8}" width="12" height="12" fill="{color}" rx="2"/>'
        svg += f'<text x="{lx+18}" y="{ly+1}" font-size="11" fill="#2c241b">{series["name"]}</text>'
    
    svg += '</svg>'
    return svg


# ============================================================
# 熱力圖
# ============================================================

def render_heatmap(data_matrix, x_labels, y_labels, title="", width=500, height=350):
    """生成熱力圖 SVG"""
    if not data_matrix or not x_labels or not y_labels:
        return "<p>暫無數據</p>"
    
    n_rows = len(data_matrix)
    n_cols = len(data_matrix[0]) if data_matrix else 0
    if n_cols == 0:
        return "<p>暫無數據</p>"
    
    max_val = max(max(row) for row in data_matrix) if data_matrix else 1
    if max_val == 0:
        max_val = 1
    
    margin_left = 60
    margin_top = 50
    margin_right = 20
    margin_bottom = 60
    
    cell_w = max(20, min(40, (width - margin_left - margin_right) // n_cols))
    cell_h = max(15, min(30, (height - margin_top - margin_bottom) // n_rows))
    
    chart_w = cell_w * n_cols
    chart_h = cell_h * n_rows
    total_w = margin_left + chart_w + margin_right
    total_h = margin_top + chart_h + margin_bottom
    
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" style="width:100%;max-width:{total_w}px;">'
    
    if title:
        svg += f'<text x="{total_w//2}" y="16" text-anchor="middle" font-size="13" font-weight="bold" fill="#8b0000">{title}</text>'
    
    def get_heat_color(val):
        ratio = val / max_val
        if ratio == 0:
            return '#f4e8d3'
        elif ratio < 0.25:
            return '#f5d0c0'
        elif ratio < 0.5:
            return '#e8a090'
        elif ratio < 0.75:
            return '#d06050'
        else:
            return '#8b0000'
    
    for r in range(n_rows):
        for c in range(n_cols):
            val = data_matrix[r][c] if r < len(data_matrix) and c < len(data_matrix[r]) else 0
            x = margin_left + c * cell_w
            y = margin_top + r * cell_h
            color = get_heat_color(val)
            
            svg += f'<rect x="{x}" y="{y}" width="{cell_w-1}" height="{cell_h-1}" fill="{color}" rx="2">'
            svg += f'<title>{y_labels[r] if r < len(y_labels) else ""} {x_labels[c] if c < len(x_labels) else ""}: {val}</title>'
            svg += f'</rect>'
    
    for r in range(n_rows):
        label = y_labels[r][:4] if r < len(y_labels) else ''
        y = margin_top + r * cell_h + cell_h // 2
        svg += f'<text x="{margin_left - 8}" y="{y+4}" text-anchor="end" font-size="10" fill="#2c241b">{label}</text>'
    
    for c in range(n_cols):
        label = x_labels[c][:3] if c < len(x_labels) else ''
        x = margin_left + c * cell_w + cell_w // 2
        svg += f'<text x="{x}" y="{margin_top + chart_h + 14}" text-anchor="middle" font-size="9" fill="#5c4a32" transform="rotate(-30,{x},{margin_top + chart_h + 14})">{label}</text>'
    
    legend_x = margin_left
    legend_y = total_h - 20
    legend_w = chart_w
    legend_h = 12
    steps = 10
    for i in range(steps):
        lx = legend_x + legend_w * i // steps
        lw = legend_w // steps + 1
        ratio = i / steps
        color = get_heat_color(ratio * max_val)
        svg += f'<rect x="{lx}" y="{legend_y}" width="{lw}" height="{legend_h}" fill="{color}"/>'
    
    svg += f'<text x="{legend_x}" y="{legend_y+legend_h+12}" font-size="8" fill="#5c4a32">0</text>'
    svg += f'<text x="{legend_x + legend_w}" y="{legend_y+legend_h+12}" text-anchor="end" font-size="8" fill="#5c4a32">{max_val}</text>'
    
    svg += '</svg>'
    return svg


# ============================================================
# 瀑布圖
# ============================================================

def render_waterfall_chart(data, labels, title="", width=500, height=300):
    """生成瀑布圖 SVG"""
    if not data or len(data) < 2:
        return "<p>暫無足夠數據</p>"
    
    n = len(data)
    cumulative = [0]
    for i in range(n - 1):
        cumulative.append(cumulative[-1] + data[i])
    
    max_val = max(max(cumulative + [0]), 0)
    min_val = min(min(cumulative + [0]), 0)
    val_range = max_val - min_val if max_val != min_val else 1
    
    margin_l = 60
    margin_r = 20
    margin_t = 40
    margin_b = 50
    chart_h = height - margin_t - margin_b
    chart_w = width - margin_l - margin_r
    
    bar_w = max(30, min(50, chart_w // n - 5))
    gap = max(5, min(15, (chart_w - bar_w * n) // (n - 1))) if n > 1 else 0
    
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" style="width:100%;max-width:{width}px;">'
    
    if title:
        svg += f'<text x="{width//2}" y="18" text-anchor="middle" font-size="13" font-weight="bold" fill="#8b0000">{title}</text>'
    
    zero_y = margin_t + chart_h * max_val / val_range
    svg += f'<line x1="{margin_l}" y1="{zero_y}" x2="{width-margin_r}" y2="{zero_y}" stroke="#8b0000" stroke-width="1.5" stroke-dasharray="5,3"/>'
    
    for i in range(5):
        y = margin_t + chart_h * i // 4
        val = max_val - val_range * i // 4
        svg += f'<line x1="{margin_l-5}" y1="{y}" x2="{margin_l}" y2="{y}" stroke="#5c4a32" stroke-width="1"/>'
        svg += f'<text x="{margin_l-8}" y="{y+4}" text-anchor="end" font-size="9" fill="#5c4a32">{int(val)}</text>'
    
    for i in range(n):
        x = margin_l + i * (bar_w + gap)
        
        if i == n - 1:
            bar_h = cumulative[-1] / val_range * chart_h
            y = zero_y - bar_h if cumulative[-1] >= 0 else zero_y
            bar_h = abs(bar_h)
            color = '#d4af37'
            label = '總計'
        elif data[i] >= 0:
            bar_h = data[i] / val_range * chart_h
            y = zero_y - cumulative[i] / val_range * chart_h - bar_h
            bar_h = abs(bar_h)
            color = '#8b0000'
            label = f'+{data[i]}'
        else:
            bar_h = abs(data[i]) / val_range * chart_h
            y = zero_y - cumulative[i] / val_range * chart_h
            bar_h = abs(bar_h)
            color = '#5a4a3a'
            label = str(data[i])
        
        svg += f'<rect x="{x}" y="{y}" width="{bar_w}" height="{max(1, bar_h)}" fill="{color}" rx="2" opacity="0.85">'
        svg += f'<title>{labels[i]}: {label}</title>'
        svg += f'</rect>'
        
        if i == n - 1:
            svg += f'<text x="{x + bar_w//2}" y="{y - 6}" text-anchor="middle" font-size="11" font-weight="bold" fill="#d4af37">{cumulative[-1]}</text>'
        elif bar_h > 20:
            svg += f'<text x="{x + bar_w//2}" y="{y + bar_h//2 + 4}" text-anchor="middle" font-size="9" fill="#fff" opacity="0.9">{label}</text>'
        
        label_text = labels[i][:6] + '..' if len(labels[i]) > 6 else labels[i]
        svg += f'<text x="{x + bar_w//2}" y="{height - 12}" text-anchor="middle" font-size="8" fill="#5c4a32" transform="rotate(-20,{x + bar_w//2},{height-12})">{label_text}</text>'
    
    svg += '</svg>'
    return svg


# ============================================================
# 堆疊面積圖
# ============================================================

def render_stacked_area_chart(data_series, labels, x_labels, title="", width=550, height=320):
    """生成堆疊面積圖 SVG"""
    if not data_series or not x_labels:
        return "<p>暫無數據</p>"
    
    n = len(x_labels)
    if n < 2:
        return "<p>至少需要2個時間點</p>"
    
    stacked = []
    for i in range(n):
        total = sum(series['values'][i] if i < len(series['values']) else 0 for series in data_series)
        stacked.append(total)
    
    max_val = max(stacked) if stacked else 1
    if max_val == 0:
        max_val = 1
    
    margin_l = 55
    margin_r = 20
    margin_t = 40
    margin_b = 35
    chart_h = height - margin_t - margin_b
    chart_w = width - margin_l - margin_r
    
    colors = ['#8b0000', '#d4af37', '#8b6f47', '#5a0000', '#2c241b', '#b8965a', '#a0522d', '#cd853f']
    
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" style="width:100%;max-width:{width}px;">'
    
    if title:
        svg += f'<text x="{width//2}" y="16" text-anchor="middle" font-size="13" font-weight="bold" fill="#8b0000">{title}</text>'
    
    for i in range(5):
        y = margin_t + chart_h * (4 - i) // 4
        val = max_val * i // 4
        svg += f'<line x1="{margin_l}" y1="{y}" x2="{width-margin_r}" y2="{y}" stroke="#e8d8c0" stroke-width="1"/>'
        svg += f'<text x="{margin_l-5}" y="{y+4}" text-anchor="end" font-size="9" fill="#5c4a32">{int(val)}</text>'
    
    base_values = [0] * n
    
    for idx, series in enumerate(data_series):
        color = colors[idx % len(colors)]
        values = series['values']
        
        points = []
        for i in range(n):
            x = margin_l + chart_w * i / (n - 1)
            val = values[i] if i < len(values) else 0
            y = margin_t + chart_h * (1 - (base_values[i] + val) / max_val)
            points.append((x, y))
            base_values[i] += val
        
        path = f'M {points[0][0]} {margin_t + chart_h}'
        for p in points:
            path += f' L {p[0]} {p[1]}'
        path += f' L {points[-1][0]} {margin_t + chart_h} Z'
        
        svg += f'<path d="{path}" fill="{color}" opacity="0.2" stroke="{color}" stroke-width="1.5"/>'
        
        path_line = f'M {points[0][0]} {points[0][1]}'
        for p in points[1:]:
            path_line += f' L {p[0]} {p[1]}'
        svg += f'<path d="{path_line}" fill="none" stroke="{color}" stroke-width="2"/>'
    
    for i in range(n):
        x = margin_l + chart_w * i / (n - 1)
        if n <= 12 or i % max(1, n // 8) == 0 or i == n - 1:
            label = x_labels[i][:7] + '..' if len(x_labels[i]) > 7 else x_labels[i]
            svg += f'<text x="{x}" y="{height - 8}" text-anchor="middle" font-size="8" fill="#5c4a32" transform="rotate(-30,{x},{height-8})">{label}</text>'
    
    legend_x = width - margin_r - 10
    legend_y = margin_t + 5
    for idx, series in enumerate(data_series):
        color = colors[idx % len(colors)]
        ly = legend_y + idx * 18
        svg += f'<rect x="{legend_x-80}" y="{ly}" width="10" height="10" fill="{color}" rx="2"/>'
        name = series['name'][:8] + '..' if len(series['name']) > 8 else series['name']
        svg += f'<text x="{legend_x-65}" y="{ly+9}" font-size="9" fill="#2c241b">{name}</text>'
    
    svg += '</svg>'
    return svg


# ============================================================
# 儀表圖
# ============================================================

def render_gauge_chart(value, max_value, label="", title="", size=300, threshold_good=0.7, threshold_warn=0.4):
    """生成儀表圖 SVG"""
    if max_value <= 0:
        max_value = 1
    
    ratio = min(value / max_value, 1.0)
    cx = size // 2
    cy = size // 2 + 10
    radius = min(cx, cy) - 30
    
    if ratio >= threshold_good:
        color = '#8b0000'
    elif ratio >= threshold_warn:
        color = '#d4af37'
    else:
        color = '#5a4a3a'
    
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size+30}" style="width:100%;max-width:{size}px;">'
    
    if title:
        svg += f'<text x="{cx}" y="16" text-anchor="middle" font-size="13" font-weight="bold" fill="#8b0000">{title}</text>'
    
    start_angle_rad = math.pi
    arc_span = math.pi
    
    bg_path = f'M {cx - radius} {cy} A {radius} {radius} 0 0 1 {cx + radius} {cy}'
    svg += f'<path d="{bg_path}" fill="none" stroke="#e8d8c0" stroke-width="18" stroke-linecap="round"/>'
    
    segments = 30
    for i in range(segments):
        angle = start_angle_rad - arc_span * i / segments
        next_angle = start_angle_rad - arc_span * (i + 1) / segments
        prog = i / segments
        
        if prog >= threshold_good:
            seg_color = '#8b0000'
        elif prog >= threshold_warn:
            seg_color = '#d4af37'
        else:
            seg_color = '#5a4a3a'
        
        x1 = cx + radius * math.cos(angle)
        y1 = cy - radius * math.sin(angle)
        x2 = cx + radius * math.cos(next_angle)
        y2 = cy - radius * math.sin(next_angle)
        
        if i % 2 == 0:
            svg += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{seg_color}" stroke-width="16" stroke-linecap="round"/>'
    
    pointer_angle = start_angle_rad - arc_span * ratio
    pointer_len = radius - 5
    px = cx + pointer_len * math.cos(pointer_angle)
    py = cy - pointer_len * math.sin(pointer_angle)
    
    svg += f'<line x1="{cx}" y1="{cy}" x2="{px}" y2="{py}" stroke="#2c241b" stroke-width="3" stroke-linecap="round"/>'
    svg += f'<circle cx="{cx}" cy="{cy}" r="6" fill="#d4af37" stroke="#2c241b" stroke-width="2"/>'
    
    for i in range(5):
        angle = start_angle_rad - arc_span * i / 4
        inner_r = radius - 10
        outer_r = radius - 2
        x1 = cx + inner_r * math.cos(angle)
        y1 = cy - inner_r * math.sin(angle)
        x2 = cx + outer_r * math.cos(angle)
        y2 = cy - outer_r * math.sin(angle)
        svg += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#5c4a32" stroke-width="2"/>'
        
        val = int(max_value * i / 4)
        lx = cx + (radius + 12) * math.cos(angle)
        ly = cy - (radius + 12) * math.sin(angle)
        svg += f'<text x="{lx}" y="{ly+3}" text-anchor="middle" font-size="9" fill="#5c4a32">{val}</text>'
    
    svg += f'<text x="{cx}" y="{cy + 45}" text-anchor="middle" font-size="24" font-weight="bold" fill="{color}">{value}</text>'
    svg += f'<text x="{cx}" y="{cy + 62}" text-anchor="middle" font-size="10" fill="#5c4a32">{label}</text>'
    
    svg += '</svg>'
    return svg


# ============================================================
# 散點圖
# ============================================================

def render_scatter_chart(data_points, x_label="", y_label="", title="", width=500, height=350):
    """生成散點圖 SVG"""
    if not data_points:
        return "<p>暫無數據</p>"
    
    xs = [p['x'] for p in data_points]
    ys = [p['y'] for p in data_points]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    range_x = max_x - min_x if max_x != min_x else 1
    range_y = max_y - min_y if max_y != min_y else 1
    
    margin_l = 55
    margin_r = 30
    margin_t = 40
    margin_b = 45
    chart_h = height - margin_t - margin_b
    chart_w = width - margin_l - margin_r
    
    groups = list(set(p.get('group', 'default') for p in data_points))
    colors = ['#8b0000', '#d4af37', '#8b6f47', '#2c241b', '#5a0000', '#b8965a']
    group_colors = {g: colors[i % len(colors)] for i, g in enumerate(groups)}
    
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height+20}" style="width:100%;max-width:{width}px;">'
    
    if title:
        svg += f'<text x="{width//2}" y="16" text-anchor="middle" font-size="13" font-weight="bold" fill="#8b0000">{title}</text>'
    
    for i in range(5):
        x = margin_l + chart_w * i // 4
        y = margin_t + chart_h * i // 4
        val_x = min_x + range_x * i // 4
        val_y = max_y - range_y * i // 4
        
        svg += f'<line x1="{x}" y1="{margin_t}" x2="{x}" y2="{margin_t+chart_h}" stroke="#e8d8c0" stroke-width="1"/>'
        svg += f'<text x="{x}" y="{margin_t+chart_h+14}" text-anchor="middle" font-size="9" fill="#5c4a32">{int(val_x)}</text>'
        
        svg += f'<line x1="{margin_l}" y1="{y}" x2="{margin_l+chart_w}" y2="{y}" stroke="#e8d8c0" stroke-width="1"/>'
        svg += f'<text x="{margin_l-8}" y="{y+4}" text-anchor="end" font-size="9" fill="#5c4a32">{int(val_y)}</text>'
    
    if x_label:
        svg += f'<text x="{margin_l + chart_w//2}" y="{height-5}" text-anchor="middle" font-size="10" fill="#2c241b">{x_label}</text>'
    if y_label:
        svg += f'<text x="10" y="{margin_t + chart_h//2}" text-anchor="middle" font-size="10" fill="#2c241b" transform="rotate(-90,10,{margin_t + chart_h//2})">{y_label}</text>'
    
    for p in data_points:
        x = margin_l + (p['x'] - min_x) / range_x * chart_w
        y = margin_t + (1 - (p['y'] - min_y) / range_y) * chart_h
        group = p.get('group', 'default')
        color = group_colors[group]
        size = p.get('size', 6)
        label = p.get('label', '')
        
        svg += f'<circle cx="{x}" cy="{y}" r="{size}" fill="{color}" opacity="0.7" stroke="#fff" stroke-width="1.5">'
        svg += f'<title>{label}: x={p["x"]}, y={p["y"]}</title>'
        svg += f'</circle>'
    
    legend_y = height + 5
    for i, g in enumerate(groups):
        color = group_colors[g]
        lx = margin_l + i * 120
        svg += f'<circle cx="{lx}" cy="{legend_y}" r="4" fill="{color}"/>'
        name = g[:12] + '..' if len(g) > 12 else g
        svg += f'<text x="{lx+10}" y="{legend_y+4}" font-size="9" fill="#2c241b">{name}</text>'
    
    svg += '</svg>'
    return svg

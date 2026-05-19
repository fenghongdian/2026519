import streamlit as st
from src.agent import DataVisualizationAgent

st.set_page_config(page_title="数据可视化智能体", page_icon="📊", layout="wide")

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .main-header h1 {
        color: white !important;
        font-size: 2.5rem;
        margin: 0;
    }
    
    .main-header p {
        color: rgba(255, 255, 255, 0.9);
        font-size: 1.1rem;
        margin-top: 0.5rem;
    }
    
    .stSidebar {
        background: #f8f9fa;
    }
    
    .card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        margin-bottom: 1.5rem;
    }
    
    .btn-primary {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .btn-primary:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    .metric-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        border-radius: 12px;
        padding: 1.5rem;
        color: white;
        text-align: center;
    }
    
    .data-preview {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    }
    
    .chart-section {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        margin-top: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)

if 'agent' not in st.session_state:
    st.session_state.agent = DataVisualizationAgent()

agent = st.session_state.agent

with st.sidebar:
    st.markdown("### 📁 上传数据")
    uploaded_file = st.file_uploader("选择文件", type=["csv", "json", "xlsx"], label_visibility="collapsed")
    
    st.divider()
    
    st.markdown("### 🎲 示例数据")
    sample_types = ['销售数据', '天气数据']
    selected_sample = st.selectbox("选择示例数据类型", sample_types)
    
    if st.button("加载示例数据", use_container_width=True):
        agent.load_data('sample', sample_type=selected_sample.lower().replace('数据', ''))
        st.success(f"✅ 已加载{selected_sample}")

if uploaded_file is not None:
    with st.spinner("⏳ 加载数据中..."):
        if uploaded_file.name.endswith('.csv'):
            success = agent.load_data('csv', stream=uploaded_file)
        elif uploaded_file.name.endswith('.json'):
            success = agent.load_data('json', stream=uploaded_file)
        elif uploaded_file.name.endswith('.xlsx'):
            success = agent.load_data('excel', stream=uploaded_file)
        
        if success:
            st.success("✅ 数据加载成功！")
        else:
            st.error("❌ 数据加载失败")

if agent.get_data() is not None:
    df = agent.get_data()
    summary = agent.get_summary()
    
    st.markdown("""
    <div class="main-header">
        <h1>📊 数据可视化智能体</h1>
        <p>上传数据，一键生成精美交互式图表</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 2rem; font-weight: bold;">{summary['rows']}</div>
            <div style="opacity: 0.9;">总行数</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 12px; padding: 1.5rem; color: white; text-align: center;">
            <div style="font-size: 2rem; font-weight: bold;">{summary['columns']}</div>
            <div style="opacity: 0.9;">总列数</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); border-radius: 12px; padding: 1.5rem; color: white; text-align: center;">
            <div style="font-size: 2rem; font-weight: bold;">{len(summary['numeric_columns'])}</div>
            <div style="opacity: 0.9;">数值列</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); border-radius: 12px; padding: 1.5rem; color: white; text-align: center;">
            <div style="font-size: 2rem; font-weight: bold;">{len(summary['categorical_columns'])}</div>
            <div style="opacity: 0.9;">分类列</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="card">
        <h3 style="margin-top: 0; color: #333;">📋 数据预览</h3>
    """, unsafe_allow_html=True)
    st.dataframe(df, hide_index=True, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("""
    <div class="card">
        <h3 style="margin-top: 0; color: #333;">📈 图表配置</h3>
    """, unsafe_allow_html=True)
    
    chart_type = st.selectbox("选择图表类型", agent.get_supported_charts(), index=1)
    color_palette = st.selectbox("选择配色方案", agent.get_supported_palettes())
    
    numeric_cols = agent.get_numeric_columns()
    categorical_cols = agent.get_categorical_columns()
    all_cols = agent.get_all_columns()
    
    custom_mode = st.toggle("🔧 自定义XY轴选择", value=False, help="开启后可从所有列中选择X轴和Y轴")
    color_by = None
    
    y_range_enabled = st.toggle("🎯 自定义Y轴范围", value=False, help="开启后可设置Y轴的最小值和最大值")
    y_range = None
    if y_range_enabled:
        col_y1, col_y2 = st.columns(2)
        with col_y1:
            y_min_val = st.number_input("Y轴最小值", value=0, step=1, key='y_min')
        with col_y2:
            y_max_val = st.number_input("Y轴最大值", value=100, step=1, key='y_max')
        if y_min_val < y_max_val:
            y_range = (float(y_min_val), float(y_max_val))
        else:
            st.warning("⚠️ Y轴最小值必须小于最大值")
    
    if chart_type in ['柱状图', '折线图', '组合图']:
        col1, col2 = st.columns(2)
        with col1:
            if custom_mode:
                x_options = [f"{col} {'📊' if col in numeric_cols else '📝'}" for col in all_cols]
                x_cols_display = st.multiselect("X轴（自定义，支持多选）", x_options, default=x_options[:1] if x_options else None) if all_cols else st.write("⚠️ 无可用列")
                x_cols = [x.split(' ')[0] for x in x_cols_display] if x_cols_display else []
            else:
                x_cols = st.multiselect("X轴（分类列，支持多选）", categorical_cols, default=categorical_cols[:1] if categorical_cols else None) if categorical_cols else st.write("⚠️ 无可用分类列")
        with col2:
            if custom_mode:
                y_options = [f"{col} {'📊' if col in numeric_cols else '📝'}" for col in all_cols]
                y_cols_display = st.multiselect("Y轴（自定义）", y_options, default=y_options[:2] if len(y_options) >= 2 else None) if all_cols else st.write("⚠️ 无可用列")
                y_cols = [y.split(' ')[0] for y in y_cols_display] if y_cols_display else []
            else:
                y_cols = st.multiselect("Y轴（数值列）", numeric_cols, default=numeric_cols[:2]) if numeric_cols else st.write("⚠️ 无可用数值列")
        
        chart_options_col1, chart_options_col2, chart_options_col3 = st.columns(3)
        
        if chart_type == '柱状图':
            with chart_options_col1:
                show_bar_values = st.toggle("显示数值标签", value=True, help="在柱状图上显示数值")
        
        elif chart_type == '折线图':
            with chart_options_col1:
                smooth_line = st.toggle("平滑曲线", value=False, help="启用贝塞尔曲线平滑")
            with chart_options_col2:
                auto_detect_category = st.toggle("🔍 自动检测分类", value=True, help="自动识别分类列并创建多条折线")
            with chart_options_col3:
                show_trendline = st.toggle("显示趋势线", value=False, help="添加线性趋势线")
            
            if auto_detect_category:
                auto_categorical_cols = [col for col in categorical_cols if col != (x_cols[0] if x_cols else None)]
                if auto_categorical_cols:
                    color_options = [''] + [f"{col} 📝" for col in auto_categorical_cols]
                    color_by_display = st.selectbox("🎨 颜色分组（按此列着色，自动检测）", color_options, help="选择分类列按不同颜色区分数据系列")
                    color_by = color_by_display.split(' ')[0] if color_by_display and color_by_display != '' else None
                    if color_by:
                        st.info(f"📊 将按 '{color_by}' 列分组，每种类别显示一条折线")
                else:
                    st.info("未检测到分类列，将按Y轴列创建多条折线")
                    color_by = None
            else:
                color_options = [''] + [f"{col} {'📊' if col in numeric_cols else '📝'}" for col in all_cols]
                color_by_display = st.selectbox("🎨 颜色分组（按此列着色）", color_options, help="选择分类列按不同颜色区分数据系列")
                color_by = color_by_display.split(' ')[0] if color_by_display and color_by_display != '' else None
        
        if custom_mode:
            if x_cols and y_cols:
                for x_col in x_cols:
                    if x_col in numeric_cols:
                        st.warning(f"⚠️ X轴 '{x_col}' 选择了数值列，可能影响图表效果")
                for y_col in y_cols:
                    if y_col not in numeric_cols:
                        st.warning(f"⚠️ Y轴 '{y_col}' 不是数值列，可能影响图表效果")
                if st.button("🎨 生成图表", use_container_width=True):
                    if chart_type == '柱状图':
                        fig = agent.generate_chart(chart_type, x_cols if len(x_cols) > 1 else x_cols[0], y_cols, color_palette=color_palette, y_range=y_range, show_values=show_bar_values)
                    elif chart_type == '折线图':
                        fig = agent.generate_chart(chart_type, x_cols if len(x_cols) > 1 else x_cols[0], y_cols, color_palette=color_palette, y_range=y_range, smooth=smooth_line, show_trendline=show_trendline, color_by=color_by)
                    else:
                        fig = agent.generate_chart(chart_type, x_cols if len(x_cols) > 1 else x_cols[0], y_cols, color_palette=color_palette, y_range=y_range)
                    st.markdown("""<div class="chart-section">""", unsafe_allow_html=True)
                    st.plotly_chart(fig, width='stretch')
                    st.markdown("</div>", unsafe_allow_html=True)
        else:
            if categorical_cols and numeric_cols and y_cols and x_cols:
                if st.button("🎨 生成图表", use_container_width=True):
                    if chart_type == '柱状图':
                        fig = agent.generate_chart(chart_type, x_cols if len(x_cols) > 1 else x_cols[0], y_cols, color_palette=color_palette, y_range=y_range, show_values=show_bar_values)
                    elif chart_type == '折线图':
                        fig = agent.generate_chart(chart_type, x_cols if len(x_cols) > 1 else x_cols[0], y_cols, color_palette=color_palette, y_range=y_range, smooth=smooth_line, show_trendline=show_trendline, color_by=color_by)
                    else:
                        fig = agent.generate_chart(chart_type, x_cols if len(x_cols) > 1 else x_cols[0], y_cols, color_palette=color_palette, y_range=y_range)
                    st.markdown("""<div class="chart-section">""", unsafe_allow_html=True)
                    st.plotly_chart(fig, width='stretch')
                    st.markdown("</div>", unsafe_allow_html=True)
    
    elif chart_type == '饼图':
        col1, col2 = st.columns(2)
        with col1:
            if custom_mode:
                labels_options = [f"{col} {'📊' if col in numeric_cols else '📝'}" for col in all_cols]
                labels_col_display = st.selectbox("标签列（自定义）", labels_options) if all_cols else st.write("⚠️ 无可用列")
                labels_col = labels_col_display.split(' ')[0] if labels_col_display else None
            else:
                labels_col = st.selectbox("标签列", categorical_cols) if categorical_cols else st.write("⚠️ 无可用分类列")
        with col2:
            if custom_mode:
                values_options = [f"{col} {'📊' if col in numeric_cols else '📝'}" for col in all_cols]
                values_col_display = st.selectbox("数值列（自定义）", values_options) if all_cols else st.write("⚠️ 无可用列")
                values_col = values_col_display.split(' ')[0] if values_col_display else None
            else:
                values_col = st.selectbox("数值列", numeric_cols) if numeric_cols else st.write("⚠️ 无可用数值列")
        
        chart_options_col1, chart_options_col2 = st.columns(2)
        with chart_options_col1:
            show_percent = st.toggle("显示百分比", value=True, help="在饼图上显示百分比")
        with chart_options_col2:
            hole_size = st.slider("环形图大小", min_value=0.0, max_value=0.8, value=0.0, step=0.1, help="设置环形图的中心孔大小")
        
        if custom_mode:
            if labels_col and values_col:
                if values_col not in numeric_cols:
                    st.warning("⚠️ 数值列选择了非数值类型，可能影响图表效果")
                if st.button("🎨 生成图表", use_container_width=True):
                    fig = agent.generate_chart('饼图', labels_col, [values_col], color_palette=color_palette, show_percent=show_percent, hole_size=hole_size)
                    st.markdown("""<div class="chart-section">""", unsafe_allow_html=True)
                    st.plotly_chart(fig, width='stretch')
                    st.markdown("</div>", unsafe_allow_html=True)
        else:
            if categorical_cols and numeric_cols:
                if st.button("🎨 生成图表", use_container_width=True):
                    fig = agent.generate_chart('饼图', labels_col, [values_col], color_palette=color_palette, show_percent=show_percent, hole_size=hole_size)
                    st.markdown("""<div class="chart-section">""", unsafe_allow_html=True)
                    st.plotly_chart(fig, width='stretch')
                    st.markdown("</div>", unsafe_allow_html=True)
    
    elif chart_type == '直方图':
        col1, col2 = st.columns(2)
        with col1:
            if custom_mode:
                hist_options = [f"{col} {'📊' if col in numeric_cols else '📝'}" for col in all_cols]
                hist_col_display = st.selectbox("选择列（自定义）", hist_options) if all_cols else st.write("⚠️ 无可用列")
                hist_col = hist_col_display.split(' ')[0] if hist_col_display else None
            else:
                hist_col = st.selectbox("选择列", numeric_cols) if numeric_cols else st.write("⚠️ 无可用数值列")
        with col2:
            bins = st.slider("区间数量", min_value=5, max_value=50, value=10)
        
        with st.columns(1)[0]:
            show_kde = st.toggle("显示KDE曲线", value=False, help="添加核密度估计曲线")
        
        if custom_mode:
            if hist_col:
                if hist_col not in numeric_cols:
                    st.warning("⚠️ 直方图选择了非数值列，可能影响图表效果")
                if st.button("🎨 生成图表", use_container_width=True):
                    fig = agent.generate_chart('直方图', hist_col, [], bins=bins, color_palette=color_palette, show_kde=show_kde)
                    st.markdown("""<div class="chart-section">""", unsafe_allow_html=True)
                    st.plotly_chart(fig, width='stretch')
                    st.markdown("</div>", unsafe_allow_html=True)
        else:
            if numeric_cols:
                if st.button("🎨 生成图表", use_container_width=True):
                    fig = agent.generate_chart('直方图', hist_col, [], bins=bins, color_palette=color_palette, show_kde=show_kde)
                    st.markdown("""<div class="chart-section">""", unsafe_allow_html=True)
                    st.plotly_chart(fig, width='stretch')
                    st.markdown("</div>", unsafe_allow_html=True)
    
    elif chart_type == '散点图':
        col1, col2, col3 = st.columns(3)
        with col1:
            if custom_mode:
                x_options = [f"{col} {'📊' if col in numeric_cols else '📝'}" for col in all_cols]
                x_col_display = st.selectbox("X轴（自定义）", x_options) if all_cols else st.write("⚠️ 无可用列")
                x_col = x_col_display.split(' ')[0] if x_col_display else None
            else:
                x_col = st.selectbox("X轴", numeric_cols) if numeric_cols else st.write("⚠️ 无可用数值列")
        with col2:
            if custom_mode:
                y_options = [f"{col} {'📊' if col in numeric_cols else '📝'}" for col in all_cols]
                y_col_display = st.selectbox("Y轴（自定义）", y_options) if all_cols else st.write("⚠️ 无可用列")
                y_col = y_col_display.split(' ')[0] if y_col_display else None
            else:
                y_col = st.selectbox("Y轴", numeric_cols) if numeric_cols else st.write("⚠️ 无可用数值列")
        with col3:
            if custom_mode:
                color_options = [''] + [f"{col} {'📊' if col in numeric_cols else '📝'}" for col in all_cols]
                color_by_display = st.selectbox("颜色分组（可选）", color_options)
                color_by = color_by_display.split(' ')[0] if color_by_display and color_by_display != '' else None
            else:
                color_by = st.selectbox("颜色分组（可选）", [''] + categorical_cols)
        
        with st.columns(1)[0]:
            show_scatter_trendline = st.toggle("显示趋势线", value=False, help="添加线性趋势线")
        
        if custom_mode:
            if x_col and y_col:
                if x_col not in numeric_cols:
                    st.warning("⚠️ X轴选择了非数值列，可能影响图表效果")
                if y_col not in numeric_cols:
                    st.warning("⚠️ Y轴选择了非数值列，可能影响图表效果")
                if st.button("🎨 生成图表", use_container_width=True):
                    fig = agent.generate_chart('散点图', x_col, [y_col], color_by=color_by, color_palette=color_palette, show_trendline=show_scatter_trendline)
                    st.markdown("""<div class="chart-section">""", unsafe_allow_html=True)
                    st.plotly_chart(fig, width='stretch')
                    st.markdown("</div>", unsafe_allow_html=True)
        else:
            if numeric_cols and len(numeric_cols) >= 2:
                if st.button("🎨 生成图表", use_container_width=True):
                    fig = agent.generate_chart('散点图', x_col, [y_col], color_by=color_by if color_by else None, color_palette=color_palette, show_trendline=show_scatter_trendline)
                    st.markdown("""<div class="chart-section">""", unsafe_allow_html=True)
                    st.plotly_chart(fig, width='stretch')
                    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("""
    ---
    <div style="text-align: center; padding: 1rem; background: #f8f9fa; border-radius: 8px;">
        <h4 style="margin-bottom: 0.5rem;">💡 图表交互说明</h4>
        <p style="color: #666; margin: 0.25rem 0;">
            <span style="margin-right: 1.5rem;">🖱️ 悬停查看数据详情</span>
            <span style="margin-right: 1.5rem;">🔍 滚轮缩放图表</span>
            <span style="margin-right: 1.5rem;">🖼️ 拖拽平移图表</span>
            <span style="margin-right: 1.5rem;">📋 点击下载按钮保存图表</span>
            <span>📊 点击图例隐藏/显示数据系列</span>
        </p>
    </div>
    """, unsafe_allow_html=True)

else:
    st.markdown("""
    <div class="main-header">
        <h1>📊 数据可视化智能体</h1>
        <p>上传数据，一键生成精美交互式图表</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div style="text-align: center; padding: 4rem; background: white; border-radius: 12px; box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);">
        <div style="font-size: 4rem; margin-bottom: 1rem;">📁</div>
        <h3 style="color: #333; margin-bottom: 0.5rem;">请上传数据文件</h3>
        <p style="color: #666;">支持 CSV、JSON、Excel 格式，或加载示例数据体验</p>
    </div>
    """, unsafe_allow_html=True)
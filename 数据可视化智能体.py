import streamlit as st
from src.agent import DataVisualizationAgent
import pandas as pd
import io

st.set_page_config(
    page_title="数据可视化智能体",
    page_icon="📊",
    layout="wide"
)

if 'agent' not in st.session_state:
    st.session_state.agent = DataVisualizationAgent()

agent = st.session_state.agent

st.title("📊 数据可视化智能体")

with st.sidebar:
    st.subheader("数据上传")
    uploaded_file = st.file_uploader("选择数据文件", type=["csv", "json", "xlsx"])
    
    if uploaded_file is not None:
        with st.spinner("正在加载数据..."):
            if uploaded_file.name.endswith('.csv'):
                success = agent.load_data('csv', stream=uploaded_file)
            elif uploaded_file.name.endswith('.json'):
                success = agent.load_data('json', stream=uploaded_file)
            elif uploaded_file.name.endswith('.xlsx'):
                success = agent.load_data('excel', stream=uploaded_file)
            
            if success:
                st.success("数据加载成功！")
                
                categorical_cols = agent.get_categorical_columns()
                numeric_cols = agent.get_numeric_columns()
                
                if len(categorical_cols) == 0 or len(numeric_cols) == 0:
                    st.info("🔄 正在尝试自动修复数据格式...")
                    agent.auto_fix_header()
                    categorical_cols = agent.get_categorical_columns()
                    numeric_cols = agent.get_numeric_columns()
                
                if agent.suggest_transpose():
                    st.info("💡 系统检测到数据可能是交叉表格式，建议使用「数据转置」功能")
                
                if len(categorical_cols) == 0:
                    st.warning("⚠️ 未找到分类列，请尝试转置数据或调整数据格式")
                if len(numeric_cols) == 0:
                    st.warning("⚠️ 未找到数值列，请检查数据中是否包含数字")
            else:
                st.error("数据加载失败，请检查文件格式")
    
    st.subheader("或使用示例数据")
    sample_types = ['sales', 'weather', 'stock']
    sample_names = {'sales': '销售数据', 'weather': '天气数据', 'stock': '股票数据'}
    selected_sample = st.selectbox("选择示例数据类型", sample_types, format_func=lambda x: sample_names[x])
    
    if st.button("加载示例数据"):
        with st.spinner("正在生成示例数据..."):
            agent.load_data('sample', sample_type=selected_sample)
            st.success("示例数据加载成功！")
    
    st.divider()
    
    st.subheader("数据导出")
    export_format = st.selectbox("选择导出格式", ['csv', 'json', 'excel'], format_func={
        'csv': 'CSV格式',
        'json': 'JSON格式',
        'excel': 'Excel格式'
    }.get)
    
    if st.button("导出数据"):
        with st.spinner("正在导出数据..."):
            try:
                if export_format == 'csv':
                    csv_data = agent.export_data('csv')
                    st.download_button(
                        label="下载CSV文件",
                        data=csv_data.encode('utf-8-sig'),
                        file_name='exported_data.csv',
                        mime='text/csv',
                        width='stretch'
                    )
                elif export_format == 'json':
                    json_data = agent.export_data('json')
                    st.download_button(
                        label="下载JSON文件",
                        data=json_data.encode('utf-8'),
                        file_name='exported_data.json',
                        mime='application/json',
                        width='stretch'
                    )
                elif export_format == 'excel':
                    excel_buffer = io.BytesIO()
                    df = agent.get_data()
                    df.to_excel(excel_buffer, index=False)
                    excel_buffer.seek(0)
                    st.download_button(
                        label="下载Excel文件",
                        data=excel_buffer,
                        file_name='exported_data.xlsx',
                        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                        width='stretch'
                    )
                st.success("数据导出成功！")
            except Exception as e:
                st.error(f"导出失败: {e}")

if agent.get_data() is not None:
    df = agent.get_data()
    
    structure = agent.analyze_data_structure()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📋 数据预览")
        
        styled_df = df.copy()
        for col in df.columns:
            if col in structure.get('numeric_columns', []):
                styled_df[col] = df[col].apply(lambda x: f"📊 {x}" if pd.notna(x) else x)
            else:
                styled_df[col] = df[col].apply(lambda x: f"📝 {x}" if pd.notna(x) else x)
        
        st.dataframe(styled_df, width='stretch', hide_index=True)
    
    with col2:
        st.subheader("📊 数据摘要")
        st.write(f"**行数**: {structure.get('total_rows', 0)}")
        st.write(f"**列数**: {structure.get('total_columns', 0)}")
        
        numeric_cols = structure.get('numeric_columns', [])
        categorical_cols = structure.get('categorical_columns', [])
        
        st.write(f"**数值列**: {len(numeric_cols)}个")
        if numeric_cols:
            st.write(f"  {', '.join(numeric_cols)}")
        
        st.write(f"**分类列**: {len(categorical_cols)}个")
        if categorical_cols:
            st.write(f"  {', '.join(categorical_cols)}")
    
    if structure.get('suggestions'):
        st.warning("💡 **系统建议:**")
        for suggestion in structure['suggestions']:
            st.write(f"  • {suggestion}")
    
    st.divider()
    
    st.subheader("🔍 列详细信息")
    col_info = structure.get('column_analysis', {})
    if col_info:
        for col, info in col_info.items():
            with st.expander(f"列: {col} ({info['type']})"):
                st.write(f"**唯一值数量**: {info['unique_count']}")
                st.write(f"**空值数量**: {info['null_count']} ({info['null_percent']}%)")
                st.write(f"**示例值**: {info['sample_values']}")
    
    st.divider()
    
    st.subheader("🧹 数据清理")
    st.info("如果你的数据包含标题行、注释或空值，可以使用此功能清理数据")
    
    col_clean1, col_clean2 = st.columns([2, 1])
    
    with col_clean1:
        header_row = st.number_input("表头行索引（从0开始）", min_value=0, max_value=len(df)-1, value=2)
        data_start_row = st.number_input("数据起始行索引", min_value=0, max_value=len(df)-1, value=3)
    
    with col_clean2:
        st.write("")
        st.write("")
        col_clean_btn1, col_clean_btn2, col_clean_btn3 = st.columns(3)
        with col_clean_btn1:
            if st.button("智能清理", key="btn_clean"):
                agent.save_original_data()
                success = agent.smart_clean_data(header_row, data_start_row)
                if success:
                    agent.drop_empty_columns()
                    st.success("数据清理成功！")
                    st.rerun()
                else:
                    st.error("清理失败")
        with col_clean_btn2:
            if st.button("自动修复表头", key="btn_fix_header"):
                agent.save_original_data()
                success = agent.auto_fix_header()
                if success:
                    st.success("表头修复成功！")
                    st.rerun()
                else:
                    st.error("表头修复失败")
        with col_clean_btn3:
            if st.button("恢复原始数据", key="btn_restore_clean"):
                success = agent.reset_transpose()
                if success:
                    st.success("已恢复原始数据！")
                    st.rerun()
                else:
                    st.warning("没有保存的原始数据")
    
    st.divider()
    
    st.subheader("🔄 数据转置")
    st.info("如果你的数据是交叉表格式（指标在行，年份/类别在列），可以使用转置功能将其转换为标准格式")
    
    col_trans1, col_trans2 = st.columns([2, 1])
    
    with col_trans1:
        index_col = st.selectbox("选择索引列（转置后作为列名）", ['无'] + df.columns.tolist())
        index_col = None if index_col == '无' else index_col
    
    with col_trans2:
        st.write("")
        st.write("")
        col_trans_btn1, col_trans_btn2 = st.columns(2)
        with col_trans_btn1:
            if st.button("转置数据", key="btn_transpose"):
                agent.save_original_data()
                success = agent.transpose_data(index_col)
                if success:
                    st.success("数据转置成功！")
                    st.rerun()
                else:
                    st.error("转置失败")
        with col_trans_btn2:
            if st.button("恢复原始数据", key="btn_restore_transpose"):
                success = agent.reset_transpose()
                if success:
                    st.success("已恢复原始数据！")
                    st.rerun()
                else:
                    st.warning("没有保存的原始数据")
    
    st.divider()
    
    categorical_cols = structure.get('categorical_columns', [])
    numeric_cols = structure.get('numeric_columns', [])
    
    if len(categorical_cols) == 0 or len(numeric_cols) == 0:
        st.warning("⚠️ **数据格式问题**")
        st.markdown("""
        **可能的原因和解决方案：**
        
        1. **数据是交叉表格式**（指标在行，年份/类别在列）
           - 解决方案：使用「数据转置」功能
           - 示例：将行变为年份，列变为指标
        
        2. **数据包含标题行或注释**
           - 解决方案：使用「数据清理」功能，设置正确的表头行和数据起始行
        
        3. **数值列被识别为文本**
           - 解决方案：检查数据中是否有非数字字符（如空格、特殊符号）
        
        **建议操作：**
        - 先查看「数据预览」确认数据格式
        - 如果数据是交叉表，点击「转置数据」
        - 如果数据有标题行，使用「智能清理」
        """)
    
    st.subheader("图表配置")
    chart_type = st.selectbox("选择图表类型", ['bar', 'line', 'combo'], format_func={
        'bar': '柱状图',
        'line': '折线图',
        'combo': '组合图'
    }.get)
    
    st.info(f"📊 **列类型识别**: 分类列({len(categorical_cols)}个) | 数值列({len(numeric_cols)}个)")
    
    col_axis1, col_axis2 = st.columns([1, 1])
    
    with col_axis1:
        st.subheader("📈 X轴（横轴）")
        st.caption("选择分类列（如日期、类别等）")
        
        if categorical_cols:
            x_col = st.selectbox("选择X轴", categorical_cols)
            sample_values = df[x_col].head(3).tolist()
            st.caption(f"示例值: {sample_values}...")
        else:
            st.warning("⚠️ 没有找到分类列，请检查数据格式或尝试转置数据")
            x_col = None
    
    with col_axis2:
        st.subheader("📉 Y轴（纵轴）")
        st.caption("选择数值列（如销售额、产量等）")
        
        if numeric_cols:
            y_cols = st.multiselect("选择Y轴（可多选）", numeric_cols, default=numeric_cols[:2] if len(numeric_cols) >= 2 else numeric_cols[:1])
            
            if y_cols:
                st.success(f"已选择 {len(y_cols)} 个指标")
            else:
                st.warning("请至少选择一个Y轴")
        else:
            st.warning("⚠️ 没有找到数值列，请检查数据格式或尝试转置数据")
            y_cols = []
    
    chart_title = st.text_input("图表标题", value=f"{chart_type}图 - {x_col}")
    
    col_chart_settings = st.columns(3)
    with col_chart_settings[0]:
        show_values = st.checkbox("显示数值标签", value=True)
    with col_chart_settings[1]:
        show_legend = st.checkbox("显示图例", value=True)
    with col_chart_settings[2]:
        enable_animation = st.checkbox("启用动画", value=True)
    
    if x_col and y_cols:
        with st.spinner("正在生成图表..."):
            try:
                fig = agent.generate_chart(
                    chart_type=chart_type,
                    x_col=x_col,
                    y_cols=y_cols,
                    title=chart_title,
                    x_label=x_col,
                    y_label='值',
                    animation=enable_animation,
                    show_values=show_values,
                    show_legend=show_legend
                )
                st.plotly_chart(fig, width='stretch')
                
                st.markdown("""
                **📊 图表交互说明:**
                - 🖱️ **悬停**: 查看数据详情
                - 🔍 **缩放**: 使用鼠标滚轮缩放
                - 🖼️ **平移**: 拖拽图表区域平移
                - 📋 **下载**: 点击右上角下载按钮保存图表
                - 📊 **图例**: 点击图例可隐藏/显示对应数据系列
                """)
            except Exception as e:
                st.error(f"图表生成失败: {e}")
    else:
        if not x_col:
            st.info("请选择X轴")
        else:
            st.info("请选择Y轴以生成图表")
    
    st.divider()
    
    st.subheader("数据分析")
    analysis = agent.analyze_data()
    
    tab1, tab2 = st.tabs(["统计摘要", "相关性分析"])
    
    with tab1:
        if 'summary' in analysis:
            summary_df = pd.DataFrame(analysis['summary']).T
            st.dataframe(summary_df, width='stretch')
    
    with tab2:
        if 'correlation' in analysis and analysis['correlation']:
            corr_df = pd.DataFrame(analysis['correlation'])
            st.dataframe(corr_df, width='stretch')
else:
    st.info("请上传数据文件或加载示例数据开始使用")

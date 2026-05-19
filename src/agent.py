from .data_processor import DataProcessor
from .chart_generator import ChartGenerator
import pandas as pd
from typing import Dict, List, Optional

class DataVisualizationAgent:
    def __init__(self):
        self.data_processor = DataProcessor()
        self.chart_generator = ChartGenerator()
    
    def load_data(self, data_type: str, **kwargs) -> bool:
        if data_type == 'csv':
            if 'stream' in kwargs:
                return self.data_processor.load_csv_from_stream(kwargs['stream'])
            return self.data_processor.load_csv(kwargs.get('file_path', ''))
        elif data_type == 'json':
            if 'stream' in kwargs:
                return self.data_processor.load_json_from_stream(kwargs['stream'])
            return self.data_processor.load_json(kwargs.get('file_path', ''))
        elif data_type == 'excel':
            if 'stream' in kwargs:
                return self.data_processor.load_excel_from_stream(kwargs['stream'], kwargs.get('sheet_name', 0))
            return self.data_processor.load_excel(kwargs.get('file_path', ''), kwargs.get('sheet_name', 0))
        elif data_type == 'sample':
            self.data_processor.generate_sample_data(kwargs.get('sample_type', 'sales'))
            return True
        return False
    
    def get_data(self) -> Optional[pd.DataFrame]:
        return self.data_processor.get_data()
    
    def get_numeric_columns(self) -> List[str]:
        return self.data_processor.get_numeric_columns()
    
    def get_categorical_columns(self) -> List[str]:
        return self.data_processor.get_categorical_columns()
    
    def get_summary(self) -> Dict:
        return self.data_processor.get_summary()
    
    def transpose_data(self) -> bool:
        return self.data_processor.transpose_data()
    
    def reset_data(self) -> bool:
        return self.data_processor.reset_data()
    
    def fill_missing_values(self, strategy: str = 'mean', columns: Optional[List[str]] = None) -> bool:
        return self.data_processor.fill_missing_values(strategy, columns)
    
    def convert_column_type(self, column: str, target_type: str) -> bool:
        return self.data_processor.convert_column_type(column, target_type)
    
    def filter_rows(self, column: str, condition: str, value) -> bool:
        return self.data_processor.filter_rows(column, condition, value)
    
    def sort_data(self, column: str, ascending: bool = True) -> bool:
        return self.data_processor.sort_data(column, ascending)
    
    def drop_columns(self, columns: List[str]) -> bool:
        return self.data_processor.drop_columns(columns)
    
    def detect_quality_issues(self) -> Dict:
        return self.data_processor.detect_quality_issues()
    
    def generate_chart(self, chart_type: str, x_col: str, y_cols: List[str], title: str = "", **kwargs):
        try:
            df = self.data_processor.get_data()
            if df is None:
                return self.chart_generator._create_error_figure("未加载数据")
            
            color_palette = kwargs.get('color_palette', 'default')
            y_range = kwargs.get('y_range', None)
            
            if chart_type == '柱状图' or chart_type == 'bar':
                show_values = kwargs.get('show_values', True)
                show_error_bars = kwargs.get('show_error_bars', False)
                return self.chart_generator.create_bar_chart(df, x_col, y_cols, title, show_values, color_palette, y_range, show_error_bars)
            elif chart_type == '折线图' or chart_type == 'line':
                show_points = kwargs.get('show_points', True)
                smooth = kwargs.get('smooth', False)
                show_values = kwargs.get('show_values', False)
                show_trendline = kwargs.get('show_trendline', False)
                color_by = kwargs.get('color_by', None)
                return self.chart_generator.create_line_chart(df, x_col, y_cols, title, show_points, smooth, color_palette, y_range, show_values, show_trendline, color_by)
            elif chart_type == '组合图' or chart_type == 'combo':
                return self.chart_generator.create_combo_chart(df, x_col, y_cols, title, color_palette, y_range)
            elif chart_type == '饼图' or chart_type == 'pie':
                show_percent = kwargs.get('show_percent', True)
                hole_size = kwargs.get('hole_size', 0.0)
                return self.chart_generator.create_pie_chart(df, x_col, y_cols[0], title, color_palette, show_percent, hole_size)
            elif chart_type == '直方图' or chart_type == 'histogram':
                bins = kwargs.get('bins', 10)
                show_kde = kwargs.get('show_kde', False)
                return self.chart_generator.create_histogram(df, x_col, title, bins, color_palette, show_kde)
            elif chart_type == '散点图' or chart_type == 'scatter':
                color_by = kwargs.get('color_by', None)
                show_trendline = kwargs.get('show_trendline', False)
                return self.chart_generator.create_scatter_chart(df, x_col, y_cols[0], title, color_by, color_palette, show_trendline)
            else:
                return self.chart_generator._create_error_figure(f"不支持的图表类型: {chart_type}")
        except Exception as e:
            print(f"Error generating chart: {e}")
            return self.chart_generator._create_error_figure(f"图表生成失败: {str(e)}")
    
    def get_supported_charts(self) -> List[str]:
        return self.chart_generator.get_supported_charts()
    
    def get_supported_palettes(self) -> List[str]:
        return self.chart_generator.get_supported_palettes()
    
    def suggest_chart_columns(self) -> Dict[str, List[str]]:
        return self.data_processor.suggest_chart_columns()
    
    def auto_detect_and_fix(self):
        return self.data_processor.auto_detect_and_fix()
    
    def get_all_columns(self) -> List[str]:
        return self.data_processor.get_all_columns()
    
    def group_by_and_aggregate(self, group_cols: List[str], agg_cols: List[str], agg_func: str = 'sum') -> bool:
        return self.data_processor.group_by_and_aggregate(group_cols, agg_cols, agg_func)
    
    def calculate_correlation(self, col1: str, col2: str) -> float:
        return self.data_processor.calculate_correlation(col1, col2)
    
    def get_correlation_matrix(self):
        return self.data_processor.get_correlation_matrix()
    
    def get_descriptive_stats(self):
        return self.data_processor.get_descriptive_stats()
    
    def get_value_counts(self, col: str, top_n: int = 10):
        return self.data_processor.get_value_counts(col, top_n)
    
    def add_moving_average(self, col: str, window: int = 7) -> bool:
        return self.data_processor.add_moving_average(col, window)
    
    def add_cumulative_sum(self, col: str) -> bool:
        return self.data_processor.add_cumulative_sum(col)
    
    def pivot_table(self, index_col: str, columns_col: str, values_col: str, aggfunc: str = 'sum') -> bool:
        return self.data_processor.pivot_table(index_col, columns_col, values_col, aggfunc)

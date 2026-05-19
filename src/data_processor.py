import pandas as pd
import numpy as np
import json
import re
from typing import Dict, List, Optional

class DataProcessor:
    def __init__(self):
        self.data = None
        self.data_type = None
        self._original_data = None
    
    def load_csv(self, file_path: str) -> bool:
        try:
            self.data = pd.read_csv(file_path)
            self.data_type = 'csv'
            return True
        except Exception as e:
            print(f"Error loading CSV: {e}")
            return False
    
    def load_csv_from_stream(self, stream) -> bool:
        try:
            self.data = pd.read_csv(stream)
            self.data_type = 'csv'
            return True
        except Exception as e:
            print(f"Error loading CSV from stream: {e}")
            return False
    
    def load_json(self, file_path: str) -> bool:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                json_data = json.load(f)
                if isinstance(json_data, list) and len(json_data) > 0:
                    self.data = pd.DataFrame(json_data)
                else:
                    self.data = pd.DataFrame.from_dict(json_data, orient='index').T
                self.data_type = 'json'
                return True
        except Exception as e:
            print(f"Error loading JSON: {e}")
            return False
    
    def load_json_from_stream(self, stream) -> bool:
        try:
            json_data = json.load(stream)
            if isinstance(json_data, list) and len(json_data) > 0:
                self.data = pd.DataFrame(json_data)
            else:
                self.data = pd.DataFrame.from_dict(json_data, orient='index').T
            self.data_type = 'json'
            return True
        except Exception as e:
            print(f"Error loading JSON from stream: {e}")
            return False
    
    def load_excel(self, file_path: str, sheet_name: str = 0) -> bool:
        try:
            self.data = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl')
            self.data_type = 'excel'
            return True
        except Exception as e:
            print(f"Error loading Excel: {e}")
            return False
    
    def load_excel_from_stream(self, stream, sheet_name: str = 0) -> bool:
        try:
            self.data = pd.read_excel(stream, sheet_name=sheet_name, engine='openpyxl')
            self.data_type = 'excel'
            return True
        except Exception as e:
            print(f"Error loading Excel from stream: {e}")
            return False
    
    def generate_sample_data(self, data_type: str = 'sales'):
        np.random.seed(42)
        if data_type == 'sales':
            months = ['一月', '二月', '三月', '四月', '五月', '六月', '七月', '八月', '九月', '十月', '十一月', '十二月']
            data = {
                '月份': months,
                '销售额': np.random.randint(5000, 20000, 12),
                '利润': np.random.randint(500, 3000, 12),
                '订单数': np.random.randint(50, 200, 12)
            }
        elif data_type == 'weather':
            days = [f'第{i}天' for i in range(1, 31)]
            data = {
                '日期': days,
                '温度': np.random.randint(15, 35, 30),
                '湿度': np.random.randint(40, 90, 30),
                '降雨量': np.random.randint(0, 50, 30)
            }
        else:
            categories = ['A', 'B', 'C', 'D', 'E']
            data = {
                '类别': categories,
                '数值1': np.random.randint(10, 100, 5),
                '数值2': np.random.randint(10, 100, 5)
            }
        self.data = pd.DataFrame(data)
        self.data_type = 'sample'
    
    def _is_numeric_column(self, col: str) -> bool:
        if col not in self.data.columns:
            return False
        
        series = self.data[col]
        non_null_count = series.notna().sum()
        
        if non_null_count == 0:
            return False
        
        try:
            test_series = pd.to_numeric(series, errors='coerce')
            success_rate = test_series.notna().sum() / non_null_count
            
            if success_rate >= 0.8:
                return True
        except Exception:
            pass
        
        if pd.api.types.is_numeric_dtype(series):
            return True
        
        return False
    
    def _is_categorical_column(self, col: str) -> bool:
        if col not in self.data.columns:
            return False
        
        if self._is_numeric_column(col):
            series = self.data[col]
            if series.nunique() <= min(20, len(series) * 0.3):
                return True
        
        series = self.data[col]
        if pd.api.types.is_string_dtype(series):
            return True
        
        if pd.api.types.is_datetime64_dtype(series):
            return True
        
        if pd.api.types.is_categorical_dtype(series):
            return True
        
        return False
    
    def get_numeric_columns(self) -> List[str]:
        if self.data is None:
            return []
        
        numeric_cols = []
        for col in self.data.columns:
            if self._is_numeric_column(col):
                numeric_cols.append(col)
        
        if not numeric_cols:
            numeric_cols = self.data.select_dtypes(include=['number']).columns.tolist()
        
        return numeric_cols
    
    def get_categorical_columns(self) -> List[str]:
        if self.data is None:
            return []
        
        categorical_cols = []
        numeric_cols = set(self.get_numeric_columns())
        
        for col in self.data.columns:
            if self._is_categorical_column(col):
                categorical_cols.append(col)
        
        if not categorical_cols:
            for col in self.data.columns:
                if col not in numeric_cols:
                    categorical_cols.append(col)
        
        return categorical_cols
    
    def get_all_columns(self) -> List[str]:
        if self.data is None:
            return []
        return list(self.data.columns)
    
    def get_data(self) -> Optional[pd.DataFrame]:
        return self.data
    
    def get_summary(self) -> Dict:
        if self.data is None:
            return {}
        
        numeric_cols = self.get_numeric_columns()
        categorical_cols = self.get_categorical_columns()
        
        return {
            'rows': len(self.data),
            'columns': len(self.data.columns),
            'columns_list': list(self.data.columns),
            'numeric_columns': numeric_cols,
            'categorical_columns': categorical_cols,
            'column_types': self._get_column_types_detail()
        }
    
    def _get_column_types_detail(self) -> Dict[str, Dict]:
        if self.data is None:
            return {}
        
        details = {}
        for col in self.data.columns:
            is_numeric = self._is_numeric_column(col)
            is_categorical = self._is_categorical_column(col)
            
            series = self.data[col]
            details[col] = {
                'is_numeric': is_numeric,
                'is_categorical': is_categorical,
                'dtype': str(series.dtype),
                'suggested_for': []
            }
            
            if is_numeric and is_categorical:
                details[col]['suggested_for'] = ['X轴', 'Y轴']
            elif is_numeric:
                details[col]['suggested_for'] = ['Y轴']
            elif is_categorical:
                details[col]['suggested_for'] = ['X轴']
        
        return details
    
    def suggest_chart_columns(self) -> Dict[str, List[str]]:
        if self.data is None:
            return {'x_columns': [], 'y_columns': [], 'suggestions': []}
        
        numeric_cols = self.get_numeric_columns()
        categorical_cols = self.get_categorical_columns()
        
        suggestions = []
        
        if len(categorical_cols) == 0:
            suggestions.append("未找到分类列，建议检查数据格式或尝试转置")
        
        if len(numeric_cols) == 0:
            suggestions.append("未找到数值列，建议检查数据格式或尝试转置")
        
        if len(categorical_cols) == 1 and len(numeric_cols) > 1:
            first_col = categorical_cols[0]
            if first_col in ['指标', '类别', '名称', '项目', '类型', '指标名称']:
                suggestions.append("数据可能是交叉表格式，建议使用转置功能")
        
        return {
            'x_columns': categorical_cols,
            'y_columns': numeric_cols,
            'suggestions': suggestions,
            'is_cross_table': len(categorical_cols) == 1 and len(numeric_cols) > 1 and categorical_cols[0] in ['指标', '类别', '名称', '项目', '类型']
        }
    
    def transpose_data(self) -> bool:
        if self.data is None:
            return False
        try:
            self.save_original()
            self.data = self.data.T
            if len(self.data) > 0:
                new_header = self.data.iloc[0].tolist()
                new_header = [str(h).strip() if pd.notna(h) else f'Column_{i}' for i, h in enumerate(new_header)]
                self.data = self.data[1:]
                self.data.columns = new_header
                self.data = self.data.reset_index(drop=True)
            return True
        except Exception as e:
            print(f"Error transposing data: {e}")
            return False
    
    def save_original(self):
        if self.data is not None:
            self._original_data = self.data.copy()
    
    def reset_data(self):
        if self._original_data is not None:
            self.data = self._original_data.copy()
            return True
        return False
    
    def fill_missing_values(self, strategy: str = 'mean', columns: Optional[List[str]] = None):
        if self.data is None:
            return False
        
        cols = columns if columns else self.get_numeric_columns()
        
        for col in cols:
            if col in self.data.columns:
                if strategy == 'mean':
                    val = self.data[col].mean()
                elif strategy == 'median':
                    val = self.data[col].median()
                elif strategy == 'zero':
                    val = 0
                else:
                    val = 0
                self.data[col] = self.data[col].fillna(val)
        return True
    
    def convert_column_type(self, column: str, target_type: str):
        if self.data is None or column not in self.data.columns:
            return False
        try:
            if target_type == 'numeric':
                self.data[column] = pd.to_numeric(self.data[column], errors='coerce')
            elif target_type == 'string':
                self.data[column] = self.data[column].astype(str)
            return True
        except Exception as e:
            print(f"Error converting column type: {e}")
            return False
    
    def filter_rows(self, column: str, condition: str, value):
        if self.data is None or column not in self.data.columns:
            return False
        try:
            if condition == 'greater_than' or condition == '>':
                self.data = self.data[self.data[column] > value]
            elif condition == 'less_than' or condition == '<':
                self.data = self.data[self.data[column] < value]
            elif condition == 'equals' or condition == '=':
                self.data = self.data[self.data[column] == value]
            elif condition == '!=':
                self.data = self.data[self.data[column] != value]
            elif condition == '>=':
                self.data = self.data[self.data[column] >= value]
            elif condition == '<=':
                self.data = self.data[self.data[column] <= value]
            elif condition == 'contains':
                self.data = self.data[self.data[column].astype(str).str.contains(str(value))]
            elif condition == 'not contains':
                self.data = self.data[~self.data[column].astype(str).str.contains(str(value))]
            self.data = self.data.reset_index(drop=True)
            return True
        except Exception as e:
            print(f"Error filtering rows: {e}")
            return False
    
    def sort_data(self, column: str, ascending: bool = True):
        if self.data is None or column not in self.data.columns:
            return False
        try:
            self.data = self.data.sort_values(by=column, ascending=ascending)
            self.data = self.data.reset_index(drop=True)
            return True
        except Exception as e:
            print(f"Error sorting data: {e}")
            return False
    
    def drop_columns(self, columns: List[str]):
        if self.data is None:
            return False
        try:
            self.data = self.data.drop(columns=[c for c in columns if c in self.data.columns])
            return True
        except Exception as e:
            print(f"Error dropping columns: {e}")
            return False
    
    def detect_quality_issues(self):
        if self.data is None:
            return {'issues': [], 'summary': {}}
        
        issues = []
        for col in self.data.columns:
            missing_count = self.data[col].isnull().sum()
            if missing_count > 0:
                issues.append(f"列 '{col}' 有 {missing_count} 个缺失值")
        
        return {
            'issues': issues,
            'summary': {
                'total_rows': len(self.data),
                'total_columns': len(self.data.columns),
                'issues_found': len(issues)
            }
        }
    
    def auto_detect_and_fix(self):
        if self.data is None:
            return
        
        suggestions = self.suggest_chart_columns()
        
        if suggestions.get('is_cross_table', False):
            self.transpose_data()
            return {'fixed': True, 'action': '转置数据', 'message': '检测到交叉表格式，已自动转置'}
        
        return {'fixed': False, 'action': None, 'message': '数据格式正常'}
    
    def group_by_and_aggregate(self, group_cols: List[str], agg_cols: List[str], agg_func: str = 'sum') -> bool:
        if self.data is None:
            return False
        try:
            self.save_original()
            agg_funcs = {col: agg_func for col in agg_cols}
            self.data = self.data.groupby(group_cols).agg(agg_funcs).reset_index()
            return True
        except Exception as e:
            print(f"Error grouping and aggregating data: {e}")
            return False
    
    def calculate_correlation(self, col1: str, col2: str) -> float:
        if self.data is None or col1 not in self.data.columns or col2 not in self.data.columns:
            return 0.0
        try:
            return self.data[[col1, col2]].corr().iloc[0, 1]
        except Exception as e:
            print(f"Error calculating correlation: {e}")
            return 0.0
    
    def get_correlation_matrix(self) -> Optional[pd.DataFrame]:
        if self.data is None:
            return None
        numeric_cols = self.get_numeric_columns()
        if len(numeric_cols) < 2:
            return None
        try:
            return self.data[numeric_cols].corr()
        except Exception as e:
            print(f"Error getting correlation matrix: {e}")
            return None
    
    def get_descriptive_stats(self) -> Optional[pd.DataFrame]:
        if self.data is None:
            return None
        numeric_cols = self.get_numeric_columns()
        if not numeric_cols:
            return None
        try:
            stats = self.data[numeric_cols].describe().T
            stats['median'] = self.data[numeric_cols].median()
            stats['mode'] = self.data[numeric_cols].mode().iloc[0]
            stats['skew'] = self.data[numeric_cols].skew()
            stats['kurtosis'] = self.data[numeric_cols].kurtosis()
            return stats[['count', 'mean', 'std', 'min', '25%', '50%', 'median', '75%', 'max', 'mode', 'skew', 'kurtosis']]
        except Exception as e:
            print(f"Error getting descriptive stats: {e}")
            return None
    
    def get_value_counts(self, col: str, top_n: int = 10) -> Optional[pd.DataFrame]:
        if self.data is None or col not in self.data.columns:
            return None
        try:
            counts = self.data[col].value_counts().head(top_n).reset_index()
            counts.columns = [col, 'count']
            counts['percentage'] = (counts['count'] / counts['count'].sum() * 100).round(2)
            return counts
        except Exception as e:
            print(f"Error getting value counts: {e}")
            return None
    
    def add_moving_average(self, col: str, window: int = 7) -> bool:
        if self.data is None or col not in self.data.columns:
            return False
        try:
            self.data[f'{col}_MA{window}'] = self.data[col].rolling(window=window).mean()
            return True
        except Exception as e:
            print(f"Error adding moving average: {e}")
            return False
    
    def add_cumulative_sum(self, col: str) -> bool:
        if self.data is None or col not in self.data.columns:
            return False
        try:
            self.data[f'{col}_CS'] = self.data[col].cumsum()
            return True
        except Exception as e:
            print(f"Error adding cumulative sum: {e}")
            return False
    
    def pivot_table(self, index_col: str, columns_col: str, values_col: str, aggfunc: str = 'sum') -> bool:
        if self.data is None:
            return False
        try:
            self.save_original()
            self.data = self.data.pivot_table(index=index_col, columns=columns_col, values=values_col, aggfunc=aggfunc).reset_index()
            return True
        except Exception as e:
            print(f"Error creating pivot table: {e}")
            return False

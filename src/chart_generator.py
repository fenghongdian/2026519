import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Optional, Tuple, List

class ChartGenerator:
    def __init__(self):
        self.default_colors = [
            '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
            '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'
        ]
    
    def _get_colors(self, palette_name: str, count: int) -> List[str]:
        palette_name = str(palette_name).lower().strip()
        
        if palette_name == 'default':
            palette = self.default_colors
        else:
            try:
                palettes = {
                    'rainbow': px.colors.qualitative.Plotly,
                    'viridis': px.colors.sequential.Viridis,
                    'plasma': px.colors.sequential.Plasma,
                    'inferno': px.colors.sequential.Inferno,
                    'magma': px.colors.sequential.Magma,
                    'cividis': px.colors.sequential.Cividis,
                    'coolwarm': px.colors.diverging.RdBu,
                    'rdbu': px.colors.diverging.RdBu,
                    'blues': px.colors.sequential.Blues,
                    'greens': px.colors.sequential.Greens,
                    'oranges': px.colors.sequential.Oranges,
                    'reds': px.colors.sequential.Reds,
                    'purples': px.colors.sequential.Purples,
                    'plotly': px.colors.qualitative.Plotly,
                    'dark2': px.colors.qualitative.Dark2,
                    'paired': px.colors.qualitative.Paired,
                    'pastel1': px.colors.qualitative.Pastel1,
                    'pastel2': px.colors.qualitative.Pastel2,
                    'set1': px.colors.qualitative.Set1,
                    'set2': px.colors.qualitative.Set2,
                    'set3': px.colors.qualitative.Set3,
                    'turbo': px.colors.sequential.Turbo,
                    'icefire': px.colors.diverging.RdGy,
                    'spectral': px.colors.diverging.Spectral,
                }
                palette = palettes.get(palette_name, self.default_colors)
            except Exception:
                palette = self.default_colors
        
        if not isinstance(palette, list) or len(palette) == 0:
            palette = self.default_colors
        
        if count <= len(palette):
            return palette[:count]
        
        result = []
        for i in range(count):
            result.append(palette[i % len(palette)])
        return result
    
    def _create_base_layout(self, title: str, x_title: str, y_title: str, height: int = 500, 
                          show_legend: bool = True, hover_mode: str = 'x unified') -> dict:
        return {
            'title': {
                'text': title,
                'font': {'size': 16, 'weight': 'bold'},
                'x': 0.5,
                'xanchor': 'center'
            },
            'xaxis': {
                'title': {'text': x_title, 'font': {'size': 12}},
                'tickangle': -45,
                'gridcolor': '#e0e0e0',
                'linecolor': '#999',
                'linewidth': 1
            },
            'yaxis': {
                'title': {'text': y_title, 'font': {'size': 12}},
                'gridcolor': '#e0e0e0',
                'linecolor': '#999',
                'linewidth': 1
            },
            'showlegend': show_legend,
            'hovermode': hover_mode,
            'height': height,
            'plot_bgcolor': 'white',
            'paper_bgcolor': 'white',
            'legend': {
                'orientation': 'h',
                'yanchor': 'bottom',
                'y': -0.3,
                'xanchor': 'center',
                'x': 0.5
            },
            'margin': {'l': 60, 'r': 60, 't': 80, 'b': 100}
        }
    
    def create_bar_chart(self, df: pd.DataFrame, x_col: str, y_cols: list, title: str = "",
                        show_values: bool = True, color_palette: str = 'default', 
                        y_range: Tuple[float, float] = None, show_error_bars: bool = False):
        try:
            colors = self._get_colors(color_palette, len(y_cols))
            
            if isinstance(x_col, list) and len(x_col) > 1:
                x_labels = df[x_col].astype(str).agg(' - '.join, axis=1)
                x_title = ' - '.join(x_col)
            else:
                x_labels = df[x_col] if isinstance(x_col, str) else df[x_col[0]]
                x_title = x_col if isinstance(x_col, str) else ' - '.join(x_col)
            
            fig = go.Figure()
            
            for i, y_col in enumerate(y_cols):
                y_data = pd.to_numeric(df[y_col], errors='coerce')
                
                fig.add_trace(go.Bar(
                    x=x_labels,
                    y=y_data,
                    name=y_col,
                    marker=dict(
                        color=colors[i],
                        line=dict(color='#333', width=1)
                    ),
                    text=y_data.round(2) if show_values else None,
                    textposition='outside',
                    textfont=dict(size=10, weight='bold'),
                    hovertemplate=f'<b>{y_col}</b><br>类别: %{{x}}<br>值: %{{y:.2f}}<extra></extra>',
                    opacity=0.85
                ))
            
            base_layout = self._create_base_layout(
                title if title else f'柱状图: {x_title}',
                x_title,
                '数值'
            )
            base_layout['barmode'] = 'group'
            base_layout['bargap'] = 0.1
            base_layout['bargroupgap'] = 0.05
            
            fig.update_layout(base_layout)
            
            if y_range:
                fig.update_yaxes(range=y_range)
            
            return fig
        except Exception as e:
            print(f"Error creating bar chart: {e}")
            return self._create_error_figure(str(e))
    
    def create_line_chart(self, df: pd.DataFrame, x_col: str, y_cols: list, title: str = "",
                         show_points: bool = True, smooth: bool = False, color_palette: str = 'default',
                         y_range: Tuple[float, float] = None, show_values: bool = False,
                         show_trendline: bool = False, color_by: str = None):
        try:
            main_x_col = x_col if isinstance(x_col, str) else x_col[0]
            
            working_df = df.copy()
            
            for y_col in y_cols:
                working_df[y_col] = pd.to_numeric(working_df[y_col], errors='coerce')
            
            working_df = working_df.dropna(subset=y_cols)
            working_df = working_df.sort_values(by=main_x_col).reset_index(drop=True)
            
            if len(working_df) == 0:
                return self._create_error_figure("数据为空或Y轴列没有有效数值")
            
            colors = self._get_colors(color_palette, len(y_cols) if not color_by else len(working_df[color_by].unique()))
            
            fig = go.Figure()
            
            if color_by and color_by in working_df.columns:
                unique_groups = sorted(working_df[color_by].unique())
                for group_idx, group_val in enumerate(unique_groups):
                    group_data = working_df[working_df[color_by] == group_val].copy()
                    group_data = group_data.sort_values(by=main_x_col).reset_index(drop=True)
                    
                    for y_col in y_cols:
                        x_vals = group_data[main_x_col].tolist()
                        y_vals = group_data[y_col].tolist()
                        
                        if len(x_vals) < 2:
                            continue
                        
                        fig.add_trace(go.Scatter(
                            x=x_vals,
                            y=y_vals,
                            name=f"{group_val}",
                            line=dict(
                                color=colors[group_idx % len(colors)],
                                width=3,
                                shape='linear' if not smooth else 'spline'
                            ),
                            mode='lines+markers' if show_points else 'lines',
                            marker=dict(size=8, color=colors[group_idx % len(colors)]),
                            connectgaps=True,
                            hovertemplate=f'<b>{group_val}</b><br>{main_x_col}: %{{x}}<br>{y_col}: %{{y:.2f}}<extra></extra>'
                        ))
            else:
                for i, y_col in enumerate(y_cols):
                    x_vals = working_df[main_x_col].tolist()
                    y_vals = working_df[y_col].tolist()
                    
                    if len(x_vals) < 2:
                        continue
                    
                    fig.add_trace(go.Scatter(
                        x=x_vals,
                        y=y_vals,
                        name=y_col,
                        line=dict(
                            color=colors[i % len(colors)],
                            width=3,
                            shape='linear' if not smooth else 'spline'
                        ),
                        mode='lines+markers' if show_points else 'lines',
                        marker=dict(size=8, color=colors[i % len(colors)]),
                        connectgaps=True,
                        hovertemplate=f'<b>{y_col}</b><br>{main_x_col}: %{{x}}<br>值: %{{y:.2f}}<extra></extra>'
                    ))
                    
                    if show_trendline and len(y_vals) > 1:
                        import numpy as np
                        z = np.polyfit(range(len(y_vals)), y_vals, 1)
                        p = np.poly1d(z)
                        fig.add_trace(go.Scatter(
                            x=x_vals,
                            y=p(range(len(y_vals))),
                            name=f'{y_col} 趋势线',
                            line=dict(color=colors[i % len(colors)], width=2, dash='dash'),
                            mode='lines',
                            opacity=0.7
                        ))
            
            base_layout = self._create_base_layout(
                title if title else f'折线图: {main_x_col}',
                main_x_col,
                '数值'
            )
            fig.update_layout(base_layout)
            
            if y_range:
                fig.update_yaxes(range=y_range)
            
            return fig
        except Exception as e:
            print(f"Error creating line chart: {e}")
            return self._create_error_figure(str(e))
    
    def create_combo_chart(self, df: pd.DataFrame, x_col: str, y_cols: list, title: str = "",
                          color_palette: str = 'default', y_range: Tuple[float, float] = None):
        try:
            colors = self._get_colors(color_palette, len(y_cols))
            
            if isinstance(x_col, list) and len(x_col) > 1:
                x_labels = df[x_col].astype(str).agg(' - '.join, axis=1)
                x_title = ' - '.join(x_col)
            else:
                x_labels = df[x_col] if isinstance(x_col, str) else df[x_col[0]]
                x_title = x_col if isinstance(x_col, str) else ' - '.join(x_col)
            
            bar_cols = y_cols[:len(y_cols)//2] if len(y_cols) > 1 else y_cols[:1]
            line_cols = y_cols[len(y_cols)//2:] if len(y_cols) > 1 else y_cols[1:]
            
            fig = go.Figure()
            
            for i, y_col in enumerate(bar_cols):
                y_data = pd.to_numeric(df[y_col], errors='coerce')
                fig.add_trace(go.Bar(
                    x=x_labels,
                    y=y_data,
                    name=y_col,
                    marker=dict(
                        color=colors[i],
                        line=dict(color='#333', width=1)
                    ),
                    opacity=0.85,
                    hovertemplate=f'<b>{y_col}</b><br>类别: %{{x}}<br>值: %{{y:.2f}}<extra></extra>'
                ))
            
            for i, y_col in enumerate(line_cols):
                idx = (i + len(bar_cols)) % len(colors)
                y_data = pd.to_numeric(df[y_col], errors='coerce')
                fig.add_trace(go.Scatter(
                    x=x_labels,
                    y=y_data,
                    name=y_col,
                    line=dict(color=colors[idx], width=3),
                    mode='lines+markers',
                    marker=dict(size=8, color=colors[idx]),
                    yaxis='y2',
                    hovertemplate=f'<b>{y_col}</b><br>类别: %{{x}}<br>值: %{{y:.2f}}<extra></extra>'
                ))
            
            base_layout = self._create_base_layout(
                title if title else f'组合图: {x_title}',
                x_title,
                '柱状图数值'
            )
            base_layout['yaxis2'] = dict(
                title='折线图数值',
                overlaying='y',
                side='right',
                gridcolor='#e0e0e0',
                linecolor='#999',
                linewidth=1
            )
            
            fig.update_layout(base_layout)
            
            if y_range:
                fig.update_yaxes(range=y_range)
            
            return fig
        except Exception as e:
            print(f"Error creating combo chart: {e}")
            return self._create_error_figure(str(e))
    
    def create_pie_chart(self, df: pd.DataFrame, labels_col: str, values_col: str, title: str = "",
                        color_palette: str = 'default', show_percent: bool = True,
                        hole_size: float = 0.0):
        try:
            colors = self._get_colors(color_palette, len(df))
            values_data = pd.to_numeric(df[values_col], errors='coerce')
            
            fig = go.Figure(data=[go.Pie(
                labels=df[labels_col],
                values=values_data,
                marker=dict(
                    colors=colors,
                    line=dict(color='#fff', width=2)
                ),
                textinfo='label+percent' if show_percent else 'label',
                textfont=dict(size=12),
                hoverinfo='label+value+percent',
                pull=[0.05] * len(df),
                hole=hole_size,
                rotation=0,
                sort=False
            )])
            
            pie_layout = {
                'title': {
                    'text': title if title else f'饼图: {labels_col}',
                    'font': {'size': 16, 'weight': 'bold'},
                    'x': 0.5,
                    'xanchor': 'center'
                },
                'showlegend': True,
                'height': 500,
                'plot_bgcolor': 'white',
                'paper_bgcolor': 'white',
                'legend': {
                    'orientation': 'h',
                    'yanchor': 'bottom',
                    'y': -0.1,
                    'xanchor': 'center',
                    'x': 0.5
                },
                'margin': {'l': 60, 'r': 60, 't': 80, 'b': 80}
            }
            
            fig.update_layout(pie_layout)
            
            return fig
        except Exception as e:
            print(f"Error creating pie chart: {e}")
            return self._create_error_figure(str(e))
    
    def create_histogram(self, df: pd.DataFrame, column: str, title: str = "",
                        bins: int = 10, color_palette: str = 'default', show_kde: bool = False):
        try:
            colors = self._get_colors(color_palette, 1)
            
            fig = go.Figure()
            
            fig.add_trace(go.Histogram(
                x=df[column],
                nbinsx=bins,
                marker_color=colors[0],
                hovertemplate=f'数值: %{{x:.2f}}<br>频数: %{{y}}<extra></extra>',
                name=column
            ))
            
            if show_kde:
                try:
                    import scipy.stats as stats
                    import numpy as np
                    
                    x_vals = np.linspace(df[column].min(), df[column].max(), 100)
                    kde = stats.gaussian_kde(df[column].dropna())
                    y_vals = kde(x_vals) * len(df) * (df[column].max() - df[column].min()) / bins
                    
                    fig.add_trace(go.Scatter(
                        x=x_vals,
                        y=y_vals,
                        mode='lines',
                        line=dict(color='#e74c3c', width=2),
                        name='KDE曲线'
                    ))
                except ImportError:
                    pass
            
            fig.update_layout(
                title=title if title else f'直方图: {column}',
                xaxis_title=column,
                yaxis_title='频数',
                showlegend=True,
                height=500,
                plot_bgcolor='white'
            )
            
            return fig
        except Exception as e:
            print(f"Error creating histogram: {e}")
            return self._create_error_figure(str(e))
    
    def create_scatter_chart(self, df: pd.DataFrame, x_col: str, y_col: str, title: str = "",
                           color_by: str = None, color_palette: str = 'default',
                           show_trendline: bool = False):
        try:
            fig = go.Figure()
            
            if color_by and color_by in df.columns:
                unique_colors = df[color_by].unique()
                colors = self._get_colors(color_palette, len(unique_colors))
                
                for i, color_val in enumerate(unique_colors):
                    subset = df[df[color_by] == color_val]
                    fig.add_trace(go.Scatter(
                        x=subset[x_col],
                        y=subset[y_col],
                        name=str(color_val),
                        mode='markers',
                        marker=dict(size=10, color=colors[i]),
                        hovertemplate=f'{x_col}: %{{x:.2f}}<br>{y_col}: %{{y:.2f}}<br>{color_by}: {color_val}<extra></extra>'
                    ))
            else:
                colors = self._get_colors(color_palette, 1)
                fig.add_trace(go.Scatter(
                    x=df[x_col],
                    y=df[y_col],
                    mode='markers',
                    marker=dict(size=10, color=colors[0]),
                    hovertemplate=f'{x_col}: %{{x:.2f}}<br>{y_col}: %{{y:.2f}}<extra></extra>'
                ))
            
            if show_trendline and color_by is None:
                import numpy as np
                z = np.polyfit(df[x_col], df[y_col], 1)
                p = np.poly1d(z)
                fig.add_trace(go.Scatter(
                    x=df[x_col],
                    y=p(df[x_col]),
                    name='趋势线',
                    line=dict(color='#e74c3c', width=2, dash='dash'),
                    mode='lines'
                ))
            
            fig.update_layout(
                title=title if title else f'散点图: {x_col} vs {y_col}',
                xaxis_title=x_col,
                yaxis_title=y_col,
                showlegend=True if color_by else False,
                height=500,
                plot_bgcolor='white'
            )
            
            return fig
        except Exception as e:
            print(f"Error creating scatter chart: {e}")
            return self._create_error_figure(str(e))
    
    def _create_error_figure(self, error_message: str) -> go.Figure:
        fig = go.Figure()
        fig.add_annotation(
            text=f"图表生成错误",
            xref="paper", yref="paper",
            x=0.5, y=0.6,
            showarrow=False,
            font=dict(size=16, weight='bold', color="#e74c3c")
        )
        fig.add_annotation(
            text=f"{error_message}",
            xref="paper", yref="paper",
            x=0.5, y=0.45,
            showarrow=False,
            font=dict(size=12, color="#7f8c8d")
        )
        fig.update_layout(
            title="图表生成失败",
            height=300,
            plot_bgcolor='white'
        )
        return fig
    
    def get_supported_charts(self) -> List[str]:
        return ['柱状图', '折线图', '组合图', '饼图', '直方图', '散点图']
    
    def get_supported_palettes(self) -> List[str]:
        return sorted([
            'default', 'rainbow', 'viridis', 'plasma', 'inferno', 'magma', 'cividis',
            'coolwarm', 'rdbu', 'blues', 'greens', 'oranges', 'reds', 'purples',
            'plotly', 'dark2', 'paired', 'pastel1', 'pastel2', 'set1', 'set2', 'set3'
        ])
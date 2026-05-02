# -*- coding: utf-8 -*-
"""
可视化模块
使用plotly生成各类交互式图表
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np


def create_score_distribution_histogram(df, subject=None, class_name=None, exam_type=None):
    """
    成绩分布直方图
    显示各分数段人数分布
    参数:
        df: 成绩数据DataFrame
        subject: 科目筛选
        class_name: 班级筛选
        exam_type: 考试类型筛选
    返回: plotly figure对象
    """
    if df.empty:
        return go.Figure()
    
    # 应用筛选条件
    filtered_df = df.copy()
    
    if subject and subject.strip():
        filtered_df = filtered_df[filtered_df['科目'] == subject.strip()]
    
    if class_name and class_name.strip():
        filtered_df = filtered_df[filtered_df['班级'] == class_name.strip()]
    
    if exam_type and exam_type.strip():
        filtered_df = filtered_df[filtered_df['考试类型'] == exam_type.strip()]
    
    if filtered_df.empty:
        return go.Figure()
    
    # 定义分数段
    bins = [0, 60, 70, 80, 90, 100]
    labels = ['不及格(0-59)', '及格(60-69)', '中等(70-79)', '良好(80-89)', '优秀(90-100)']
    
    # 计算各分数段人数
    filtered_df['分数段'] = pd.cut(filtered_df['分数'], bins=bins, labels=labels, right=False)
    distribution = filtered_df['分数段'].value_counts().reindex(labels).fillna(0)
    
    # 创建直方图
    fig = px.bar(
        x=distribution.index,
        y=distribution.values,
        text=distribution.values,
        labels={'x': '分数段', 'y': '人数'},
        title='成绩分布直方图',
        color=distribution.index,
        color_discrete_map={
            '不及格(0-59)': '#EF4444',
            '及格(60-69)': '#F59E0B',
            '中等(70-79)': '#10B981',
            '良好(80-89)': '#3B82F6',
            '优秀(90-100)': '#8B5CF6'
        }
    )
    
    fig.update_traces(textposition='outside')
    fig.update_layout(
        xaxis_title='分数段',
        yaxis_title='人数',
        showlegend=False,
        title_x=0.5
    )
    
    return fig


def create_class_comparison_line_chart(df, exam_type=None):
    """
    班级对比折线图
    显示不同班级各科平均分对比
    参数:
        df: 成绩数据DataFrame
        exam_type: 考试类型筛选
    返回: plotly figure对象
    """
    if df.empty:
        return go.Figure()
    
    filtered_df = df.copy()
    
    if exam_type and exam_type.strip():
        filtered_df = filtered_df[filtered_df['考试类型'] == exam_type.strip()]
    
    if filtered_df.empty:
        return go.Figure()
    
    # 计算各班级各科平均分
    pivot_df = filtered_df.pivot_table(
        index=['班级', '科目'],
        values='分数',
        aggfunc='mean'
    ).reset_index()
    
    pivot_df['分数'] = pivot_df['分数'].round(2)
    
    # 创建折线图
    fig = px.line(
        pivot_df,
        x='科目',
        y='分数',
        color='班级',
        markers=True,
        text='分数',
        title='班级平均分对比'
    )
    
    fig.update_traces(textposition='top center')
    fig.update_layout(
        xaxis_title='科目',
        yaxis_title='平均分',
        title_x=0.5,
        yaxis=dict(range=[0, 105])
    )
    
    return fig


def create_score_range_pie_chart(df, subject=None, class_name=None, exam_type=None):
    """
    分数段饼图
    显示各等级占比
    参数:
        df: 成绩数据DataFrame
        subject: 科目筛选
        class_name: 班级筛选
        exam_type: 考试类型筛选
    返回: plotly figure对象
    """
    if df.empty:
        return go.Figure()
    
    filtered_df = df.copy()
    
    if subject and subject.strip():
        filtered_df = filtered_df[filtered_df['科目'] == subject.strip()]
    
    if class_name and class_name.strip():
        filtered_df = filtered_df[filtered_df['班级'] == class_name.strip()]
    
    if exam_type and exam_type.strip():
        filtered_df = filtered_df[filtered_df['考试类型'] == exam_type.strip()]
    
    if filtered_df.empty:
        return go.Figure()
    
    # 定义分数段
    bins = [0, 60, 70, 80, 90, 101]
    labels = ['不及格(0-59)', '及格(60-69)', '中等(70-79)', '良好(80-89)', '优秀(90-100)']
    
    filtered_df['分数段'] = pd.cut(filtered_df['分数'], bins=bins, labels=labels, right=False)
    distribution = filtered_df['分数段'].value_counts().reindex(labels).fillna(0)
    
    # 过滤掉人数为0的分段
    distribution = distribution[distribution > 0]
    
    if distribution.empty:
        return go.Figure()
    
    # 创建饼图
    fig = px.pie(
        values=distribution.values,
        names=distribution.index,
        title='分数等级分布',
        color=distribution.index,
        color_discrete_map={
            '不及格(0-59)': '#EF4444',
            '及格(60-69)': '#F59E0B',
            '中等(70-79)': '#10B981',
            '良好(80-89)': '#3B82F6',
            '优秀(90-100)': '#8B5CF6'
        },
        hole=0.4
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label+value'
    )
    fig.update_layout(title_x=0.5)
    
    return fig


def create_student_radar_chart(scores_dict, title=""):
    """
    个人成绩雷达图
    显示学生各科成绩
    参数:
        scores_dict: 科目-分数字典，如 {'语文': 90, '数学': 85, ...}
        title: 图表标题
    返回: plotly figure对象
    """
    if not scores_dict:
        return go.Figure()
    
    subjects = list(scores_dict.keys())
    scores = list(scores_dict.values())
    
    # 创建雷达图
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=scores,
        theta=subjects,
        fill='toself',
        name='成绩',
        line=dict(color='#3B82F6'),
        fillcolor='rgba(59, 130, 246, 0.3)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickvals=[0, 20, 40, 60, 80, 100]
            )
        ),
        title=title or '个人成绩雷达图',
        title_x=0.5
    )
    
    return fig


def create_score_trend_chart(df):
    """
    成绩趋势图
    显示同一学生多次考试的成绩变化
    参数:
        df: 学生成绩趋势数据DataFrame，需包含: 考试标识, 科目, 分数
    返回: plotly figure对象
    """
    if df.empty:
        return go.Figure()
    
    # 按考试标识和科目排序
    df = df.sort_values(by=['考试日期', '科目'])
    
    # 创建折线图
    fig = px.line(
        df,
        x='考试标识',
        y='分数',
        color='科目',
        markers=True,
        text='分数',
        title='成绩趋势图'
    )
    
    fig.update_traces(textposition='top center')
    fig.update_layout(
        xaxis_title='考试',
        yaxis_title='分数',
        title_x=0.5,
        yaxis=dict(range=[0, 105])
    )
    
    return fig


def create_class_score_distribution(df, exam_type=None):
    """
    班级分数分布箱线图
    显示各班级分数分布情况
    参数:
        df: 成绩数据DataFrame
        exam_type: 考试类型筛选
    返回: plotly figure对象
    """
    if df.empty:
        return go.Figure()
    
    filtered_df = df.copy()
    
    if exam_type and exam_type.strip():
        filtered_df = filtered_df[filtered_df['考试类型'] == exam_type.strip()]
    
    if filtered_df.empty:
        return go.Figure()
    
    # 创建箱线图
    fig = px.box(
        filtered_df,
        x='班级',
        y='分数',
        color='班级',
        title='各班级分数分布箱线图'
    )
    
    fig.update_layout(
        xaxis_title='班级',
        yaxis_title='分数',
        title_x=0.5,
        yaxis=dict(range=[0, 105])
    )
    
    return fig

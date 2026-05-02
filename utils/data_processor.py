# -*- coding: utf-8 -*-
"""
数据处理模块
包含成绩数据的增删改查、统计计算等功能
"""

import pandas as pd
import os
from datetime import datetime

# 数据文件路径
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'grades.csv')

# CSV模板内容
CSV_TEMPLATE = """学号,姓名,班级,科目,分数,考试类型,考试日期
2024001,张三,高一(1)班,语文,95,期中考试,2024-11-15
2024001,张三,高一(1)班,数学,88,期中考试,2024-11-15
2024002,李四,高一(1)班,语文,76,期中考试,2024-11-15
"""


def load_data():
    """
    加载成绩数据
    返回: DataFrame格式的成绩数据
    """
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH, encoding='utf-8', dtype={'学号': str})
        # 确保分数列为数值类型
        if '分数' in df.columns:
            df['分数'] = pd.to_numeric(df['分数'], errors='coerce')
        # 确保学号列始终为字符串类型
        if '学号' in df.columns:
            df['学号'] = df['学号'].astype(str).str.strip()
        return df
    else:
        # 创建空的DataFrame
        columns = ['学号', '姓名', '班级', '科目', '分数', '考试类型', '考试日期']
        return pd.DataFrame(columns=columns)


def save_data(df):
    """
    保存成绩数据到CSV文件
    参数: df - DataFrame格式的成绩数据
    """
    # 确保目录存在
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    df.to_csv(DATA_PATH, index=False, encoding='utf-8')


def validate_record(record, df=None, exclude_index=None):
    """
    验证单条成绩记录
    参数:
        record: 字典格式的记录
        df: 现有数据DataFrame，用于检查学号唯一性
        exclude_index: 编辑时排除的行索引
    返回: (是否有效, 错误信息)
    """
    errors = []
    
    # 检查必填项
    required_fields = ['学号', '姓名', '班级', '科目', '分数', '考试类型', '考试日期']
    for field in required_fields:
        if not record.get(field) or str(record.get(field)).strip() == '':
            errors.append(f"{field}为必填项")
    
    # 检查分数范围
    try:
        score = float(record.get('分数', -1))
        if score < 0 or score > 100:
            errors.append("分数必须在0-100之间")
    except (ValueError, TypeError):
        errors.append("分数必须是数字")
    
    # 检查学号唯一性（同一学号、科目、考试类型、考试日期不能重复）
    if df is not None and len(errors) == 0:
        mask = (
            (df['学号'] == record['学号']) &
            (df['科目'] == record['科目']) &
            (df['考试类型'] == record['考试类型']) &
            (df['考试日期'] == str(record['考试日期']))
        )
        if exclude_index is not None:
            mask = mask & (df.index != exclude_index)
        if mask.any():
            errors.append("该学号在相同科目、考试类型和考试日期下已存在记录")
    
    return len(errors) == 0, errors


def add_record(record):
    """
    添加单条成绩记录
    参数: record - 字典格式的记录
    返回: (是否成功, 提示信息)
    """
    df = load_data()
    is_valid, errors = validate_record(record, df)
    
    if not is_valid:
        return False, "添加失败: " + "; ".join(errors)
    
    # 添加记录
    new_record = pd.DataFrame([record])
    df = pd.concat([df, new_record], ignore_index=True)
    save_data(df)
    
    return True, "添加成功"


def update_record(index, record):
    """
    更新成绩记录
    参数:
        index: 记录的索引
        record: 更新后的记录字典
    返回: (是否成功, 提示信息)
    """
    df = load_data()
    
    if index < 0 or index >= len(df):
        return False, "更新失败: 记录不存在"
    
    is_valid, errors = validate_record(record, df, exclude_index=index)
    
    if not is_valid:
        return False, "更新失败: " + "; ".join(errors)
    
    # 更新记录
    for key, value in record.items():
        df.loc[index, key] = value
    
    save_data(df)
    
    return True, "更新成功"


def delete_record(index):
    """
    删除成绩记录
    参数: index - 记录的索引
    返回: (是否成功, 提示信息)
    """
    df = load_data()
    
    if index < 0 or index >= len(df):
        return False, "删除失败: 记录不存在"
    
    df = df.drop(index).reset_index(drop=True)
    save_data(df)
    
    return True, "删除成功"


def query_records(name=None, class_name=None, subject=None, exam_type=None):
    """
    按条件查询成绩记录
    参数:
        name: 学生姓名（模糊匹配）
        class_name: 班级
        subject: 科目
        exam_type: 考试类型
    返回: 符合条件的DataFrame
    """
    df = load_data()
    
    if df.empty:
        return df
    
    # 应用过滤条件
    if name and name.strip():
        df = df[df['姓名'].str.contains(name.strip(), na=False)]
    
    if class_name and class_name.strip():
        df = df[df['班级'] == class_name.strip()]
    
    if subject and subject.strip():
        df = df[df['科目'] == subject.strip()]
    
    if exam_type and exam_type.strip():
        df = df[df['考试类型'] == exam_type.strip()]
    
    return df


def get_unique_values(column):
    """
    获取指定列的唯一值
    参数: column - 列名
    返回: 唯一值列表
    """
    df = load_data()
    if df.empty:
        return []
    return sorted(df[column].dropna().unique().tolist())


def calculate_ranking(df, ranking_type='total', class_name=None, exam_type=None, subject=None):
    """
    计算排名
    参数:
        df: 成绩数据DataFrame
        ranking_type: 排名类型 ('total'总分, 'subject'单科)
        class_name: 班级筛选（None表示全年级）
        exam_type: 考试类型筛选
        subject: 科目（单科排名时使用）
    返回: 排名数据DataFrame
    """
    if df.empty:
        return pd.DataFrame()
    
    # 应用筛选条件
    if class_name and class_name.strip():
        df = df[df['班级'] == class_name.strip()]
    
    if exam_type and exam_type.strip():
        df = df[df['考试类型'] == exam_type.strip()]
    
    if df.empty:
        return pd.DataFrame()
    
    if ranking_type == 'total':
        # 总分排名：按学号分组，计算总分
        pivot_df = df.pivot_table(
            index=['学号', '姓名', '班级', '考试类型'],
            columns='科目',
            values='分数',
            aggfunc='first'
        ).reset_index()
        
        # 计算总分
        subject_columns = [col for col in pivot_df.columns if col not in ['学号', '姓名', '班级', '考试类型']]
        pivot_df['总分'] = pivot_df[subject_columns].sum(axis=1)
        
        # 按总分排序并添加排名
        pivot_df = pivot_df.sort_values(by='总分', ascending=False).reset_index(drop=True)
        pivot_df['排名'] = pivot_df['总分'].rank(method='min', ascending=False).astype(int)
        
        # 调整列顺序
        column_order = ['排名', '学号', '姓名', '班级', '考试类型', '总分'] + subject_columns
        pivot_df = pivot_df[[col for col in column_order if col in pivot_df.columns]]
        
        return pivot_df
    
    elif ranking_type == 'subject' and subject:
        # 单科排名
        subject_df = df[df['科目'] == subject].copy()
        
        if subject_df.empty:
            return pd.DataFrame()
        
        # 按分数排序并添加排名
        subject_df = subject_df.sort_values(by='分数', ascending=False).reset_index(drop=True)
        subject_df['排名'] = subject_df['分数'].rank(method='min', ascending=False).astype(int)
        
        # 调整列顺序
        column_order = ['排名', '学号', '姓名', '班级', '科目', '分数', '考试类型', '考试日期']
        subject_df = subject_df[[col for col in column_order if col in subject_df.columns]]
        
        return subject_df
    
    return pd.DataFrame()


def calculate_statistics(df, class_name=None, exam_type=None):
    """
    计算统计指标
    参数:
        df: 成绩数据DataFrame
        class_name: 班级筛选（None表示全年级）
        exam_type: 考试类型筛选
    返回: 统计数据DataFrame
    """
    if df.empty:
        return pd.DataFrame()
    
    # 应用筛选条件
    if class_name and class_name.strip():
        df = df[df['班级'] == class_name.strip()]
    
    if exam_type and exam_type.strip():
        df = df[df['考试类型'] == exam_type.strip()]
    
    if df.empty:
        return pd.DataFrame()
    
    # 按科目分组统计
    stats = []
    for subject in df['科目'].unique():
        subject_df = df[df['科目'] == subject]
        scores = subject_df['分数'].dropna()
        
        if len(scores) == 0:
            continue
        
        avg_score = scores.mean()
        max_score = scores.max()
        min_score = scores.min()
        pass_rate = (scores >= 60).sum() / len(scores) * 100
        excellent_rate = (scores >= 90).sum() / len(scores) * 100
        student_count = len(scores)
        
        stats.append({
            '科目': subject,
            '平均分': round(avg_score, 2),
            '最高分': int(max_score) if max_score == int(max_score) else max_score,
            '最低分': int(min_score) if min_score == int(min_score) else min_score,
            '及格率(%)': round(pass_rate, 2),
            '优秀率(%)': round(excellent_rate, 2),
            '学生人数': student_count
        })
    
    return pd.DataFrame(stats)


def get_csv_template():
    """
    获取CSV模板内容
    返回: CSV模板字符串
    """
    return CSV_TEMPLATE


def validate_import_data(df):
    """
    验证导入的数据
    参数: df - 导入的DataFrame
    返回: (是否有效, 错误信息列表, 有效数据DataFrame)
    """
    errors = []
    valid_rows = []
    
    # 检查必要的列
    required_columns = ['学号', '姓名', '班级', '科目', '分数', '考试类型', '考试日期']
    for col in required_columns:
        if col not in df.columns:
            errors.append(f"缺少必要列: {col}")
            return False, errors, pd.DataFrame()
    
    # 逐行验证
    existing_df = load_data()
    
    for idx, row in df.iterrows():
        row_dict = row.to_dict()
        row_num = idx + 2  # Excel行号
        
        # 检查必填项
        missing_fields = []
        for field in required_columns:
            if pd.isna(row_dict.get(field)) or str(row_dict.get(field)).strip() == '':
                missing_fields.append(field)
        
        if missing_fields:
            errors.append(f"第{row_num}行: 缺少必填项 - {', '.join(missing_fields)}")
            continue
        
        # 检查分数
        try:
            score = float(row_dict.get('分数', -1))
            if score < 0 or score > 100:
                errors.append(f"第{row_num}行: 分数必须在0-100之间")
                continue
        except (ValueError, TypeError):
            errors.append(f"第{row_num}行: 分数必须是数字")
            continue
        
        # 检查是否已存在
        mask = (
            (existing_df['学号'] == str(row_dict['学号'])) &
            (existing_df['科目'] == str(row_dict['科目'])) &
            (existing_df['考试类型'] == str(row_dict['考试类型'])) &
            (existing_df['考试日期'] == str(row_dict['考试日期']))
        )
        if mask.any():
            errors.append(f"第{row_num}行: 记录已存在（学号、科目、考试类型、考试日期相同）")
            continue
        
        valid_rows.append(row_dict)
    
    valid_df = pd.DataFrame(valid_rows)
    is_valid = len(errors) == 0
    
    return is_valid, errors, valid_df


def import_data(df):
    """
    导入数据
    参数: df - 要导入的DataFrame
    返回: (是否成功, 提示信息)
    """
    existing_df = load_data()
    
    # 合并数据
    combined_df = pd.concat([existing_df, df], ignore_index=True)
    save_data(combined_df)
    
    return True, f"成功导入 {len(df)} 条记录"


def get_student_scores_trend(student_id, student_name):
    """
    获取学生成绩趋势数据
    参数:
        student_id: 学号
        student_name: 学生姓名
    返回: 趋势数据DataFrame
    """
    df = load_data()
    
    if df.empty:
        return pd.DataFrame()
    
    # 确保学号列为字符串类型
    if '学号' in df.columns:
        df['学号'] = df['学号'].astype(str).str.strip()
    
    # 按学号或姓名筛选
    if student_id and student_id.strip():
        df = df[df['学号'] == student_id.strip()]
    elif student_name and student_name.strip():
        df = df[df['姓名'] == student_name.strip()]
    else:
        return pd.DataFrame()
    
    if df.empty:
        return pd.DataFrame()
    
    # 按考试日期和考试类型排序
    df['考试日期'] = pd.to_datetime(df['考试日期'])
    df = df.sort_values(by=['考试日期', '考试类型'])
    
    # 创建考试标识（考试类型 + 日期）
    df['考试标识'] = df['考试类型'] + ' (' + df['考试日期'].dt.strftime('%Y-%m-%d') + ')'
    
    return df


def get_student_latest_scores(student_id, student_name, exam_type=None):
    """
    获取学生最新一次考试的各科成绩（用于雷达图）
    参数:
        student_id: 学号
        student_name: 学生姓名
        exam_type: 考试类型（可选）
    返回: 成绩数据
    """
    df = load_data()
    
    if df.empty:
        return None, None
    
    # 确保学号列为字符串类型
    if '学号' in df.columns:
        df['学号'] = df['学号'].astype(str).str.strip()
    
    # 按学号或姓名筛选
    if student_id and student_id.strip():
        df = df[df['学号'] == student_id.strip()]
    elif student_name and student_name.strip():
        df = df[df['姓名'] == student_name.strip()]
    else:
        return None, None
    
    if exam_type and exam_type.strip():
        df = df[df['考试类型'] == exam_type.strip()]
    
    if df.empty:
        return None, None
    
    # 获取最新的考试日期
    df['考试日期'] = pd.to_datetime(df['考试日期'])
    latest_date = df['考试日期'].max()
    latest_df = df[df['考试日期'] == latest_date]
    
    # 获取学生姓名
    student_name_result = latest_df['姓名'].iloc[0] if '姓名' in latest_df.columns else "未知"
    exam_type_result = latest_df['考试类型'].iloc[0] if '考试类型' in latest_df.columns else ""
    
    # 获取各科成绩
    scores_dict = dict(zip(latest_df['科目'], latest_df['分数']))
    
    return scores_dict, f"{student_name_result} - {exam_type_result} ({latest_date.strftime('%Y-%m-%d')})"

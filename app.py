# -*- coding: utf-8 -*-
"""
学生成绩管理系统
主应用文件，包含页面导航和界面逻辑
"""

import streamlit as st
import pandas as pd
from datetime import date
import io
import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils import data_processor
from utils import visualizer

# 页面配置
st.set_page_config(
    page_title="学生成绩管理系统",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #424242;
        margin-bottom: 1rem;
    }
    .success-box {
        background-color: #E8F5E9;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 0.3rem solid #4CAF50;
    }
    .error-box {
        background-color: #FFEBEE;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 0.3rem solid #F44336;
    }
    .warning-box {
        background-color: #FFF8E1;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 0.3rem solid #FFC107;
    }
</style>
""", unsafe_allow_html=True)


def main():
    """
    主函数，处理页面导航
    """
    # 侧边栏导航
    st.sidebar.title("📚 学生成绩管理系统")
    st.sidebar.markdown("---")
    
    # 页面选择
    page = st.sidebar.radio(
        "选择功能模块",
        ["🏠 首页",
         "📝 成绩录入",
         "📋 数据管理",
         "🏆 排名统计",
         "📈 可视化分析"]
    )
    
    # 显示对应页面
    if page == "🏠 首页":
        show_home_page()
    elif page == "📝 成绩录入":
        show_input_page()
    elif page == "📋 数据管理":
        show_management_page()
    elif page == "🏆 排名统计":
        show_ranking_page()
    elif page == "📈 可视化分析":
        show_visualization_page()
    
    # 侧边栏底部信息
    st.sidebar.markdown("---")
    st.sidebar.info("💡 提示：数据存储在data/grades.csv文件中")


def show_home_page():
    """
    首页
    """
    st.markdown('<h1 class="main-header">📚 学生成绩管理系统</h1>', unsafe_allow_html=True)
    
    # 加载数据
    df = data_processor.load_data()
    
    # 显示统计概览
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("总记录数", len(df))
    
    with col2:
        student_count = len(df['学号'].unique()) if not df.empty else 0
        st.metric("学生人数", student_count)
    
    with col3:
        class_count = len(df['班级'].unique()) if not df.empty else 0
        st.metric("班级数量", class_count)
    
    with col4:
        subject_count = len(df['科目'].unique()) if not df.empty else 0
        st.metric("科目数量", subject_count)
    
    st.markdown("---")
    
    # 功能介绍
    st.markdown("## 📖 功能介绍")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### 📝 成绩录入
        - **单个录入**：通过表单输入学生成绩
        - **批量导入**：支持CSV/Excel文件批量导入
        - **数据验证**：自动检查数据格式和范围
        - **模板下载**：提供CSV导入模板
        """)
        
        st.markdown("""
        ### 📋 数据管理
        - **条件查询**：按姓名、班级、科目、考试类型筛选
        - **编辑记录**：修改已有成绩记录
        - **删除记录**：删除不需要的记录
        - **数据导出**：查询结果导出为Excel
        """)
    
    with col2:
        st.markdown("""
        ### 🏆 排名统计
        - **班级排名**：查看指定班级的总分排名
        - **年级排名**：查看全年级的总分排名
        - **单科排名**：查看指定科目的排名
        - **统计指标**：平均分、最高分、最低分、及格率、优秀率
        """)
        
        st.markdown("""
        ### 📈 可视化分析
        - **成绩分布**：各分数段人数直方图
        - **班级对比**：不同班级平均分对比
        - **等级分布**：分数等级饼图
        - **个人雷达**：学生各科成绩雷达图
        - **成绩趋势**：学生多次考试成绩变化
        """)
    
    # 如果没有数据，显示欢迎信息
    if df.empty:
        st.markdown("---")
        st.markdown('<div class="warning-box">💡 当前没有数据，请先在「成绩录入」模块添加数据。</div>', unsafe_allow_html=True)
    else:
        # 显示最近添加的记录
        st.markdown("---")
        st.markdown("## 📊 最近添加的记录")
        df_sorted = df.copy()
        df_sorted['考试日期'] = pd.to_datetime(df_sorted['考试日期'])
        recent_records = df_sorted.sort_values(by='考试日期', ascending=False).head(5)
        st.dataframe(recent_records, use_container_width=True)


def show_input_page():
    """
    成绩录入页面
    """
    st.markdown('<h1 class="main-header">📝 成绩录入</h1>', unsafe_allow_html=True)
    
    # 子页面选择
    input_type = st.radio("选择录入方式", ["单个录入", "批量导入"], horizontal=True)
    
    if input_type == "单个录入":
        show_single_input()
    else:
        show_batch_import()


def show_single_input():
    """
    单个录入界面
    """
    st.markdown("### 📋 录入表单")
    
    # 获取已有数据用于下拉选项
    existing_classes = data_processor.get_unique_values('班级')
    existing_subjects = data_processor.get_unique_values('科目')
    existing_exam_types = data_processor.get_unique_values('考试类型')
    
    # 默认选项
    default_classes = ['高一(1)班', '高一(2)班', '高一(3)班', '高二(1)班', '高二(2)班']
    default_subjects = ['语文', '数学', '英语', '物理', '化学', '生物', '政治', '历史', '地理']
    default_exam_types = ['期中考试', '期末考试', '月考', '单元测试']
    
    # 合并已有和默认选项
    class_options = sorted(list(set(existing_classes + default_classes)))
    subject_options = sorted(list(set(existing_subjects + default_subjects)))
    exam_type_options = sorted(list(set(existing_exam_types + default_exam_types)))
    
    # 表单
    col1, col2 = st.columns(2)
    
    with col1:
        student_id = st.text_input("学号 *", placeholder="例如: 2024001")
        student_name = st.text_input("姓名 *", placeholder="例如: 张三")
        class_name = st.selectbox("班级 *", ["请选择班级"] + class_options)
    
    with col2:
        subject = st.selectbox("科目 *", ["请选择科目"] + subject_options)
        score = st.number_input("分数 *", min_value=0.0, max_value=100.0, value=0.0, step=0.5)
        exam_type = st.selectbox("考试类型 *", ["请选择考试类型"] + exam_type_options)
    
    exam_date = st.date_input("考试日期 *", value=date.today())
    
    # 提交按钮
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        submit_btn = st.button("提交", type="primary", use_container_width=True)
    
    with col2:
        clear_btn = st.button("清空", use_container_width=True)
    
    if submit_btn:
        # 收集数据
        record = {
            '学号': student_id.strip(),
            '姓名': student_name.strip(),
            '班级': class_name if class_name != "请选择班级" else "",
            '科目': subject if subject != "请选择科目" else "",
            '分数': score,
            '考试类型': exam_type if exam_type != "请选择考试类型" else "",
            '考试日期': str(exam_date)
        }
        
        # 添加记录
        success, message = data_processor.add_record(record)
        
        if success:
            st.markdown(f'<div class="success-box">✅ {message}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="error-box">❌ {message}</div>', unsafe_allow_html=True)


def show_batch_import():
    """
    批量导入界面
    """
    st.markdown("### 📁 批量导入")
    
    # 下载模板
    st.markdown("#### 📄 下载导入模板")
    template_csv = data_processor.get_csv_template()
    
    col1, col2 = st.columns([1, 3])
    with col1:
        st.download_button(
            label="下载CSV模板",
            data=template_csv,
            file_name="成绩导入模板.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col2:
        st.info("💡 请按照模板格式准备数据，支持CSV和Excel文件导入")
    
    st.markdown("#### 📤 上传文件")
    
    # 文件上传
    uploaded_file = st.file_uploader("选择要导入的文件", type=['csv', 'xlsx', 'xls'])
    
    if uploaded_file is not None:
        # 读取文件
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file, encoding='utf-8')
            else:
                df = pd.read_excel(uploaded_file)
            
            st.markdown("#### 👁️ 数据预览")
            st.dataframe(df.head(10), use_container_width=True)
            st.write(f"共 {len(df)} 条记录")
            
            # 验证数据
            st.markdown("#### ✅ 数据验证")
            
            is_valid, errors, valid_df = data_processor.validate_import_data(df)
            
            if errors:
                st.markdown('<div class="error-box">❌ 发现以下错误：</div>', unsafe_allow_html=True)
                for error in errors:
                    st.write(f"- {error}")
            
            if not valid_df.empty:
                st.markdown(f'<div class="success-box">✅ 有 {len(valid_df)} 条有效记录可以导入</div>', unsafe_allow_html=True)
                
                # 显示有效数据预览
                with st.expander("查看有效数据"):
                    st.dataframe(valid_df, use_container_width=True)
                
                # 确认导入
                col1, col2 = st.columns(2)
                with col1:
                    confirm_import = st.button("确认导入", type="primary", use_container_width=True)
                
                if confirm_import:
                    success, message = data_processor.import_data(valid_df)
                    if success:
                        st.markdown(f'<div class="success-box">✅ {message}</div>', unsafe_allow_html=True)
                        st.rerun()
                    else:
                        st.markdown(f'<div class="error-box">❌ {message}</div>', unsafe_allow_html=True)
        
        except Exception as e:
            st.markdown(f'<div class="error-box">❌ 文件读取失败: {str(e)}</div>', unsafe_allow_html=True)


def show_management_page():
    """
    数据管理页面
    """
    st.markdown('<h1 class="main-header">📋 数据管理</h1>', unsafe_allow_html=True)
    
    # 查询条件
    st.markdown("### 🔍 查询条件")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # 获取可选值
    existing_classes = data_processor.get_unique_values('班级')
    existing_subjects = data_processor.get_unique_values('科目')
    existing_exam_types = data_processor.get_unique_values('考试类型')
    
    with col1:
        query_name = st.text_input("学生姓名", placeholder="模糊匹配")
    
    with col2:
        query_class = st.selectbox("班级", ["全部"] + existing_classes)
    
    with col3:
        query_subject = st.selectbox("科目", ["全部"] + existing_subjects)
    
    with col4:
        query_exam_type = st.selectbox("考试类型", ["全部"] + existing_exam_types)
    
    # 查询按钮
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        search_btn = st.button("查询", type="primary", use_container_width=True)
    
    with col2:
        reset_btn = st.button("重置", use_container_width=True)
    
    # 执行查询
    if search_btn or 'query_results' not in st.session_state:
        # 确定查询条件
        class_filter = query_class if query_class != "全部" else None
        subject_filter = query_subject if query_subject != "全部" else None
        exam_type_filter = query_exam_type if query_exam_type != "全部" else None
        
        results = data_processor.query_records(
            name=query_name,
            class_name=class_filter,
            subject=subject_filter,
            exam_type=exam_type_filter
        )
        st.session_state.query_results = results
    
    if reset_btn:
        st.session_state.query_results = data_processor.load_data()
    
    # 显示查询结果
    results = st.session_state.get('query_results', pd.DataFrame())
    
    st.markdown("### 📊 查询结果")
    
    if results.empty:
        st.info("没有找到匹配的记录")
    else:
        st.write(f"共 {len(results)} 条记录")
        
        # 显示数据
        st.dataframe(results, use_container_width=True)
        
        # 导出功能
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            # 导出为Excel
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                results.to_excel(writer, index=False, sheet_name='成绩数据')
            
            excel_data = output.getvalue()
            
            st.download_button(
                label="📥 导出Excel",
                data=excel_data,
                file_name=f"成绩数据_{date.today()}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        
        # 编辑和删除功能
        st.markdown("---")
        st.markdown("### ✏️ 编辑/删除记录")
        
        # 选择要操作的记录
        record_index = st.selectbox(
            "选择记录索引",
            options=results.index.tolist(),
            format_func=lambda x: f"索引 {x}: {results.loc[x, '姓名']} - {results.loc[x, '科目']}"
        )
        
        if record_index is not None:
            # 获取原始数据索引
            original_df = data_processor.load_data()
            # 找到原始索引
            selected_record = results.loc[record_index]
            
            # 在原始数据中查找匹配的记录
            mask = (
                (original_df['学号'] == selected_record['学号']) &
                (original_df['科目'] == selected_record['科目']) &
                (original_df['考试类型'] == selected_record['考试类型']) &
                (original_df['考试日期'] == selected_record['考试日期'])
            )
            original_indices = original_df[mask].index.tolist()
            
            if original_indices:
                original_index = original_indices[0]
                
                # 编辑表单
                st.markdown("#### 编辑记录")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    edit_name = st.text_input("姓名", value=selected_record['姓名'])
                    edit_class = st.text_input("班级", value=selected_record['班级'])
                    edit_score = st.number_input("分数", min_value=0.0, max_value=100.0, value=float(selected_record['分数']), step=0.5)
                
                with col2:
                    edit_subject = st.text_input("科目", value=selected_record['科目'])
                    edit_exam_type = st.text_input("考试类型", value=selected_record['考试类型'])
                    edit_date = st.date_input("考试日期", value=pd.to_datetime(selected_record['考试日期']).date())
                
                col1, col2 = st.columns(2)
                
                with col1:
                    update_btn = st.button("更新", type="primary", use_container_width=True)
                
                with col2:
                    delete_btn = st.button("删除", use_container_width=True)
                
                if update_btn:
                    updated_record = {
                        '学号': selected_record['学号'],
                        '姓名': edit_name,
                        '班级': edit_class,
                        '科目': edit_subject,
                        '分数': edit_score,
                        '考试类型': edit_exam_type,
                        '考试日期': str(edit_date)
                    }
                    
                    success, message = data_processor.update_record(original_index, updated_record)
                    
                    if success:
                        st.markdown(f'<div class="success-box">✅ {message}</div>', unsafe_allow_html=True)
                        st.rerun()
                    else:
                        st.markdown(f'<div class="error-box">❌ {message}</div>', unsafe_allow_html=True)
                
                if delete_btn:
                    # 确认删除
                    confirm_delete = st.checkbox("确认删除此记录（此操作不可恢复）")
                    if confirm_delete:
                        success, message = data_processor.delete_record(original_index)
                        if success:
                            st.markdown(f'<div class="success-box">✅ {message}</div>', unsafe_allow_html=True)
                            st.rerun()
                        else:
                            st.markdown(f'<div class="error-box">❌ {message}</div>', unsafe_allow_html=True)


def show_ranking_page():
    """
    排名统计页面
    """
    st.markdown('<h1 class="main-header">🏆 排名统计</h1>', unsafe_allow_html=True)
    
    df = data_processor.load_data()
    
    if df.empty:
        st.info("没有数据，请先添加成绩记录")
        return
    
    # 获取可选值
    existing_classes = data_processor.get_unique_values('班级')
    existing_exam_types = data_processor.get_unique_values('考试类型')
    existing_subjects = data_processor.get_unique_values('科目')
    
    # 标签页
    tab1, tab2, tab3, tab4 = st.tabs(["班级总分排名", "年级总分排名", "单科排名", "统计指标"])
    
    # 班级总分排名
    with tab1:
        st.markdown("### 📊 班级总分排名")
        
        col1, col2 = st.columns(2)
        with col1:
            rank_class = st.selectbox("选择班级", existing_classes, key="rank_class_1")
        with col2:
            rank_exam_type = st.selectbox("选择考试类型", ["全部"] + existing_exam_types, key="rank_exam_1")
        
        exam_filter = rank_exam_type if rank_exam_type != "全部" else None
        
        ranking_df = data_processor.calculate_ranking(
            df,
            ranking_type='total',
            class_name=rank_class,
            exam_type=exam_filter
        )
        
        if ranking_df.empty:
            st.info("没有找到匹配的排名数据")
        else:
            st.dataframe(ranking_df, use_container_width=True)
    
    # 年级总分排名
    with tab2:
        st.markdown("### 📊 年级总分排名")
        
        rank_exam_type_2 = st.selectbox("选择考试类型", ["全部"] + existing_exam_types, key="rank_exam_2")
        exam_filter_2 = rank_exam_type_2 if rank_exam_type_2 != "全部" else None
        
        ranking_df_2 = data_processor.calculate_ranking(
            df,
            ranking_type='total',
            class_name=None,
            exam_type=exam_filter_2
        )
        
        if ranking_df_2.empty:
            st.info("没有找到匹配的排名数据")
        else:
            st.dataframe(ranking_df_2, use_container_width=True)
    
    # 单科排名
    with tab3:
        st.markdown("### 📊 单科排名")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            subject_rank = st.selectbox("选择科目", existing_subjects, key="subject_rank")
        with col2:
            class_rank = st.selectbox("选择班级", ["全部年级"] + existing_classes, key="class_rank")
        with col3:
            exam_rank = st.selectbox("选择考试类型", ["全部"] + existing_exam_types, key="exam_rank")
        
        class_filter = class_rank if class_rank != "全部年级" else None
        exam_filter = exam_rank if exam_rank != "全部" else None
        
        ranking_df_3 = data_processor.calculate_ranking(
            df,
            ranking_type='subject',
            class_name=class_filter,
            exam_type=exam_filter,
            subject=subject_rank
        )
        
        if ranking_df_3.empty:
            st.info("没有找到匹配的排名数据")
        else:
            st.dataframe(ranking_df_3, use_container_width=True)
    
    # 统计指标
    with tab4:
        st.markdown("### 📊 统计指标")
        
        col1, col2 = st.columns(2)
        with col1:
            stat_class = st.selectbox("选择班级", ["全部年级"] + existing_classes, key="stat_class")
        with col2:
            stat_exam = st.selectbox("选择考试类型", ["全部"] + existing_exam_types, key="stat_exam")
        
        stat_class_filter = stat_class if stat_class != "全部年级" else None
        stat_exam_filter = stat_exam if stat_exam != "全部" else None
        
        stats_df = data_processor.calculate_statistics(
            df,
            class_name=stat_class_filter,
            exam_type=stat_exam_filter
        )
        
        if stats_df.empty:
            st.info("没有找到匹配的统计数据")
        else:
            st.dataframe(stats_df, use_container_width=True)
            
            # 可视化统计数据
            st.markdown("#### 📈 统计图表")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # 平均分柱状图
                avg_fig = visualizer.create_class_comparison_line_chart(df, stat_exam_filter)
                st.plotly_chart(avg_fig, use_container_width=True)
            
            with col2:
                # 箱线图
                box_fig = visualizer.create_class_score_distribution(df, stat_exam_filter)
                st.plotly_chart(box_fig, use_container_width=True)


def show_visualization_page():
    """
    可视化分析页面
    """
    st.markdown('<h1 class="main-header">📈 可视化分析</h1>', unsafe_allow_html=True)
    
    df = data_processor.load_data()
    
    if df.empty:
        st.info("没有数据，请先添加成绩记录")
        return
    
    # 获取可选值
    existing_classes = data_processor.get_unique_values('班级')
    existing_exam_types = data_processor.get_unique_values('考试类型')
    existing_subjects = data_processor.get_unique_values('科目')
    
    # 标签页
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "成绩分布直方图",
        "班级对比折线图",
        "分数段饼图",
        "个人成绩雷达图",
        "成绩趋势图"
    ])
    
    # 成绩分布直方图
    with tab1:
        st.markdown("### 📊 成绩分布直方图")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            hist_subject = st.selectbox("选择科目", ["全部科目"] + existing_subjects, key="hist_subject")
        with col2:
            hist_class = st.selectbox("选择班级", ["全部班级"] + existing_classes, key="hist_class")
        with col3:
            hist_exam = st.selectbox("选择考试类型", ["全部"] + existing_exam_types, key="hist_exam")
        
        hist_subject_filter = hist_subject if hist_subject != "全部科目" else None
        hist_class_filter = hist_class if hist_class != "全部班级" else None
        hist_exam_filter = hist_exam if hist_exam != "全部" else None
        
        hist_fig = visualizer.create_score_distribution_histogram(
            df,
            subject=hist_subject_filter,
            class_name=hist_class_filter,
            exam_type=hist_exam_filter
        )
        
        if hist_fig.data:
            st.plotly_chart(hist_fig, use_container_width=True)
        else:
            st.info("没有数据可显示")
    
    # 班级对比折线图
    with tab2:
        st.markdown("### 📊 班级对比折线图")
        
        line_exam = st.selectbox("选择考试类型", ["全部"] + existing_exam_types, key="line_exam")
        line_exam_filter = line_exam if line_exam != "全部" else None
        
        line_fig = visualizer.create_class_comparison_line_chart(df, line_exam_filter)
        
        if line_fig.data:
            st.plotly_chart(line_fig, use_container_width=True)
        else:
            st.info("没有数据可显示")
    
    # 分数段饼图
    with tab3:
        st.markdown("### 📊 分数段饼图")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            pie_subject = st.selectbox("选择科目", ["全部科目"] + existing_subjects, key="pie_subject")
        with col2:
            pie_class = st.selectbox("选择班级", ["全部班级"] + existing_classes, key="pie_class")
        with col3:
            pie_exam = st.selectbox("选择考试类型", ["全部"] + existing_exam_types, key="pie_exam")
        
        pie_subject_filter = pie_subject if pie_subject != "全部科目" else None
        pie_class_filter = pie_class if pie_class != "全部班级" else None
        pie_exam_filter = pie_exam if pie_exam != "全部" else None
        
        pie_fig = visualizer.create_score_range_pie_chart(
            df,
            subject=pie_subject_filter,
            class_name=pie_class_filter,
            exam_type=pie_exam_filter
        )
        
        if pie_fig.data:
            st.plotly_chart(pie_fig, use_container_width=True)
        else:
            st.info("没有数据可显示")
    
    # 个人成绩雷达图
    with tab4:
        st.markdown("### 📊 个人成绩雷达图")
        
        # 获取学生列表
        student_list = df[['学号', '姓名']].drop_duplicates()
        student_options = [f"{row['学号']} - {row['姓名']}" for _, row in student_list.iterrows()]
        
        col1, col2 = st.columns(2)
        with col1:
            selected_student = st.selectbox("选择学生", student_options, key="radar_student")
        with col2:
            radar_exam = st.selectbox("选择考试类型", ["全部"] + existing_exam_types, key="radar_exam")
        
        # 解析学生信息
        student_id = selected_student.split(" - ")[0] if " - " in selected_student else ""
        student_name = selected_student.split(" - ")[1] if " - " in selected_student else selected_student
        
        radar_exam_filter = radar_exam if radar_exam != "全部" else None
        
        scores_dict, title = data_processor.get_student_latest_scores(
            student_id,
            student_name,
            exam_type=radar_exam_filter
        )
        
        if scores_dict:
            radar_fig = visualizer.create_student_radar_chart(scores_dict, title)
            st.plotly_chart(radar_fig, use_container_width=True)
            
            # 显示分数详情
            st.markdown("#### 📋 成绩详情")
            scores_df = pd.DataFrame([
                {'科目': subject, '分数': score}
                for subject, score in scores_dict.items()
            ])
            st.dataframe(scores_df, use_container_width=True)
        else:
            st.info("没有找到该学生的成绩数据")
    
    # 成绩趋势图
    with tab5:
        st.markdown("### 📊 成绩趋势图")
        
        # 获取学生列表
        student_list_trend = df[['学号', '姓名']].drop_duplicates()
        student_options_trend = [f"{row['学号']} - {row['姓名']}" for _, row in student_list_trend.iterrows()]
        
        selected_student_trend = st.selectbox("选择学生", student_options_trend, key="trend_student")
        
        # 解析学生信息
        student_id_trend = selected_student_trend.split(" - ")[0] if " - " in selected_student_trend else ""
        student_name_trend = selected_student_trend.split(" - ")[1] if " - " in selected_student_trend else selected_student_trend
        
        trend_df = data_processor.get_student_scores_trend(student_id_trend, student_name_trend)
        
        if trend_df.empty:
            st.info("该学生没有成绩记录")
        else:
            # 检查是否有多次考试
            exam_count = trend_df['考试标识'].nunique()
            
            if exam_count < 2:
                st.info(f"该学生只有 {exam_count} 次考试记录，需要至少2次考试才能显示趋势图")
                # 仍然显示该学生的成绩数据
                st.markdown("#### 📋 成绩详情")
                display_df = trend_df[['考试标识', '科目', '分数', '考试类型', '考试日期']].copy()
                display_df['考试日期'] = pd.to_datetime(display_df['考试日期']).dt.strftime('%Y-%m-%d')
                st.dataframe(display_df, use_container_width=True)
            else:
                trend_fig = visualizer.create_score_trend_chart(trend_df)
                st.plotly_chart(trend_fig, use_container_width=True)
                
                # 显示数据表格
                st.markdown("#### 📋 成绩详情")
                display_df = trend_df[['考试标识', '科目', '分数', '考试类型', '考试日期']].copy()
                display_df['考试日期'] = pd.to_datetime(display_df['考试日期']).dt.strftime('%Y-%m-%d')
                st.dataframe(display_df, use_container_width=True)


if __name__ == "__main__":
    main()

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta

def generate_virtual_data():
    categories = ['电子元器件', '机械设备', '化工原料', '包装材料', '办公用品', '五金工具', '劳保用品']
    items = {
        '电子元器件': ['电阻', '电容', '集成电路', '二极管', '晶体管', '传感器', '连接器'],
        '机械设备': ['电机', '泵', '阀门', '轴承', '齿轮', '皮带', '密封圈'],
        '化工原料': ['油漆', '胶水', '清洁剂', '润滑油', '防锈剂', '稀释剂', '固化剂'],
        '包装材料': ['纸箱', '胶带', '气泡膜', '打包带', '标签', '塑料袋', '泡沫板'],
        '办公用品': ['打印纸', '笔', '文件夹', '订书机', '回形针', '便签纸', '计算器'],
        '五金工具': ['螺丝刀', '扳手', '钳子', '锤子', '电钻', '卷尺', '切割机'],
        '劳保用品': ['安全帽', '手套', '护目镜', '口罩', '工作服', '安全鞋', '耳塞']
    }
    
    np.random.seed(42)
    data = []
    total_items = 150
    
    for _ in range(total_items):
        category = np.random.choice(categories)
        item_name = np.random.choice(items[category])
        stock_qty = np.random.randint(10, 500)
        safety_stock = np.random.randint(50, 200)
        
        start_date = datetime(2023, 1, 1)
        end_date = datetime(2026, 4, 28)
        days_between = (end_date - start_date).days
        random_days = np.random.randint(0, days_between)
        in_date = start_date + timedelta(days=random_days)
        
        data.append({
            '物资分类': category,
            '物资名称': item_name,
            '库存数量': stock_qty,
            '安全库存': safety_stock,
            '入库时间': in_date.strftime('%Y-%m-%d')
        })
    
    df = pd.DataFrame(data)
    return df

def main():
    st.set_page_config(
        page_title='仓库库存数据分析看板',
        page_icon='📦',
        layout='wide'
    )
    
    st.title('📦 仓库库存数据分析看板')
    st.markdown('---')
    
    with st.spinner('正在生成数据...'):
        df = generate_virtual_data()
    
    st.sidebar.title('🔍 筛选条件')
    
    categories = sorted(df['物资分类'].unique())
    selected_categories = st.sidebar.multiselect(
        '物资分类',
        categories,
        default=categories
    )
    
    st.sidebar.markdown('---')
    
    df['库存状态'] = np.where(df['库存数量'] < df['安全库存'], '短缺', '正常')
    stock_statuses = ['全部', '正常', '短缺']
    selected_status = st.sidebar.selectbox(
        '库存状态',
        stock_statuses
    )
    
    if not selected_categories:
        st.warning('⚠️ 请至少选择一个物资分类')
        st.stop()
    
    filtered_df = df[df['物资分类'].isin(selected_categories)]
    
    if selected_status != '全部':
        filtered_df = filtered_df[filtered_df['库存状态'] == selected_status]
    
    if filtered_df.empty:
        st.info('ℹ️ 当前筛选条件下没有数据')
        st.stop()
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_stock = filtered_df['库存数量'].sum()
    shortage_count = filtered_df[filtered_df['库存状态'] == '短缺'].shape[0]
    total_items = filtered_df.shape[0]
    avg_stock = int(filtered_df['库存数量'].mean())
    
    with col1:
        st.metric(
            '📊 总库存数量',
            f'{total_stock:,}'
        )
    
    with col2:
        st.metric(
            '⚠️ 短缺物资数量',
            f'{shortage_count:,}',
            delta=f'-{shortage_count}' if shortage_count > 0 else '0',
            delta_color='inverse'
        )
    
    with col3:
        st.metric(
            '📋 物资种类数',
            f'{total_items:,}'
        )
    
    with col4:
        st.metric(
            '📈 平均库存',
            f'{avg_stock:,}'
        )
    
    st.markdown('---')
    
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.subheader('📊 库存占比分布')
        category_stock = filtered_df.groupby('物资分类')['库存数量'].sum().reset_index()
        category_stock = category_stock.sort_values('库存数量', ascending=False)
        
        fig_pie = px.pie(
            category_stock,
            values='库存数量',
            names='物资分类',
            title='各类物资库存占比',
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col_chart2:
        st.subheader('📈 分类库存统计')
        category_summary = filtered_df.groupby('物资分类').agg({
            '库存数量': 'sum',
            '安全库存': 'sum'
        }).reset_index()
        category_summary = category_summary.sort_values('库存数量', ascending=False)
        
        fig_bar = px.bar(
            category_summary,
            x='物资分类',
            y=['库存数量', '安全库存'],
            title='各类物资库存与安全库存对比',
            barmode='group',
            color_discrete_map={
                '库存数量': '#1f77b4',
                '安全库存': '#ff7f0e'
            }
        )
        fig_bar.update_layout(
            xaxis_title='物资分类',
            yaxis_title='数量',
            legend_title='指标'
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    
    st.markdown('---')
    
    st.subheader('📋 库存明细表格')
    
    shortage_df = filtered_df[filtered_df['库存状态'] == '短缺']
    if shortage_df.shape[0] > 0:
        st.warning(f'⚠️ 当前有 {shortage_df.shape[0]} 种物资库存低于安全库存，请及时补充！')
    
    display_df = filtered_df.copy()
    display_df['入库时间'] = pd.to_datetime(display_df['入库时间'])
    display_df = display_df.sort_values('入库时间', ascending=False)
    display_df['入库时间'] = display_df['入库时间'].dt.strftime('%Y-%m-%d')
    
    def highlight_shortage(val):
        if val == '短缺':
            return 'background-color: #ffcccc; color: #cc0000; font-weight: bold'
        return ''
    
    styled_df = display_df.style.applymap(highlight_shortage, subset=['库存状态'])
    
    st.dataframe(
        styled_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            '物资分类': st.column_config.TextColumn('物资分类', width='medium'),
            '物资名称': st.column_config.TextColumn('物资名称', width='medium'),
            '库存数量': st.column_config.NumberColumn('库存数量', width='small'),
            '安全库存': st.column_config.NumberColumn('安全库存', width='small'),
            '入库时间': st.column_config.DateColumn('入库时间', width='medium'),
            '库存状态': st.column_config.TextColumn('库存状态', width='small')
        }
    )
    
    st.markdown('---')
    st.markdown(f'**数据更新时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    st.markdown('*数据为自动生成的虚拟数据，仅供演示使用*')

if __name__ == '__main__':
    main()

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import numpy as np

st.set_page_config(
    page_title="Sales Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data
def load_data():
    customer_df = pd.read_csv('customer_data_csv.csv')
    sales_df = pd.read_csv('sales_data_csv_file.csv')
    
    customer_df['join_date'] = pd.to_datetime(customer_df['join_date'])
    customer_df['last_purchase_date'] = pd.to_datetime(customer_df['last_purchase_date'])
    
    sales_df['date'] = pd.to_datetime(sales_df['date'])
    
    return customer_df, sales_df

def main():
    st.title("📊 Sales & Customer Dashboard")
    st.markdown("---")
    
    customer_df, sales_df = load_data()
    
    st.sidebar.header("필터 옵션")
    
    date_range = st.sidebar.date_input(
        "날짜 범위 선택",
        value=[sales_df['date'].min(), sales_df['date'].max()],
        min_value=sales_df['date'].min(),
        max_value=sales_df['date'].max()
    )
    
    regions = st.sidebar.multiselect(
        "지역 선택",
        options=customer_df['region'].unique(),
        default=customer_df['region'].unique()
    )
    
    filtered_customers = customer_df[customer_df['region'].isin(regions)]
    filtered_sales = sales_df[
        (sales_df['date'] >= pd.to_datetime(date_range[0])) &
        (sales_df['date'] <= pd.to_datetime(date_range[1])) &
        (sales_df['customer_id'].isin(filtered_customers['customer_id']))
    ]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_sales = filtered_sales['total'].sum()
        st.metric("총 매출", f"₩{total_sales:,.0f}")
    
    with col2:
        total_customers = filtered_customers.shape[0]
        st.metric("총 고객수", f"{total_customers:,}")
    
    with col3:
        avg_order_value = filtered_sales['total'].mean()
        st.metric("평균 주문금액", f"₩{avg_order_value:,.0f}")
    
    with col4:
        total_orders = filtered_sales.shape[0]
        st.metric("총 주문수", f"{total_orders:,}")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("일별 매출 추이")
        daily_sales = filtered_sales.groupby('date')['total'].sum().reset_index()
        fig_daily = px.line(daily_sales, x='date', y='total', 
                           title="일별 매출 추이",
                           labels={'total': '매출 (원)', 'date': '날짜'})
        fig_daily.update_traces(line_color='#FF6B6B')
        st.plotly_chart(fig_daily, use_container_width=True)
    
    with col2:
        st.subheader("카테고리별 매출")
        category_sales = filtered_sales.groupby('category')['total'].sum().reset_index()
        fig_category = px.pie(category_sales, values='total', names='category',
                             title="카테고리별 매출 비율")
        fig_category.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_category, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("지역별 고객 분포")
        region_customers = filtered_customers.groupby('region').size().reset_index(name='count')
        fig_region = px.bar(region_customers, x='region', y='count',
                           title="지역별 고객 수",
                           labels={'count': '고객 수', 'region': '지역'})
        fig_region.update_traces(marker_color='#4ECDC4')
        st.plotly_chart(fig_region, use_container_width=True)
    
    with col2:
        st.subheader("고객 세그먼트별 매출")
        segment_sales = filtered_sales.merge(filtered_customers[['customer_id', 'segment']], 
                                           on='customer_id')
        segment_total = segment_sales.groupby('segment')['total'].sum().reset_index()
        fig_segment = px.bar(segment_total, x='segment', y='total',
                            title="세그먼트별 총 매출",
                            labels={'total': '매출 (원)', 'segment': '세그먼트'})
        fig_segment.update_traces(marker_color='#95E1D3')
        st.plotly_chart(fig_segment, use_container_width=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("연령대별 고객 분포")
        filtered_customers['age_group'] = pd.cut(filtered_customers['age'], 
                                               bins=[0, 25, 35, 45, 100], 
                                               labels=['25세 이하', '26-35세', '36-45세', '46세 이상'])
        age_dist = filtered_customers['age_group'].value_counts().reset_index()
        age_dist.columns = ['age_group', 'count']
        fig_age = px.bar(age_dist, x='age_group', y='count',
                        title="연령대별 고객 분포",
                        labels={'count': '고객 수', 'age_group': '연령대'})
        fig_age.update_traces(marker_color='#FFA07A')
        st.plotly_chart(fig_age, use_container_width=True)
    
    with col2:
        st.subheader("결제 방법별 매출")
        payment_sales = filtered_sales.groupby('payment')['total'].sum().reset_index()
        fig_payment = px.pie(payment_sales, values='total', names='payment',
                            title="결제 방법별 매출 비율")
        st.plotly_chart(fig_payment, use_container_width=True)
    
    st.markdown("---")
    st.subheader("상위 10개 상품별 매출")
    product_sales = filtered_sales.groupby('product_name')['total'].sum().reset_index()
    top_products = product_sales.nlargest(10, 'total')
    fig_products = px.bar(top_products, x='total', y='product_name',
                         orientation='h',
                         title="상위 10개 상품별 매출",
                         labels={'total': '매출 (원)', 'product_name': '상품명'})
    fig_products.update_layout(height=500)
    st.plotly_chart(fig_products, use_container_width=True)
    
    st.markdown("---")
    
    tab1, tab2 = st.tabs(["고객 데이터", "매출 데이터"])
    
    with tab1:
        st.subheader("고객 데이터 테이블")
        st.dataframe(filtered_customers, use_container_width=True)
    
    with tab2:
        st.subheader("매출 데이터 테이블")
        st.dataframe(filtered_sales, use_container_width=True)

if __name__ == "__main__":
    main()
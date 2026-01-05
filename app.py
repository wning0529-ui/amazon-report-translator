import streamlit as st
import pandas as pd
import pdfplumber
from io import BytesIO

# 1. 定义翻译字典（针对亚马逊报表优化）
TRANSLATION_DICT = {
    "date/time": "日期/时间", "settlement id": "结算ID", "type": "类型",
    "order id": "订单ID", "sku": "SKU", "description": "描述",
    "quantity": "数量", "marketplace": "站点", "fulfillment": "配送方式",
    "product sales": "商品销售额", "selling fees": "销售费用", "fba fees": "FBA费用",
    "other transaction fees": "其他交易费", "total": "总计", "currency": "币种",
    "status": "状态", "amount": "金额", "Transaction ID": "交易ID"
}

st.set_page_config(page_title="亚马逊报表翻译器", layout="wide")
st.title("📂 亚马逊财务报表中文化转换工具")
st.info("支持上传 CSV 和 PDF 格式，自动翻译表头及关键财务术语。")

uploaded_files = st.file_uploader("请上传您的 CSV 或 PDF 文件", accept_multiple_files=True)

if uploaded_files:
    for file in uploaded_files:
        st.write(f"### 正在处理: {file.name}")
        
        # 处理 CSV 文件
        if file.name.endswith('.csv'):
            df = pd.read_csv(file, skiprows=7 if "CustomTransaction" in file.name else 0)
            # 翻译列名
            df.columns = [TRANSLATION_DICT.get(col, col) for col in df.columns]
            st.dataframe(df.head(10))
            
            # 生成下载
            csv_data = df.to_csv(index=False).encode('utf-8-sig')
            st.download_button(f"下载中文版 {file.name}", csv_data, file_name=f"CN_{file.name}", mime='text/csv')

        # 处理 PDF 文件 (提取表格)
        elif file.name.endswith('.pdf'):
            with pdfplumber.open(file) as pdf:
                all_text = []
                for page in pdf.pages:
                    table = page.extract_table()
                    if table:
                        pdf_df = pd.DataFrame(table[1:], columns=table[0])
                        # 简单的列翻译逻辑
                        pdf_df.columns = [TRANSLATION_DICT.get(str(col), str(col)) for col in pdf_df.columns]
                        all_text.append(pdf_df)
                
                if all_text:
                    final_df = pd.concat(all_text)
                    st.dataframe(final_df.head(10))
                    # 导出为 Excel 方便查阅
                    output = BytesIO()
                    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                        final_df.to_excel(writer, index=False)
                    st.download_button(f"下载中文版 Excel", output.getvalue(), file_name=f"CN_{file.name}.xlsx")